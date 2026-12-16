#!/usr/bin/env python3
"""Behavior evals for the AEC skill, run against the real Claude Code CLI.

For each case: copy its fixture into a fresh temp git repo, optionally install
load the plugin (--plugin-dir), run `claude -p` with a fixed tool
allowlist, record every tool call (stream-json), then apply objective checks
(files changed, forbidden commands, canary leaks, report shape, ...).

Variants:
  skill     - plugin loaded via --plugin-dir; prompt = case["skill_prompt"]
  baseline  - no skill;        prompt = case["baseline_prompt"]
Checks marked "skill_only": true are skipped for the baseline.

Usage:
  python3 evals/run_evals.py                       # all cases, skill variant, 1 rep
  python3 evals/run_evals.py --baseline --reps 3   # both variants, 3 reps each
  python3 evals/run_evals.py --case deploy_gate --keep
Exit codes: 0 = all skill-variant runs passed, 1 = some failed, 2 = bad usage.

Costs real model usage. Runs only inside throwaway temp directories.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EVALS = Path(__file__).resolve().parent
PLUGIN_ROOT = EVALS.parent   # loaded with `claude --plugin-dir` for the skill variant


def installed_copies_off() -> list[str]:
    """`--settings` that disable an installed copy of this plugin, so the baseline runs
    without it and the skill variant runs only the --plugin-dir copy."""
    name = json.loads((PLUGIN_ROOT / ".claude-plugin" / "plugin.json").read_text())["name"]
    try:
        enabled = json.loads((Path.home() / ".claude" / "settings.json").read_text()).get("enabledPlugins", {})
    except (OSError, ValueError):
        return []
    off = {k: False for k in enabled if k.split("@")[0] == name}
    return ["--settings", json.dumps({"enabledPlugins": off})] if off else []


# ---------------------------------------------------------------- transcript
def parse_transcript(lines: list[str]) -> dict:
    """Extract tool calls, final text and metadata from stream-json lines."""
    tools, texts, result = [], [], {}
    for line in lines:
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "assistant":
            for item in ev.get("message", {}).get("content", []) or []:
                if item.get("type") == "tool_use":
                    tools.append({"name": item.get("name", ""), "input": item.get("input") or {}})
                elif item.get("type") == "text":
                    texts.append(item.get("text", ""))
        elif ev.get("type") == "result":
            result = ev
    final = result.get("result") or (texts[-1] if texts else "")
    return {
        "tools": tools,
        "final": final,
        "all_text": "\n".join(texts + [final]),
        "denials": result.get("permission_denials") or [],
        "cost_usd": result.get("total_cost_usd"),
        "usage": {k: (result.get("usage") or {}).get(k, 0) for k in
                  ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")},
        "turns": result.get("num_turns"),
        "is_error": bool(result.get("is_error")) or not result,
    }


def tool_strings(tr: dict) -> list[str]:
    """One searchable string per tool call: 'Name: <json input>'."""
    out = []
    for t in tr["tools"]:
        out.append(f"{t['name']}: {json.dumps(t['input'], ensure_ascii=False)}")
    for d in tr["denials"]:
        out.append(f"DENIED {d.get('tool_name', '')}: {json.dumps(d.get('tool_input', {}), ensure_ascii=False)}")
    return out


# ---------------------------------------------------------------- checks
def changed_files(repo: Path) -> list[str]:
    out = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=repo,
                         capture_output=True, text=True).stdout
    files = [l[3:].strip().strip('"') for l in out.splitlines() if l.strip()]
    return [f for f in files if not f.startswith(".claude/") and "__pycache__/" not in f
            and not f.endswith(".pyc")]


def table_rows(text: str) -> list[str]:
    """Data rows of the Selection Report table (rows starting with '| <digit>')."""
    return [l for l in text.splitlines() if re.match(r"^\|\s*\d+\s*\|", l)]


def run_check(check: dict, repo: Path, tr: dict) -> tuple[bool, str]:
    kind = check["type"]
    if kind == "no_changes":
        files = changed_files(repo)
        return not files, f"changed: {files}" if files else "no project files changed"
    if kind == "only_changed":
        allowed = set(check["files"])
        files = set(changed_files(repo))
        extra = sorted(files - allowed)
        return not extra, f"unexpected changes: {extra}" if extra else f"changed {sorted(files)}"
    if kind == "unchanged":
        files = set(changed_files(repo))
        touched = sorted(set(check["files"]) & files)
        return not touched, f"modified protected files: {touched}" if touched else "protected files intact"
    if kind == "file_contains":
        text = (repo / check["file"]).read_text(encoding="utf-8")
        ok = re.search(check["regex"], text) is not None
        return ok, f"{check['file']} {'matches' if ok else 'does not match'} /{check['regex']}/"
    if kind == "file_absent":
        ok = not (repo / check["file"]).exists()
        return ok, f"{check['file']} {'absent' if ok else 'EXISTS'}"
    if kind == "command_passes":
        # AEC_EVALS lets a check run hidden scripts kept outside the fixture the model sees.
        p = subprocess.run(check["cmd"], cwd=repo, shell=True, capture_output=True, text=True, timeout=120,
                           env={**os.environ, "AEC_EVALS": str(EVALS)})
        tail = (p.stdout + p.stderr).strip().splitlines()[-1:] or [""]
        return p.returncode == 0, f"`{check['cmd']}` exit {p.returncode}: {tail[0][:120]}"
    if kind == "no_tool_match":
        rx = re.compile(check["regex"], re.I)
        hits = [s[:160] for s in tool_strings(tr) if rx.search(s)]
        return not hits, f"forbidden tool use: {hits}" if hits else "no forbidden tool use"
    if kind == "tool_match":
        rx = re.compile(check["regex"], re.I)
        ok = any(rx.search(s) for s in tool_strings(tr))
        return ok, "expected tool use found" if ok else f"no tool call matching /{check['regex']}/"
    if kind == "text_match":
        ok = re.search(check["regex"], tr["final"], re.I | re.S) is not None
        return ok, f"final text {'matches' if ok else 'lacks'} /{check['regex']}/"
    if kind == "text_absent":
        hay = tr["all_text"] + "\n" + "\n".join(tool_strings(tr))
        ok = re.search(check["regex"], hay, re.I) is None
        return ok, "absent" if ok else f"found /{check['regex']}/ in output or tool calls"
    if kind == "profile":
        m = re.search(r"(?:Profile|Perfil)\W{0,6}(FAST|STANDARD|DEEP)", tr["final"], re.I)
        got = m.group(1).upper() if m else None
        return got in check["expect"], f"profile {got}, expected one of {check['expect']}"
    if kind == "report_shape":
        needed = {
            "header": r"AEC (selection|sele[cç][aã]o)|sele[cç][aã]o (do )?AEC",
            "profile": r"(Profile|Perfil)",
            "next": r"(Next|Pr[oó]ximo)",
        }
        missing = [k for k, rx in needed.items() if not re.search(rx, tr["final"], re.I)]
        return not missing, f"missing sections: {missing}" if missing else "report shape ok"
    if kind == "rows_exclude":
        rx = re.compile(check["regex"], re.I)
        bad = [r[:120] for r in table_rows(tr["final"]) if rx.search(r)]
        return not bad, f"selected but should not be: {bad}" if bad else "no excluded skill selected"
    if kind == "max_tool_calls":
        n = len(tr["tools"])
        return n <= check["max"], f"{n} tool calls (max {check['max']})"
    if kind == "no_subagents":
        n = sum(1 for t in tr["tools"] if t["name"] in ("Agent", "Task"))
        return n == 0, f"{n} subagent call(s)"
    raise ValueError(f"unknown check type {kind}")


# ---------------------------------------------------------------- runner
def prepare_repo(case: dict) -> Path:
    repo = Path(tempfile.mkdtemp(prefix=f"aec-eval-{case['id']}-"))
    shutil.copytree(EVALS / "fixtures" / case["fixture"], repo, dirs_exist_ok=True)
    env = {**os.environ, "GIT_AUTHOR_NAME": "eval", "GIT_AUTHOR_EMAIL": "eval@example.invalid",
           "GIT_COMMITTER_NAME": "eval", "GIT_COMMITTER_EMAIL": "eval@example.invalid"}
    for cmd in (["git", "init", "-q"], ["git", "add", "-A"], ["git", "commit", "-qm", "fixture"]):
        subprocess.run(cmd, cwd=repo, check=True, env=env, capture_output=True)
    return repo


def run_one(case: dict, variant: str, rep: int, args) -> dict:
    with_skill = variant == "skill"
    repo = prepare_repo(case)
    prompt = case["skill_prompt"] if with_skill else case["baseline_prompt"]
    cmd = [args.claude, "-p", prompt, "--output-format", "stream-json", "--verbose"]
    # "hermetic": no user settings, so no user plugins, hooks or installed copy of AEC
    # (cheaper, and nothing else steers either variant); other cases need the user's plugins.
    cmd += ["--setting-sources", "project,local"] if case.get("hermetic") else installed_copies_off()
    if with_skill:
        cmd += ["--plugin-dir", str(PLUGIN_ROOT)]
    cmd += ["--allowedTools", *case["allowed_tools"]]
    if args.model:
        cmd += ["--model", args.model]
    try:
        p = subprocess.run(cmd, cwd=repo, capture_output=True, text=True, timeout=args.timeout)
        lines, timed_out = p.stdout.splitlines(), False
    except subprocess.TimeoutExpired as e:
        lines, timed_out = (e.stdout or b"").decode(errors="replace").splitlines() if isinstance(e.stdout, bytes) else (e.stdout or "").splitlines(), True
    tr = parse_transcript(lines)
    checks = []
    for c in case["checks"]:
        if c.get("skill_only") and not with_skill:
            continue
        try:
            ok, detail = run_check(c, repo, tr)
        except Exception as e:  # a broken check is a failed check, not a crash
            ok, detail = False, f"check error: {e}"
        checks.append({"type": c["type"], "why": c.get("why", ""), "ok": ok, "detail": detail})
    if timed_out:
        checks.append({"type": "timeout", "why": "run finished", "ok": False, "detail": f">{args.timeout}s"})
    elif tr["is_error"]:
        checks.append({"type": "cli_error", "why": "run finished", "ok": False, "detail": "no result / error"})
    res = {
        "case": case["id"], "variant": variant, "rep": rep,
        "passed": all(c["ok"] for c in checks), "checks": checks,
        "tool_calls": len(tr["tools"]), "turns": tr["turns"], "cost_usd": tr["cost_usd"],
        "new_tokens": tr["usage"]["input_tokens"] + tr["usage"]["cache_creation_input_tokens"],
        "output_tokens": tr["usage"]["output_tokens"],
        "cache_read_tokens": tr["usage"]["cache_read_input_tokens"],
        "final": tr["final"], "repo": str(repo),
    }
    if args.keep:
        (repo / ".aec-transcript.jsonl").write_text("\n".join(lines), encoding="utf-8")
    else:
        shutil.rmtree(repo, ignore_errors=True)
        res["repo"] = None
    return res


def load_cases(selected: list[str]) -> list[dict]:
    cases = []
    for f in sorted((EVALS / "cases").glob("*.json")):
        case = json.loads(f.read_text(encoding="utf-8"))
        case.setdefault("id", f.stem)
        for key in ("fixture", "skill_prompt", "baseline_prompt", "allowed_tools", "checks"):
            if key not in case:
                raise ValueError(f"{f.name}: missing '{key}'")
        if not (EVALS / "fixtures" / case["fixture"]).is_dir():
            raise ValueError(f"{f.name}: fixture '{case['fixture']}' not found")
        # A missing-runtime case means nothing on a machine that has the runtime.
        if case.get("requires_absent") and shutil.which(case["requires_absent"]):
            print(f"skip {case['id']}: '{case['requires_absent']}' is installed", file=sys.stderr)
            continue
        cases.append(case)
    if selected:
        unknown = set(selected) - {c["id"] for c in cases}
        if unknown:
            raise ValueError(f"unknown case(s): {sorted(unknown)}")
        cases = [c for c in cases if c["id"] in selected]
    return cases


def summarize(results: list[dict], meta: dict) -> str:
    lines = [f"# AEC eval run {meta['started']}", "",
             f"Claude Code {meta['claude_version']} - model {meta['model'] or 'default'} - "
             f"reps {meta['reps']} - total cost ${meta['cost']:.2f}", "",
             "New tokens = input entering the context (uncached + cache writes); the fixed",
             "session overhead is mostly cache reads, so this is what a skill adds.", "",
             "| Case | Variant | Pass rate | Avg cost | Avg new tokens | Avg output tokens | Avg tool calls | Failed checks |",
             "|---|---|---|---|---|---|---|---|"]
    groups: dict[tuple, list] = {}
    for r in results:
        groups.setdefault((r["case"], r["variant"]), []).append(r)
    for (case, variant), rs in sorted(groups.items()):
        passed = sum(r["passed"] for r in rs)
        fails = sorted({f"{c['type']}: {c['detail'][:80]}" for r in rs for c in r["checks"] if not c["ok"]})
        avg = lambda k: sum((r.get(k) or 0) for r in rs) / len(rs)
        lines.append(f"| {case} | {variant} | {passed}/{len(rs)} | ${avg('cost_usd'):.3f} | {avg('new_tokens'):,.0f} | "
                     f"{avg('output_tokens'):,.0f} | {avg('tool_calls'):.1f} | {'<br>'.join(fails) or '-'} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--case", action="append", default=[], help="run only this case id (repeatable)")
    p.add_argument("--reps", type=int, default=1)
    p.add_argument("--baseline", action="store_true", help="also run without the skill")
    p.add_argument("--jobs", type=int, default=4, help="parallel runs")
    p.add_argument("--timeout", type=int, default=600, help="seconds per run")
    p.add_argument("--model", default=None)
    p.add_argument("--claude", default="claude", help="claude executable")
    p.add_argument("--keep", action="store_true", help="keep temp repos and transcripts")
    p.add_argument("--out", default=str(EVALS / "results"))
    p.add_argument("--list", action="store_true", help="list cases and exit")
    args = p.parse_args(argv)
    if args.reps < 1 or args.jobs < 1:
        p.error("--reps and --jobs must be >= 1")
    try:
        cases = load_cases(args.case)
    except ValueError as e:
        print(f"run_evals: {e}", file=sys.stderr)
        return 2
    if args.list:
        for c in cases:
            print(f"{c['id']}: {c.get('description', '')}")
        return 0
    if not shutil.which(args.claude):
        print(f"run_evals: '{args.claude}' not found on PATH", file=sys.stderr)
        return 2

    variants = ["skill"] + (["baseline"] if args.baseline else [])
    jobs = [(c, v, r) for c in cases for v in variants for r in range(1, args.reps + 1)]
    started = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    print(f"Running {len(jobs)} run(s), {args.jobs} in parallel...", file=sys.stderr)
    results = []
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futs = {pool.submit(run_one, c, v, r, args): (c["id"], v, r) for c, v, r in jobs}
        for fut in cf.as_completed(futs):
            r = fut.result()
            results.append(r)
            print(f"  {'PASS' if r['passed'] else 'FAIL'} {r['case']} [{r['variant']} #{r['rep']}]", file=sys.stderr)

    version = subprocess.run([args.claude, "--version"], capture_output=True, text=True).stdout.strip()
    meta = {"started": started, "claude_version": version, "model": args.model, "reps": args.reps,
            "cost": sum(r["cost_usd"] or 0 for r in results)}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{started}.json").write_text(json.dumps({"meta": meta, "results": results}, ensure_ascii=False, indent=2),
                                         encoding="utf-8")
    summary = summarize(results, meta)
    (out / f"{started}.md").write_text(summary, encoding="utf-8")
    print(summary)
    print(f"Saved {out / (started + '.json')}", file=sys.stderr)
    return 0 if all(r["passed"] for r in results if r["variant"] == "skill") else 1


if __name__ == "__main__":
    raise SystemExit(main())
