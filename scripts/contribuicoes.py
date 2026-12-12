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
    "NONE": "#17141a",
    "FIRST_QUARTILE": "#3d161c",
    "SECOND_QUARTILE": "#6e1a24",
    "THIRD_QUARTILE": "#a3192b",
    "FOURTH_QUARTILE": "#e0384f",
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
    x0, y0 = 1200 / 2 - len(weeks) * step / 2 + gap / 2 + 18, 110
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
                f'<rect{hot} x="{x:.0f}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{color}" '
                f'style="animation-delay:{delay:.2f}s"><title>{d["date"]}: {d["contributionCount"]}</title></rect>'
            )

    dias = ["", "Mon", "", "Wed", "", "Fri", ""]
    for i, nome in enumerate(dias):
        if nome:
            parts.append(f'<text class="lbl" x="{x0 - 10:.0f}" y="{y0 + i * step + 12}" text-anchor="end">{nome}</text>')

    y_leg = y0 + 7 * step + 34
    legend = "".join(
        f'<rect x="{x0 + grid_w - 150 + i * 22:.0f}" y="{y_leg - 13}" width="15" height="15" rx="2" fill="{c}"/>'
        for i, c in enumerate(LEVEL.values())
    )
    h = y_leg + 30
    total = cal["totalContributions"]
    melhor = MESES[int(best["date"][5:7]) - 1] + " " + str(int(best["date"][8:10]))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{h}" viewBox="0 0 1200 {h}">
  <defs>
    <linearGradient id="sweepg" x1="0" x2="1">
      <stop offset="0" stop-color="#efe6d6" stop-opacity="0"/>
      <stop offset=".85" stop-color="#e0384f" stop-opacity=".12"/>
      <stop offset="1" stop-color="#efe6d6" stop-opacity=".55"/>
    </linearGradient>
    <radialGradient id="vig" cx=".5" cy=".5" r=".75">
      <stop offset=".55" stop-color="#000" stop-opacity="0"/>
      <stop offset="1" stop-color="#000" stop-opacity=".5"/>
    </radialGradient>
    <pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#efe6d6" opacity=".03"/>
    </pattern>
    <clipPath id="win"><rect x="1" y="1" width="1198" height="{h - 2}" rx="6"/></clipPath>
  </defs>
  <style>
    text {{ font-family: 'JetBrains Mono','Fira Code',Consolas,'DejaVu Sans Mono',monospace; }}
    .jp {{ font-family: 'Noto Sans CJK JP','Noto Sans JP','Hiragino Sans','Yu Gothic','Meiryo',sans-serif; }}
    .lbl {{ fill: #6e6660; font-size: 12px; }}
    .title {{ fill: #8f86a6; font-size: 13px; letter-spacing: 2px; }}
    .t {{ fill: #e6dccb; font-size: 15px; }}
    .k {{ fill: #e0384f; font-weight: 700; }}
    rect[rx="2"] {{ animation: in .5s ease-out backwards; }}
    .hot {{ animation: in .5s ease-out backwards, hot 2.8s 1.6s infinite ease-in-out; }}
    .sweep {{ opacity: 0; animation: sweep 6s 1.4s infinite linear backwards; }}
    @keyframes in {{ from {{ opacity: 0; }} }}
    @keyframes hot {{ 50% {{ fill: #ff9aa8; }} }}
    @keyframes sweep {{ 0% {{ transform: translateX(0); opacity: 0; }} 8% {{ opacity: 1; }} 92% {{ opacity: 1; }} 100% {{ transform: translateX({grid_w + 60:.0f}px); opacity: 0; }} }}
  </style>
  <g clip-path="url(#win)">
  <rect width="1200" height="{h}" fill="#0b0a0d"/>
  <rect width="1200" height="44" fill="#121014"/>
  <rect y="44" width="1200" height="1" fill="#2a2228"/>
  <rect x="24" y="17" width="10" height="10" fill="#e0384f"/>
  <text class="title" x="44" y="27">NAVI</text>
  <text class="title" x="600" y="27" text-anchor="middle">wired :: activity log</text>
  <text class="title jp" x="1176" y="27" text-anchor="end">記録</text>
  {"".join(parts)}
  <rect class="sweep" x="{x0 - 60:.0f}" y="{y0 - 6}" width="60" height="{7 * step + 8}" fill="url(#sweepg)"/>
  <text class="t" x="{x0:.0f}" y="{y_leg}"><tspan class="k">{total}</tspan> contributions in the last year  ·  <tspan class="k">{active}</tspan> active days  ·  peak on <tspan class="k">{melhor}</tspan></text>
  <text class="lbl" x="{x0 + grid_w - 160:.0f}" y="{y_leg}" text-anchor="end">less</text>
  {legend}
  <text class="lbl" x="{x0 + grid_w - 150 + 5 * 22 + 4:.0f}" y="{y_leg}">more</text>
  <rect width="1200" height="{h}" fill="url(#scan)"/>
  <rect width="1200" height="{h}" fill="url(#vig)"/>
  </g>
  <rect x="1" y="1" width="1198" height="{h - 2}" rx="6" fill="none" stroke="#2a2228" stroke-width="2"/>
</svg>
'''


if __name__ == "__main__":
    OUT.write_text(build(fetch()), encoding="utf-8")
    print(f"gerado: {OUT}", file=sys.stderr)
