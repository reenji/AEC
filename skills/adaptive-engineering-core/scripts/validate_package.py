#!/usr/bin/env python3
"""Validate a skill package's structure without executing any of its code.

Checks: SKILL.md frontmatter, name/description rules, unknown frontmatter
keys, body length, that every relative file path referenced from Markdown
exists, no empty files, and that bundled Python scripts compile (compile only;
nothing is imported or run).

Exit codes: 0 = no errors (warnings allowed), 1 = errors found, 2 = bad usage.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

# Fields documented at https://code.claude.com/docs/en/skills (checked 2026-11).
KNOWN_FIELDS = {
    "name", "description", "when_to_use", "argument-hint", "arguments",
    "disable-model-invocation", "user-invocable", "allowed-tools", "disallowed-tools",
    "model", "effort", "context", "agent", "background", "hooks", "paths", "shell",
    "metadata", "license", "compatibility", "version",
}
# Fields accepted by claude.ai uploads and the Skills API (others are hard errors there).
PORTABLE_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LISTING_CAP = 1536
BODY_LINE_LIMIT = 500
REF_RE = re.compile(r"(?<![\w/.$}-])((?:references|scripts|tests|examples|schemas)/[\w./-]+\.\w+)")


def load_parser():
    here = Path(__file__).resolve().parent / "discover_skills.py"
    spec = importlib.util.spec_from_file_location("aec_discover", here)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.parse_frontmatter


def validate(pkg: Path) -> dict:
    errors, warnings = [], []
    skill = pkg / "SKILL.md"
    if not skill.is_file():
        return {"errors": ["SKILL.md not found"], "warnings": []}
    text = skill.read_text(encoding="utf-8")
    meta, ok = load_parser()(text)
    if not ok:
        errors.append("frontmatter missing or not closed with ---")

    name = meta.get("name", pkg.name)
    if not NAME_RE.fullmatch(name) or len(name) > 64:
        errors.append(f"name '{name}' must be lowercase letters/digits/hyphens, <= 64 chars")
    if name != pkg.name:
        warnings.append(f"name '{name}' differs from directory '{pkg.name}'")
    if name.startswith(("anthropic", "claude")) or name == "synced":
        errors.append(f"name '{name}' uses a reserved prefix")

    desc = meta.get("description", "")
    if not desc:
        errors.append("description is missing")
    elif len(desc) > 1024:
        errors.append(f"description is {len(desc)} chars (> 1024, the portable limit)")
    model_invocable = meta.get("disable-model-invocation", "false").lower() not in ("true", "yes", "on", "1")
    if desc and model_invocable and not desc.lower().startswith("use when"):
        warnings.append("description should start with 'Use when' (triggers, not a workflow summary)")
    if len(desc) + len(meta.get("when_to_use", "")) > LISTING_CAP:
        warnings.append(f"description + when_to_use exceed {LISTING_CAP} chars and will be truncated")

    unknown = sorted(set(meta) - KNOWN_FIELDS)
    if unknown:
        warnings.append(f"frontmatter keys not documented by Claude Code (ignored): {unknown}")
    nonportable = sorted(set(meta) - PORTABLE_FIELDS)
    if nonportable:
        warnings.append(f"keys {nonportable} are Claude Code only; claude.ai uploads reject them")

    lines = text.splitlines()
    body_start = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), 0) + 1
    if len(lines) - body_start > BODY_LINE_LIMIT:
        warnings.append(f"SKILL.md body has {len(lines) - body_start} lines (> {BODY_LINE_LIMIT})")

    for md in sorted(pkg.rglob("*.md")):
        if any(part.startswith(".") for part in md.relative_to(pkg).parts):
            continue
        content = md.read_text(encoding="utf-8")
        # skip fenced code blocks: they show example trees, not real links
        content = re.sub(r"```.*?```", "", content, flags=re.S)
        for ref in sorted(set(REF_RE.findall(content))):
            ref = ref.rstrip(".")
            if not (pkg / ref).exists():
                errors.append(f"{md.relative_to(pkg)} references missing file {ref}")

    for f in sorted(pkg.rglob("*")):
        rel = f.relative_to(pkg)
        if f.is_dir() or "__pycache__" in rel.parts or any(p.startswith(".") for p in rel.parts):
            continue
        if f.stat().st_size == 0 and f.name != "__init__.py":
            errors.append(f"empty file {rel}")
        if f.suffix == ".py":
            try:
                compile(f.read_text(encoding="utf-8"), str(rel), "exec")
            except SyntaxError as e:
                errors.append(f"{rel}: syntax error line {e.lineno}: {e.msg}")
    return {"errors": errors, "warnings": warnings}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("package", nargs="?", default=str(Path(__file__).resolve().parent.parent),
                   help="skill directory (default: this skill)")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    pkg = Path(args.package).expanduser()
    if not pkg.is_dir():
        print(f"validate_package: not a directory: {pkg}", file=sys.stderr)
        return 2
    res = validate(pkg)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        for e in res["errors"]:
            print(f"ERROR   {e}")
        for w in res["warnings"]:
            print(f"WARNING {w}")
        print("PASS" if not res["errors"] else f"FAIL ({len(res['errors'])} error(s))")
    return 1 if res["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
