#!/usr/bin/env python3
"""Gera assets/contribuicoes.svg com o gráfico de contribuições do último ano.

Uso (precisa do gh logado):  python3 scripts/contribuicoes.py
Depois é só commitar o SVG.
"""
import json
from datetime import date
import subprocess
import sys
from pathlib import Path

USER = "jeantody"
OUT = Path(__file__).resolve().parent.parent / "assets" / "contribuicoes.svg"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}"""

LEVEL = {
    "NONE": "#16121f",
    "FIRST_QUARTILE": "#3b1640",
    "SECOND_QUARTILE": "#6b1f6e",
    "THIRD_QUARTILE": "#b02aa8",
    "FOURTH_QUARTILE": "#ff2bd6",
}
MESES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fetch():
    out = subprocess.run(
        ["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"login={USER}"],
        check=True, capture_output=True, text=True,
    ).stdout
    return json.loads(out)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def build(cal):
    cell, gap = 15, 4
    step = cell + gap
    weeks = cal["weeks"]
    x0, y0 = 1200 / 2 - len(weeks) * step / 2 + gap / 2 + 18, 70
    grid_w = len(weeks) * step
    parts = []
    last_month = None
    best = max((d for w in weeks for d in w["contributionDays"]), key=lambda d: d["contributionCount"])
    active = sum(1 for w in weeks for d in w["contributionDays"] if d["contributionCount"] > 0)

    for wi, w in enumerate(weeks):
        x = x0 + wi * step
        first = w["contributionDays"][0]["date"]
        m = int(first[5:7]) - 1
        if m != last_month and int(first[8:10]) <= 7:
            parts.append(f'<text class="lbl" x="{x:.0f}" y="{y0 - 12}">{MESES[m]}</text>')
            last_month = m
        delay = wi * 0.025
        for d in w["contributionDays"]:
            wd = date.fromisoformat(d["date"]).isoweekday() % 7
            y = y0 + wd * step
            color = LEVEL[d["contributionLevel"]]
            hot = ' class="hot"' if d["contributionLevel"] == "FOURTH_QUARTILE" else ""
            parts.append(
                f'<rect{hot} x="{x:.0f}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{color}" '
                f'style="animation-delay:{delay:.2f}s"><title>{d["date"]}: {d["contributionCount"]}</title></rect>'
            )

    dias = ["", "Mon", "", "Wed", "", "Fri", ""]
    for i, nome in enumerate(dias):
        if nome:
            parts.append(f'<text class="lbl" x="{x0 - 10:.0f}" y="{y0 + i * step + 12}" text-anchor="end">{nome}</text>')

    y_leg = y0 + 7 * step + 34
    legend = "".join(
        f'<rect x="{x0 + grid_w - 150 + i * 22:.0f}" y="{y_leg - 13}" width="15" height="15" rx="3" fill="{c}"/>'
        for i, c in enumerate(LEVEL.values())
    )
    h = y_leg + 30
    total = cal["totalContributions"]
    melhor = MESES[int(best["date"][5:7]) - 1] + " " + str(int(best["date"][8:10]))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{h}" viewBox="0 0 1200 {h}">
  <defs>
    <linearGradient id="scan" x1="0" x2="1">
      <stop offset="0" stop-color="#00e5ff" stop-opacity="0"/>
      <stop offset=".85" stop-color="#00e5ff" stop-opacity=".18"/>
      <stop offset="1" stop-color="#00e5ff" stop-opacity=".7"/>
    </linearGradient>
  </defs>
  <style>
    text {{ font-family: 'JetBrains Mono','Fira Code',Consolas,'DejaVu Sans Mono',monospace; }}
    .lbl {{ fill: #6f6890; font-size: 12px; }}
    .t {{ fill: #d6d1ee; font-size: 15px; }}
    .k {{ fill: #ff2bd6; font-weight: 700; }}
    rect[rx="3"] {{ animation: in .5s ease-out backwards; }}
    .hot {{ animation: in .5s ease-out backwards, hot 2.8s 1.6s infinite ease-in-out; }}
    .sweep {{ animation: sweep 6s 1.4s infinite linear; }}
    @keyframes in {{ from {{ opacity: 0; }} }}
    @keyframes hot {{ 50% {{ fill: #ffd1f5; }} }}
    @keyframes sweep {{ from {{ transform: translateX(0); }} to {{ transform: translateX({grid_w + 60:.0f}px); }} }}
  </style>
  <rect width="1200" height="{h}" rx="12" fill="#0a0911" stroke="#2a2140" stroke-width="2"/>
  {"".join(parts)}
  <rect class="sweep" x="{x0 - 60:.0f}" y="{y0 - 6}" width="60" height="{7 * step + 8}" fill="url(#scan)"/>
  <text class="t" x="{x0:.0f}" y="{y_leg}"><tspan class="k">{total}</tspan> contributions in the last year  ·  <tspan class="k">{active}</tspan> active days  ·  peak on <tspan class="k">{melhor}</tspan></text>
  <text class="lbl" x="{x0 + grid_w - 160:.0f}" y="{y_leg}" text-anchor="end">less</text>
  {legend}
  <text class="lbl" x="{x0 + grid_w - 150 + 5 * 22 + 4:.0f}" y="{y_leg}">more</text>
</svg>
'''


if __name__ == "__main__":
    OUT.write_text(build(fetch()), encoding="utf-8")
    print(f"gerado: {OUT}", file=sys.stderr)
