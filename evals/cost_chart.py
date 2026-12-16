#!/usr/bin/env python3
"""Render docs/cost-history.json as light and dark SVG line charts for the README.

Usage: python3 evals/cost_chart.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

THEMES = {  # dataviz reference palette: categorical slots 1-2, text inks, surfaces
    "light": {"surface": "#ffffff", "grid": "#e6e6e6", "text": "#191919", "muted": "#666666",
              "skill": "#257de0", "baseline": "#f47230"},
    "dark": {"surface": "#191919", "grid": "#333333", "text": "#efefef", "muted": "#9c9c9c",
             "skill": "#338ced", "baseline": "#e76624"},
}
W, H = 820, 380
L, R, T, B = 64, 170, 64, 56          # plot margins; R leaves room for direct labels
Y0, Y1 = 0.20, 0.50                   # y range in USD


def render(data, t):
    pts = data["points"]
    n = len(pts)
    x = lambda i: L + (W - L - R) * (i / (n - 1) if n > 1 else 0.5)
    y = lambda v: T + (H - T - B) * (1 - (v - Y0) / (Y1 - Y0))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           f'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif" role="img" '
           f'aria-label="AEC cost per run by eval round, skill vs baseline">',
           f'<rect width="{W}" height="{H}" rx="8" fill="{t["surface"]}"/>',
           f'<text x="{L}" y="28" font-size="15" font-weight="600" fill="{t["text"]}">Cost per run (USD)</text>',
           f'<text x="{L}" y="47" font-size="12" fill="{t["muted"]}">{data["metric"].split(", ")[1]}</text>']
    for v in (0.20, 0.30, 0.40, 0.50):
        out += [f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{t["grid"]}" stroke-width="1"/>',
                f'<text x="{L - 10}" y="{y(v) + 4:.1f}" font-size="12" text-anchor="end" fill="{t["muted"]}">${v:.2f}</text>']
    ty = y(data["target"])
    out += [f'<line x1="{L}" x2="{W - R}" y1="{ty:.1f}" y2="{ty:.1f}" stroke="{t["muted"]}" stroke-width="1"/>',
            f'<text x="{L + 6}" y="{ty - 6:.1f}" font-size="11" fill="{t["muted"]}">target ${data["target"]:.3f}</text>']
    for i, p in enumerate(pts):
        out.append(f'<text x="{x(i):.1f}" y="{H - B + 22}" font-size="12" text-anchor="middle" fill="{t["muted"]}">{p["label"]}</text>')
    legend_x = W - R - 210
    for j, (key, name) in enumerate((("skill", "AEC skill"), ("baseline", "Baseline (no AEC)"))):
        lx = legend_x + j * 100
        out += [f'<rect x="{lx}" y="20" width="12" height="3" rx="1.5" fill="{t[key]}"/>',
                f'<text x="{lx + 18}" y="25" font-size="12" fill="{t["text"]}">{name}</text>']
    for key, name in (("baseline", "Baseline"), ("skill", "AEC skill")):
        path = " ".join(f'{"M" if i == 0 else "L"}{x(i):.1f},{y(p[key]):.1f}' for i, p in enumerate(pts))
        out.append(f'<path d="{path}" fill="none" stroke="{t[key]}" stroke-width="2" stroke-linejoin="round"/>')
        for i, p in enumerate(pts):
            out.append(f'<circle cx="{x(i):.1f}" cy="{y(p[key]):.1f}" r="4" fill="{t[key]}" stroke="{t["surface"]}" stroke-width="2">'
                       f'<title>{p["label"]}: {name} ${p[key]:.3f}</title></circle>')
        last = pts[-1][key]
        out.append(f'<text x="{x(n - 1) + 12:.1f}" y="{y(last) + 4:.1f}" font-size="12" fill="{t["text"]}">{name} ${last:.3f}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    data = json.loads((DOCS / "cost-history.json").read_text())
    assert all(Y0 <= p[k] <= Y1 for p in data["points"] for k in ("skill", "baseline")), "value outside y range"
    for mode, theme in THEMES.items():
        (DOCS / f"cost-history-{mode}.svg").write_text(render(data, theme), encoding="utf-8")
        print(f"wrote docs/cost-history-{mode}.svg")


if __name__ == "__main__":
    main()
