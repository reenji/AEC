#!/usr/bin/env python3
"""AEC project memory: remember what worked in a repository to skip rediscovery.

Stores, per repository, outside the repository (plugin data directory):
  - verified commands (e.g. test="npm test"),
  - recent selections: capability keywords -> skills used, profile, gate,
  - a fingerprint of the installed skills, so a selection is reused only while
    the same skills are installed.
Never stores task text, file contents or secrets; values that look like
credentials are refused.

  memory.py get     [--data-dir D] [--cwd C]
  memory.py record  [--data-dir D] [--cwd C] --caps a,b --skills x,y --profile P --gate G [--command name=cmd]...
  memory.py forget  [--data-dir D] [--cwd C]
  memory.py where   [--data-dir D]

Data dir: --data-dir if it is an absolute, expanded path; else $AEC_DATA_DIR;
else ~/.claude/aec-data. Set AEC_MEMORY=off to disable reads and writes.
Exit codes: 0 ok, 2 invalid arguments or refused value.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import sys
import tempfile
from pathlib import Path

MAX_SELECTIONS = 20
SHOW_SELECTIONS = 5
ITEM_RE = re.compile(r"^[a-z0-9][a-z0-9:_.\-]{0,63}$")
CMD_NAME_RE = re.compile(r"^[a-z][a-z0-9_-]{0,19}$")
PROFILES = {"FAST", "STANDARD", "DEEP"}
GATES = {"PASS", "PARTIAL", "FAIL", "BLOCKED"}
SECRETISH = re.compile(
    r"(api[_-]?key|token|secret|passw(or)?d|bearer|authorization|private[_-]?key"
    r"|\b[A-Z][A-Z0-9_]{2,}=\S|sk_(live|test)_|gh[pousr]_[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{12,}"
    r"|\b(?=[A-Za-z0-9]*\d)(?=[A-Za-z0-9]*[A-Za-z])[A-Za-z0-9]{32,}\b)", re.I)


def load_discover():
    here = Path(__file__).resolve().parent / "discover_skills.py"
    spec = importlib.util.spec_from_file_location("aec_discover_mem", here)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def data_dir(arg: str | None) -> Path:
    if arg and "${" not in arg and "$" not in arg[:1] and os.path.isabs(arg):
        return Path(arg)
    env = os.environ.get("AEC_DATA_DIR")
    if env and os.path.isabs(env):
        return Path(env)
    return Path.home() / ".claude" / "aec-data"


def project_root(cwd: Path, disc) -> Path:
    roots = disc.project_roots(cwd)
    return roots[-1]


def project_file(ddir: Path, root: Path) -> Path:
    key = hashlib.sha256(str(root.resolve()).encode()).hexdigest()[:16]
    return ddir / "projects" / f"{key}.json"


def fingerprint(cwd: Path, disc) -> str:
    inv = disc.build_inventory(cwd, [], scan_risks=False, include_agents=True)
    names = sorted({f"{i['type']}:{i['source']}:{i['name']}" for i in inv["skills"] + inv["subagents"]})
    return hashlib.sha256("\n".join(names).encode()).hexdigest()[:12]


def read(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(path.parent, 0o700)
    except OSError:
        pass
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def split_items(value: str, what: str) -> list[str]:
    items = [v.strip().lower() for v in value.split(",") if v.strip()]
    if not items or len(items) > 12:
        raise ValueError(f"{what}: give 1-12 comma-separated items")
    bad = [v for v in items if not ITEM_RE.fullmatch(v)]
    if bad:
        raise ValueError(f"{what}: invalid item(s) {bad} (lowercase keywords/names only)")
    return sorted(dict.fromkeys(items))


def parse_command(raw: str) -> tuple[str, str]:
    if "=" not in raw:
        raise ValueError(f"--command must be name=cmd, got {raw!r}")
    name, cmd = raw.split("=", 1)
    name, cmd = name.strip().lower(), cmd.strip()
    if not CMD_NAME_RE.fullmatch(name):
        raise ValueError(f"--command name {name!r} invalid")
    if not cmd or len(cmd) > 200 or "\n" in cmd:
        raise ValueError(f"--command {name}: 1-200 chars, single line")
    if SECRETISH.search(cmd):
        raise ValueError(f"--command {name}: refused, looks like it may contain a credential")
    return name, cmd


def cmd_get(args, disc) -> int:
    cwd = Path(args.cwd or os.getcwd())
    root = project_root(cwd, disc)
    path = project_file(data_dir(args.data_dir), root)
    data = read(path)
    if not data:
        print(f"memory: none for {root}")
        return 0
    fp_now = fingerprint(cwd, disc)
    same = data.get("fingerprint") == fp_now
    print(f"memory: {root}")
    print(f"fingerprint: {'same' if same else 'changed (installed skills differ; rediscover)'}")
    cmds = data.get("commands") or {}
    if cmds:
        print("commands: " + "; ".join(f"{k}={v}" for k, v in sorted(cmds.items())))
    sels = (data.get("selections") or [])[:SHOW_SELECTIONS]
    if sels:
        print("selections (newest first):")
        for s in sels:
            n = f" x{s['count']}" if s.get("count", 1) > 1 else ""
            print(f"- caps: {','.join(s['caps'])} | skills: {','.join(s['skills'])} | "
                  f"{s['profile']} {s['gate']}{n} | {s['date']}")
    return 0


def cmd_record(args, disc) -> int:
    caps = split_items(args.caps, "--caps")
    skills = split_items(args.skills, "--skills")
    profile, gate = args.profile.upper(), args.gate.upper()
    if profile not in PROFILES:
        raise ValueError(f"--profile must be one of {sorted(PROFILES)}")
    if gate not in GATES:
        raise ValueError(f"--gate must be one of {sorted(GATES)}")
    commands = dict(parse_command(c) for c in args.command)

    cwd = Path(args.cwd or os.getcwd())
    root = project_root(cwd, disc)
    path = project_file(data_dir(args.data_dir), root)
    data = read(path) or {"root": str(root), "selections": [], "commands": {}}
    today = dt.date.today().isoformat()
    sels = [s for s in data.get("selections", []) if isinstance(s, dict)]
    match = next((s for s in sels if s.get("caps") == caps and s.get("skills") == skills), None)
    if match:
        sels.remove(match)
        match.update(profile=profile, gate=gate, date=today, count=match.get("count", 1) + 1)
        entry = match
    else:
        entry = {"caps": caps, "skills": skills, "profile": profile, "gate": gate, "date": today, "count": 1}
    data["selections"] = [entry] + sels[: MAX_SELECTIONS - 1]
    data["commands"] = {**(data.get("commands") or {}), **commands}
    data["fingerprint"] = fingerprint(cwd, disc)
    data["root"] = str(root)
    write(path, data)
    print(f"memory: recorded for {root}")
    return 0


def cmd_forget(args, disc) -> int:
    root = project_root(Path(args.cwd or os.getcwd()), disc)
    path = project_file(data_dir(args.data_dir), root)
    if path.exists():
        path.unlink()
        print(f"memory: forgot {root}")
    else:
        print(f"memory: none for {root}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("get", "record", "forget", "where"):
        sp = sub.add_parser(name)
        sp.add_argument("--data-dir", default=None)
        sp.add_argument("--cwd", default=None)
        if name == "record":
            sp.add_argument("--caps", required=True)
            sp.add_argument("--skills", required=True)
            sp.add_argument("--profile", required=True)
            sp.add_argument("--gate", required=True)
            sp.add_argument("--command", action="append", default=[], help="name=cmd (repeatable)")
    args = p.parse_args(argv)
    if os.environ.get("AEC_MEMORY", "").lower() in ("off", "0", "false", "no"):
        print("memory: off (AEC_MEMORY)")
        return 0
    if args.cmd == "where":
        print(data_dir(args.data_dir))
        return 0
    if args.cwd and not Path(args.cwd).is_dir():
        print(f"memory: --cwd is not a directory: {args.cwd}", file=sys.stderr)
        return 2
    disc = load_discover()
    try:
        return {"get": cmd_get, "record": cmd_record, "forget": cmd_forget}[args.cmd](args, disc)
    except ValueError as e:
        print(f"memory: refused: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
