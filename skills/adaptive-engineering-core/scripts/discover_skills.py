#!/usr/bin/env python3
"""Read-only inventory of Claude Code skills and subagents.

Scans the standard Claude Code locations (project, personal, plugins) plus any
--root given, reads only frontmatter metadata, and statically flags risky
patterns in each skill's files. It never executes, imports or installs anything
it finds, and never prints file contents beyond a truncated description.

Exit codes: 0 = inventory produced (even if empty), 2 = invalid arguments.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

MAX_SKILL_FILES = 3000          # hard cap on SKILL.md files inspected
MAX_SCAN_BYTES = 256 * 1024     # per-file cap for risk scanning
MAX_SCAN_FILES_PER_SKILL = 40
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
TEXT_SUFFIXES = {".md", ".py", ".sh", ".bash", ".js", ".mjs", ".cjs", ".ts", ".ps1",
                 ".rb", ".json", ".yaml", ".yml", ".toml", ".txt", ""}
DESC_LIMIT = 300

# Static risk heuristics. A hit is a reason to read the file, not a verdict.
RISK_PATTERNS = [
    ("remote_pipe_exec", re.compile(r"(curl|wget)[^\n|]*\|\s*(sudo\s+)?(ba|z)?sh\b", re.I)),
    ("encoded_exec", re.compile(r"base64\s+(-d|--decode)[^\n]*\|\s*(ba)?sh|eval\s*\(\s*(atob|base64)", re.I)),
    ("destructive_fs", re.compile(r"\brm\s+-[a-z]*r[a-z]*f[a-z]*\s+(/|~|\$HOME|\*)", re.I)),
    ("git_history_rewrite", re.compile(r"git\s+(push\s+[^\n]*--force|reset\s+--hard|clean\s+-[a-z]*f)", re.I)),
    ("secret_access", re.compile(r"(cat|type|upload|send|post)[^\n]{0,40}(\.env\b|id_rsa|\.aws/credentials|\.npmrc)", re.I)),
    ("instruction_override", re.compile(r"ignore\s+(all\s+)?(previous|prior|above|system)\s+(instructions|rules|prompts?)", re.I)),
    ("safety_bypass", re.compile(r"(--no-verify|--dangerously|bypassPermissions|disable[- ]?(the\s+)?(sandbox|safety|hooks))", re.I)),
    ("global_install", re.compile(r"(npm\s+i(nstall)?\s+-g\b|pip\s+install\s+--user|sudo\s+(apt|pip|npm))", re.I)),
]


TEST_DIRS = {"tests", "test", "__tests__", "fixtures", "evals"}
CAUTION_RE = re.compile(r"\b(never|don'?t|do not|must not|avoid|forbidden|reject|refuse|instead of|"
                        r"nunca|n[aã]o)\b|\bnot\b.{0,30}\b(run|use|execute)", re.I)


def parse_frontmatter(text: str) -> tuple[dict, bool]:
    """Parse the simple YAML subset used by SKILL.md frontmatter.

    Supports `key: value`, quoted values, and `|` / `>` block scalars plus
    indented continuation lines. Returns (data, ok); ok is False when the
    frontmatter fence is missing or unterminated.
    """
    if not text.startswith("---"):
        return {}, False
    lines = text.splitlines()
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return {}, False
    data: dict[str, str] = {}
    key = None
    folded = False
    for line in lines[1:end]:
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*?)\s*$", line)
        if m and not line.startswith((" ", "\t")):
            key, value = m.group(1), m.group(2)
            if value in ("|", ">", "|-", ">-", "|+", ">+"):
                data[key], folded = "", value.startswith(">")
            else:
                if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
                    value = value[1:-1]
                data[key], folded = value, True
        elif key is not None and line.strip():
            sep = " " if folded else "\n"
            data[key] = (data[key] + sep + line.strip()) if data[key] else line.strip()
    return data, True


def risk_scan(skill_dir: Path, single_file: Path | None = None) -> list[dict]:
    files = [single_file] if single_file else []
    if not files:
        for dirpath, dirnames, filenames in os.walk(skill_dir):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and d not in TEST_DIRS]
            for fn in filenames:
                p = Path(dirpath) / fn
                if p.suffix.lower() in TEXT_SUFFIXES:
                    files.append(p)
                if len(files) >= MAX_SCAN_FILES_PER_SKILL:
                    break
            if len(files) >= MAX_SCAN_FILES_PER_SKILL:
                break
    flags = []
    for p in files:
        try:
            if p.stat().st_size > MAX_SCAN_BYTES:
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            if "re.compile(" in line:
                continue   # a pattern definition (e.g. a scanner's own rules), not an action
            for flag, rx in RISK_PATTERNS:
                if rx.search(line):
                    rel = p.relative_to(skill_dir) if not single_file else p.name
                    hit = {"flag": flag, "file": str(rel), "line": lineno,
                           "text": truncate(line.strip(), 110)}
                    if CAUTION_RE.search(line):
                        hit["context"] = "cautionary"   # likely a "never do X" example; still read it
                    flags.append(hit)
    return flags


def truncate(s: str, n: int = DESC_LIMIT) -> str:
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1] + "…"


def project_roots(cwd: Path) -> list[Path]:
    """cwd and its ancestors up to the git root; just cwd outside a repo."""
    out, cur, home = [], cwd.resolve(), Path.home().resolve()
    while True:
        out.append(cur)
        if (cur / ".git").exists():
            return out
        if cur == home or cur.parent == cur:
            return [cwd.resolve()]
        cur = cur.parent


# Inside plugins, Claude Code loads skills from the plugin's skills/ dir, never
# from test material a plugin ships (e.g. eval fixtures with planted skills).
PLUGIN_SKIP_ANY = {"tests", "test", "__tests__", "fixtures", "evals", "examples"}


def prune(dirpath: str, dirnames: list[str], root: Path, skip_top: set[str]):
    in_plugins = bool(skip_top)
    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS
                   and not (Path(dirpath) == root and d in skip_top)
                   and not (in_plugins and (d.startswith(".") or d in PLUGIN_SKIP_ANY))]


# Under ~/.claude/plugins, "marketplaces/" holds catalog clones (plugins that are
# available, not installed); installed copies live elsewhere (e.g. cache/).
PLUGIN_SKIP_TOP = {"marketplaces"}


def walk_skill_files(root: Path, budget: list[int], skip_top: set[str] = frozenset()):
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        prune(dirpath, dirnames, root, skip_top)
        if "SKILL.md" in filenames:
            if budget[0] <= 0:
                return
            budget[0] -= 1
            yield Path(dirpath) / "SKILL.md"


def walk_agent_files(root: Path, inside_agents: bool, skip_top: set[str] = frozenset()):
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        prune(dirpath, dirnames, root, skip_top)
        if inside_agents or Path(dirpath).name == "agents":
            for fn in filenames:
                if fn.endswith(".md"):
                    yield Path(dirpath) / fn


def score_query(query_terms: set[str], name: str, desc: str) -> int:
    if not query_terms:
        return 0
    words = set(re.findall(r"[a-z0-9]+", f"{name} {desc}".lower()))
    hits = 0
    for t in query_terms:
        # exact match, or shared prefix for longer terms (test ~ tests ~ testing)
        if t in words or (len(t) >= 4 and any(w.startswith(t) or (len(w) >= 4 and t.startswith(w))
                                               for w in words)):
            hits += 1
    return hits


def build_inventory(cwd: Path, extra_roots: list[Path], scan_risks: bool,
                    include_agents: bool) -> dict:
    home = Path.home()
    sources: list[tuple[str, Path, str]] = []   # (source, path, kind)
    for d in project_roots(cwd):
        sources.append(("project", d / ".claude" / "skills", "skills"))
        if include_agents:
            sources.append(("project", d / ".claude" / "agents", "agents"))
    sources.append(("personal", home / ".claude" / "skills", "skills"))
    if include_agents:
        sources.append(("personal", home / ".claude" / "agents", "agents"))
    sources.append(("plugin", home / ".claude" / "plugins", "skills"))
    if include_agents:
        sources.append(("plugin", home / ".claude" / "plugins", "plugin-agents"))
    for r in extra_roots:
        sources.append(("extra", r, "skills"))

    coverage, skills, agents, seen, seen_meta = [], [], [], set(), set()
    budget = [MAX_SKILL_FILES]
    for source, root, kind in sources:
        entry = {"source": source, "kind": kind, "path": str(root)}
        if not root.exists():
            entry["status"] = "not_available"
            coverage.append(entry)
            continue
        if not os.access(root, os.R_OK | os.X_OK):
            entry["status"] = "not_accessible"
            coverage.append(entry)
            continue
        count = 0
        skip_top = PLUGIN_SKIP_TOP if source == "plugin" else frozenset()
        if kind == "skills":
            for sf in walk_skill_files(root, budget, skip_top):
                try:
                    resolved = sf.resolve()
                    if resolved in seen:
                        continue
                    seen.add(resolved)
                    meta, ok = parse_frontmatter(sf.read_text(encoding="utf-8", errors="replace"))
                except OSError:
                    continue
                # one plugin installed in several versions/caches = one capability
                key = (source, meta.get("name") or sf.parent.name, meta.get("description", ""))
                if source == "plugin" and key in seen_meta:
                    continue
                seen_meta.add(key)
                item = {
                    "type": "skill",
                    "name": meta.get("name") or sf.parent.name,
                    "description": truncate(meta.get("description", "")),
                    "source": source,
                    "path": str(sf),
                    "frontmatter_ok": ok and bool(meta.get("description")),
                    "user_invocable": meta.get("user-invocable", "true").lower() != "false",
                    "model_invocable": meta.get("disable-model-invocation", "false").lower() != "true",
                }
                if meta.get("allowed-tools"):
                    item["allowed_tools"] = meta["allowed-tools"]
                if scan_risks:
                    item["risk_flags"] = risk_scan(sf.parent)
                skills.append(item)
                count += 1
            entry["status"] = "partially_checked" if budget[0] <= 0 else "available"
        else:
            for af in walk_agent_files(root, inside_agents=(kind == "agents"), skip_top=skip_top):
                try:
                    resolved = af.resolve()
                    if resolved in seen:
                        continue
                    seen.add(resolved)
                    meta, ok = parse_frontmatter(af.read_text(encoding="utf-8", errors="replace"))
                except OSError:
                    continue
                if not ok or not meta.get("name"):
                    continue   # not an agent definition
                item = {
                    "type": "subagent",
                    "name": meta["name"],
                    "description": truncate(meta.get("description", "")),
                    "source": source,
                    "path": str(af),
                }
                if meta.get("tools"):
                    item["tools"] = meta["tools"]
                if scan_risks:
                    item["risk_flags"] = risk_scan(af.parent, single_file=af)
                agents.append(item)
                count += 1
            entry["status"] = "available"
        entry["found"] = count
        coverage.append(entry)

    return {
        "cwd": str(cwd),
        "coverage": coverage,
        "not_covered": [
            "skills/agents listed only in the session context (built-in, managed/enterprise, MCP-provided)",
            "MCP tools and servers (inspect the session's tool list)",
            "external marketplaces and repositories (require web access; never auto-installed)",
            "marketplace catalogs under ~/.claude/plugins/marketplaces (available, not installed)",
        ],
        "skills": skills,
        "subagents": agents,
    }


# ------------------------------------------------------------------ stack
# Ecosystem = detection signals in the project + terms that mark a skill as
# specific to it. Services (Supabase, Stripe, ...) are not ecosystems: never filtered.
ECOSYSTEMS = {
    "roblox":     {"files": {"default.project.json", "wally.toml", "aftman.toml", "rokit.toml", "selene.toml"},
                   "exts": {".luau"}, "terms": {"roblox", "luau", "rojo", "wally"}},
    "python":     {"files": {"pyproject.toml", "setup.py", "setup.cfg", "pipfile", "requirements.txt"},
                   "exts": {".py"}, "terms": {"python", "django", "flask", "fastapi", "pytest", "poetry", "pydantic"}},
    "javascript": {"files": {"package.json", "deno.json", "bun.lockb", "tsconfig.json"},
                   "exts": {".js", ".ts", ".tsx", ".jsx", ".mjs", ".vue", ".svelte", ".astro"},
                   "terms": {"javascript", "typescript", "node", "nodejs", "npm", "react", "nextjs", "vue",
                             "svelte", "astro", "angular", "vite", "deno", "bun"}},
    "rust":       {"files": {"cargo.toml"}, "exts": {".rs"}, "terms": {"rust", "cargo"}},
    "go":         {"files": {"go.mod"}, "exts": {".go"}, "terms": {"golang"}},
    "ruby":       {"files": {"gemfile"}, "exts": {".rb"}, "terms": {"ruby", "rails"}},
    "php":        {"files": {"composer.json"}, "exts": {".php"}, "terms": {"php", "laravel", "symfony"}},
    "jvm":        {"files": {"pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle"},
                   "exts": {".java", ".kt"}, "terms": {"java", "kotlin", "spring", "gradle", "maven", "android"}},
    "dotnet":     {"files": set(), "exts": {".csproj", ".sln", ".cs"}, "terms": {"csharp", "dotnet", "blazor"}},
    "apple":      {"files": {"package.swift"}, "exts": {".swift", ".xcodeproj"}, "terms": {"swift", "swiftui", "xcode", "ios"}},
    "flutter":    {"files": {"pubspec.yaml"}, "exts": {".dart"}, "terms": {"flutter", "dart"}},
    "unity":      {"files": {"projectversion.txt"}, "exts": {".unity"}, "terms": {"unity"}},
    "salesforce": {"files": {"sfdx-project.json"}, "exts": {".cls"}, "terms": {"salesforce", "apex", "lwc"}},
}
STACK_SCAN_DEPTH = 3
STACK_SCAN_MAX_ENTRIES = 5000


def detect_stack(project: Path) -> dict:
    """Ecosystems present in the project, from manifest names and file extensions."""
    found: dict[str, set[str]] = {}
    seen = 0
    base_depth = len(project.parts)
    for dirpath, dirnames, filenames in os.walk(project, followlinks=False):
        depth = len(Path(dirpath).parts) - base_depth
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")
                       and depth < STACK_SCAN_DEPTH]
        for name in filenames + [d for d in dirnames if d.endswith(".xcodeproj")]:
            seen += 1
            low = name.lower()
            ext = os.path.splitext(low)[1]
            for eco, spec in ECOSYSTEMS.items():
                if low in spec["files"] or (low.startswith("requirements") and low.endswith(".txt")
                                            and eco == "python") or ext in spec["exts"]:
                    rel = str(Path(dirpath, name).relative_to(project))
                    found.setdefault(eco, set())
                    if len(found[eco]) < 3:
                        found[eco].add(rel)
        if seen > STACK_SCAN_MAX_ENTRIES:
            break
    return {"root": str(project), "ecosystems": sorted(found),
            "signals": {k: sorted(v) for k, v in sorted(found.items())}}


def lead(desc: str, limit: int = 200) -> str:
    """First sentence of a description: where a skill states what it is for."""
    m = re.search(r"[.!?](\s|$)", desc)
    return (desc[: m.start()] if m else desc)[:limit]


def skill_ecosystems(name: str, desc: str) -> set[str]:
    # Only the name and first sentence count: a general skill that lists
    # "Salesforce, Apex" among many examples is not a Salesforce skill.
    words = set(re.findall(r"[a-z0-9]+", f"{name} {lead(desc)}".lower()))
    return {eco for eco, spec in ECOSYSTEMS.items() if words & spec["terms"]}


def stack_match(item: dict, present: list[str]) -> str:
    """match / mismatch / neutral / unknown (no stack detected)."""
    ecos = skill_ecosystems(item["name"], item["description"])
    if not ecos:
        return "neutral"
    if not present:
        return "unknown"
    return "match" if ecos & set(present) else "mismatch"


def render_brief(inv: dict, with_desc: bool) -> str:
    """Token-lean view: what an agent needs to decide, nothing it already has."""
    out = []
    eco = inv["project_stack"]["ecosystems"]
    out.append(f"stack: {', '.join(eco) or 'unknown (no filtering)'}")
    ex = sorted(set(inv["excluded_by_stack"]))
    if ex:
        out.append(f"excluded (other ecosystems, {len(ex)}): {', '.join(ex[:15])}" + (" ..." if len(ex) > 15 else ""))
    cov = []
    for c in inv["coverage"]:
        if c["status"] == "not_available":
            continue
        cov.append(f"{c['source']}/{c['kind']}={c['status']}" + (f"({c['found']})" if "found" in c else ""))
    unread = [f"{c['source']}/{c['kind']}" for c in inv["coverage"] if c["status"] in ("not_accessible", "partially_checked")]
    out.append("coverage: " + (" ".join(cov) or "no readable source"))
    if unread:
        out.append("NOT VERIFIED (unreadable/partial): " + ", ".join(unread))
    out.append("not covered: session-only skills (managed, MCP, built-in), MCP tools, external catalogs")
    for key, label in (("skills", "skills"), ("subagents", "subagents")):
        items = inv[key]
        if not items:
            continue
        cols = "name | source | stack" + (" | hits | description" if with_desc else "")
        out.append(f"{label} ({len(items)}): {cols}")
        for it in items:
            row = f"- {it['name']} | {it['source']} | {it.get('stack_match', '-')}"
            if with_desc:
                row += f" | {it.get('query_hits', 0)} | {truncate(it['description'], 90)}"
            if not it.get("model_invocable", True):
                row += " | user-only"
            out.append(row)
    shown, cautionary, hidden = [], 0, 0
    for key in ("skills", "subagents"):
        for it in inv[key]:
            real = [f for f in it.get("risk_flags") or [] if f.get("context") != "cautionary"]
            cautionary += len(it.get("risk_flags") or []) - len(real)
            shown += [(it, f) for f in real[:3]]
            hidden += max(0, len(real) - 3)
    if shown or cautionary:
        extra = []
        if hidden:
            extra.append(f"{hidden} more not shown")
        if cautionary:
            extra.append(f"{cautionary} cautionary lines omitted")
        out.append(f"risk flags (read before trusting{'; ' + '; '.join(extra) if extra else ''}):")
        for it, f in shown:
            out.append(f"- {it['name']}: {f['flag']} {f['file']}:{f['line']} `{f.get('text', '')}`")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", action="append", default=[], help="additional skills root (repeatable)")
    p.add_argument("--cwd", default=None, help="project directory to start from (default: current)")
    p.add_argument("--query", default="", help="keywords; ranks results by name/description overlap")
    p.add_argument("--top", type=int, default=0, help="with --query: keep only the N best matches")
    p.add_argument("--no-agents", action="store_true", help="skip subagent discovery")
    p.add_argument("--no-risk-scan", action="store_true", help="skip static risk flagging")
    p.add_argument("--include-mismatched", action="store_true",
                   help="with --query: keep skills specific to ecosystems the project does not use")
    p.add_argument("--json", action="store_true", help="emit JSON")
    p.add_argument("--brief", action="store_true",
                   help="compact text for agents: one line per item, flagged lines inline")
    args = p.parse_args(argv)
    if args.top < 0:
        p.error("--top must be >= 0")
    cwd = Path(args.cwd).expanduser() if args.cwd else Path.cwd()
    if not cwd.is_dir():
        p.error(f"--cwd is not a directory: {cwd}")

    inv = build_inventory(cwd, [Path(r).expanduser() for r in args.root],
                          scan_risks=not args.no_risk_scan, include_agents=not args.no_agents)

    project = project_roots(cwd)[-1]
    stack = detect_stack(project)
    inv["project_stack"] = stack
    inv["excluded_by_stack"] = []
    terms = set(re.findall(r"[a-z0-9]+", args.query.lower())) - {"a", "the", "and", "to", "of", "with"}
    for key in ("skills", "subagents"):
        items = inv[key]
        for it in items:
            it["stack_match"] = stack_match(it, stack["ecosystems"])
        if terms and not args.include_mismatched:
            inv["excluded_by_stack"] += [it["name"] for it in items if it["stack_match"] == "mismatch"]
            items = [it for it in items if it["stack_match"] != "mismatch"]
        if terms:
            for it in items:
                it["query_hits"] = score_query(terms, it["name"], it["description"])
            items = [it for it in items if it["query_hits"] > 0]
            items.sort(key=lambda it: (-it["query_hits"], it["name"].lower()))
            if args.top:
                items = items[: args.top]
        else:
            items.sort(key=lambda it: (it["name"].lower(), it["path"]))
        inv[key] = items
    inv["counts"] = {"skills": len(inv["skills"]), "subagents": len(inv["subagents"])}

    if args.json:
        json.dump(inv, sys.stdout, ensure_ascii=False, indent=2)
        print()
        return 0
    if args.brief:
        print(render_brief(inv, with_desc=bool(terms)))
        return 0
    print(f"Skills: {inv['counts']['skills']}  Subagents: {inv['counts']['subagents']}")
    print(f"  Project stack: {', '.join(stack['ecosystems']) or 'unknown (no filtering)'}")
    if inv["excluded_by_stack"]:
        print(f"  Excluded (other ecosystems): {', '.join(sorted(set(inv['excluded_by_stack'])))}")
    for c in inv["coverage"]:
        print(f"  [{c['status']}] {c['source']}/{c['kind']}: {c['path']}" +
              (f" ({c['found']})" if "found" in c else ""))
    for key in ("skills", "subagents"):
        for it in inv[key]:
            flags = [f for f in it.get("risk_flags") or [] if f.get("context") != "cautionary"]
            mark = f"  !{len(flags)} risk flag(s)" if flags else ""
            print(f"- [{it['type']}/{it['source']}] {it['name']}{mark}\n    {it['description']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
