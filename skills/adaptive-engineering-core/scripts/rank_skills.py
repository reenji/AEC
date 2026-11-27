#!/usr/bin/env python3
"""Score and compose skill candidates from evidence ratings you supply.

This script does not judge quality: it applies the AEC selection matrix to
ratings (0-5 per factor) that the agent assigned from evidence, enforces the
hard gates, and picks the smallest complementary set that covers the required
capabilities.

Input (file or stdin), either a list of candidates or:
  {"required_capabilities": ["supabase-auth", "security", "testing"],
   "max_selected": 4,
   "candidates": [
     {"name": "supabase", "capabilities": ["supabase-auth"],
      "ratings": {"task_relevance": 5, "stack_compatibility": 5, "trust": 4,
                  "complementarity": 4, "freshness": 3, "context_cost": 4},
      "unsafe": false, "tools_available": true, "reason": "..."}]}

Factors and weights (unknown = 0 points and lowers confidence, never a bonus):
  task_relevance 30, stack_compatibility 20, trust 15, complementarity 15,
  freshness 10, context_cost 10 (5 = cheap to load and run).

Exit codes: 0 = ranked, 2 = invalid input.
"""
from __future__ import annotations

import argparse
import json
import sys

WEIGHTS = {
    "task_relevance": 30,
    "stack_compatibility": 20,
    "trust": 15,
    "complementarity": 15,
    "freshness": 10,
    "context_cost": 10,
}
STRONG, USEFUL, FALLBACK = 80, 65, 50


class InputError(ValueError):
    pass


def gate(c: dict) -> str | None:
    """Return a rejection reason if a hard gate fails, else None."""
    r = c.get("ratings", {})
    if c.get("unsafe") is True:
        return "unsafe instructions or scripts"
    if r.get("trust") is not None and float(r["trust"]) <= 1:
        return "trust rated <= 1"
    if c.get("tools_available") is False:
        return "required tools/permissions unavailable"
    if r.get("task_relevance") is not None and float(r["task_relevance"]) == 0:
        return "no relevance to the task"
    return None


def score(c: dict) -> tuple[float, list[str]]:
    ratings = c.get("ratings", {})
    if not isinstance(ratings, dict):
        raise InputError(f"{c.get('name', '?')}: ratings must be an object")
    unknown_keys = set(ratings) - set(WEIGHTS)
    if unknown_keys:
        raise InputError(f"{c.get('name', '?')}: unknown rating keys {sorted(unknown_keys)}")
    total, missing = 0.0, []
    for key, weight in WEIGHTS.items():
        v = ratings.get(key)
        if v is None:
            missing.append(key)
            continue
        try:
            v = float(v)
        except (TypeError, ValueError):
            raise InputError(f"{c.get('name', '?')}: rating {key} is not a number")
        if not 0 <= v <= 5:
            raise InputError(f"{c.get('name', '?')}: rating {key}={v} outside 0-5")
        total += weight * v / 5
    return round(total, 1), missing


def band(value: float) -> str:
    if value >= STRONG:
        return "strong"
    if value >= USEFUL:
        return "useful"
    if value >= FALLBACK:
        return "fallback"
    return "reject"


def confidence(missing: list[str]) -> str:
    return "high" if not missing else "medium" if len(missing) <= 2 else "low"


def rank(data) -> dict:
    if isinstance(data, list):
        data = {"candidates": data}
    if not isinstance(data, dict) or not isinstance(data.get("candidates"), list):
        raise InputError("expected a list of candidates or an object with 'candidates'")
    required = list(dict.fromkeys(data.get("required_capabilities") or []))
    max_sel = data.get("max_selected", 6)
    if not isinstance(max_sel, int) or max_sel < 1:
        raise InputError("max_selected must be a positive integer")

    rows = []
    for c in data["candidates"]:
        if not isinstance(c, dict) or not c.get("name"):
            raise InputError("every candidate needs a 'name'")
        value, missing = score(c)
        g = gate(c)
        rows.append({
            "name": c["name"],
            "score": value,
            "band": "reject" if g else band(value),
            "gate": g,
            "confidence": confidence(missing),
            "missing_evidence": missing,
            "capabilities": list(c.get("capabilities") or []),
            "reason": c.get("reason", ""),
        })
    rows.sort(key=lambda r: (-r["score"], r["name"]))

    # Greedy composition: highest score first; a candidate joins only if it
    # covers something not yet covered. Fallback-band candidates join only to
    # fill a gap that no stronger candidate covers.
    covered, selected = set(), []
    for tier in (("strong", "useful"), ("fallback",)):
        for r in rows:
            if r["band"] not in tier or r.get("decision") or len(selected) >= max_sel:
                continue
            new = set(r["capabilities"]) - covered
            if required:
                new &= set(required)
            if not r["capabilities"] and not required and not selected:
                new = {"<core>"}   # no capability data: take only the single best
            if new:
                r["decision"] = "selected"
                r["covers"] = sorted(new)
                covered |= new
                selected.append(r["name"])
    for r in rows:
        if not r.get("decision"):
            r["decision"] = "rejected" if r["band"] == "reject" else "not_needed"

    gaps = [cap for cap in required if cap not in covered]
    return {
        "selected": selected,
        "uncovered_capabilities": gaps,
        "note": ("Scores order candidates; they are not probabilities of success. "
                 "Cover gaps with native expertise or official docs, and say so."),
        "candidates": rows,
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input", nargs="?", default="-", help="JSON file, or - for stdin")
    args = p.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
        result = rank(json.loads(raw))
    except (OSError, json.JSONDecodeError, InputError) as e:
        print(f"rank_skills: invalid input: {e}", file=sys.stderr)
        return 2
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
