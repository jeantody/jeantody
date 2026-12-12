#!/usr/bin/env python3
"""Generate assets/neofetch.svg: Lain-style terminal card with a pure-ASCII eye."""
import math, sys
from html import escape

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/neofetch.svg"

# ---------- ASCII eye ----------
COLS, ROWS = 49, 13
CX, CY = COLS // 2, ROWS // 2          # centre cell
HW = 23.5
HR = 4.7                                # half opening (rows)
RI, RP = 9.4, 3.6


def lid(x):
    """half opening in rows at column offset x"""
    t = max(0.0, 1 - (x / HW) ** 2)
    return HR * t


def outline_rows():
    up, lo = {}, {}
    for c in range(COLS):
        x = c - CX
        if abs(x) > HW:
            continue
        L = lid(x)
        up[c] = int(round(CY - L))
        lo[c] = int(round(CY + L))
    return up, lo


def frame(dx):
    rows = [[(" ", "o") for _ in range(COLS)] for _ in range(ROWS)]
    up, lo = outline_rows()
    cs = sorted(up)
    for c in cs:
        x = c - CX
        u, l = up[c], lo[c]
        # inside
        for r in range(u + 1, l):
            ix, iy = x - dx, (r - CY) * 2.0
            d = math.hypot(ix, iy)
            if d < RP:
                ch, cls = " ", "o"
                if -2.5 <= ix <= -1.5 and -2.5 <= iy <= -1:
                    ch, cls = "@", "hi"
            elif d < RI:
                ang = math.atan2(iy, ix)
                k = (d - RP) / (RI - RP)
                streak = int((ang + math.pi) / (2 * math.pi) * 20) % 3
                ch = "#" if k > 0.8 else ("%@&"[streak] if k < 0.45 else "$%#"[streak])
                cls = "iris"
            else:
                s = abs(x) / HW
                ch, cls = (":" if s < 0.5 else "." if s < 0.85 else " "), "sc"
            rows[r][c] = (ch, cls)
        # lids
        pu, nu = up.get(c - 1, u), up.get(c + 1, u)
        pl, nl = lo.get(c - 1, l), lo.get(c + 1, l)
        if u == l:
            rows[u][c] = ("<" if x < 0 else ">", "lid")
            continue
        if x < 0:
            top = "/" if nu < u else "-"
            bot = "\\" if nl > l else "-"
        else:
            top = "\\" if pu < u else "-"
            bot = "/" if pl > l else "-"
        rows[u][c] = (top, "lid")
        rows[l][c] = (bot, "lid")
        # lashes
        if 4 <= abs(x) <= HW - 6 and x % 3 == 0 and u - 1 >= 0:
            rows[u - 1][c] = ("/" if x < -3 else "\\" if x > 3 else "|", "lash")
    return rows


def closed():
    rows = [[(" ", "o") for _ in range(COLS)] for _ in range(ROWS)]
    rr = {c: int(round(CY + 0.5 * lid(c - CX))) for c in range(COLS) if abs(c - CX) <= HW}
    for c, r in rr.items():
        x = c - CX
        if x < 0:
            ch = "\\" if rr.get(c + 1, r) > r else "-"
        else:
            ch = "/" if rr.get(c - 1, r) > r else "-"
        if abs(x) >= HW - 0.5:
            ch = "<" if x < 0 else ">"
        rows[r][c] = (ch, "lid")
        if 4 <= abs(x) <= HW - 6 and x % 3 == 0:
            rows[r + 1][c] = ("\\" if x < -3 else "/" if x > 3 else "|", "lash")
    return rows


def render(rows, x0, y0, lh):
    out = []
    for i, row in enumerate(rows):
        spans, cur, buf = [], None, ""
        for ch, cls in row + [("", None)]:
            if cls != cur and buf:
                spans.append(f'<tspan class="{cur}">{escape(buf)}</tspan>')
                buf = ""
            cur = cls
            buf += ch
        line = "".join(spans)
        out.append(f'<text class="a" xml:space="preserve" x="{x0}" y="{y0 + i * lh}">{line}</text>')
    return "\n      ".join(out)


X0, Y0, LH = 22, 212, 22
frames = {
    "f-c": frame(0),
    "f-l": frame(-5.5),
    "f-r": frame(5.5),
    "f-x": closed(),
}
eye = "\n    ".join(
    f'<g class="fr {k}">\n      {render(v, X0, Y0, LH)}\n    </g>' for k, v in frames.items()
)

# ---------- info rows ----------
rows = [
    ("Role", "Infra · Observability · AI Engineering"),
    ("Location", "Brazil"),
    ("Uptime", "online since 2020"),
    ("Observability", "Zabbix · Grafana · Prometheus · Loki · Alloy"),
    ("ITSM", "GLPI · Chatwoot · NovoSGA"),
    ("VoIP", "Asterisk · FreePBX · Issabel"),
    ("AI", "Self-hosted LLMs · RAG · Ollama"),
    ("Agents", "Claude Code · Jev · Codex · Hermes"),
    ("Hypervisor", "Proxmox VE · VirtualBox"),
    ("Storage", "TrueNAS"),
    ("Network", "MikroTik · Ubiquiti UniFi OS"),
    ("Platform", "Debian · Docker · Nginx Proxy Manager"),
    ("Automation", "bash · PowerShell · Go CLIs"),
    ("Languages", "Python · Go · TypeScript · PHP · Ruby"),
    ("Homelab", "Sunshine + Moonlight · ~12 ms"),
    ("Off-duty", "anime · music · OSINT"),
]
IX, VX, IY, STEP = 545, 715, 172, 28
info = []
for i, (k, v) in enumerate(rows):
    d = 0.45 + i * 0.08
    info.append(
        f'<text class="l" x="{IX}" y="{IY + i * STEP}" style="animation-delay:{d:.2f}s">'
        f'<tspan class="k">{escape(k)}</tspan><tspan class="v" x="{VX}">{escape(v)}</tspan></text>'
    )
info = "\n    ".join(info)
last_y = IY + (len(rows) - 1) * STEP
PAL_Y = last_y + 26
pal = ["#0b0a0d", "#3a1418", "#a3192b", "#e0384f", "#d99aa6", "#8f86a6", "#bdb3a2", "#efe6d6"]
palette = "\n      ".join(
    f'<rect x="{IX + i * 44}" y="{PAL_Y}" width="44" height="20" fill="{c}"/>' for i, c in enumerate(pal)
)
H = PAL_Y + 100
PROMPT_Y = H - 34

# ---------- power lines (catenaries from a pole on the right) ----------
def catenary(x1, y1, x2, y2, sag):
    mx, my = (x1 + x2) / 2, max(y1, y2) + sag
    return f"M{x1} {y1} Q{mx} {my} {x2} {y2}"

POLE_X = 1150
wires = "\n    ".join(
    f'<path d="{catenary(POLE_X - 34 + (i % 2) * 68, 96 + i * 7, -10, 70 + i * 16, 70 + i * 10)}"/>'
    for i in range(4)
)

# red "shadow" dots (static, like light leaking through)
import random
random.seed(7)
dots = "\n    ".join(
    f'<circle cx="{random.randint(40, 470)}" cy="{random.randint(PAL_Y - 90, PAL_Y + 30)}" '
    f'r="{random.choice([2.5, 3.5, 4.5, 6])}"/>'
    for _ in range(22)
)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{H}" viewBox="0 0 1200 {H}">
  <defs>
    <radialGradient id="vig" cx=".5" cy=".5" r=".75">
      <stop offset=".55" stop-color="#000" stop-opacity="0"/>
      <stop offset="1" stop-color="#000" stop-opacity=".55"/>
    </radialGradient>
    <radialGradient id="glow" cx=".5" cy=".5" r=".5">
      <stop offset="0" stop-color="#a3192b" stop-opacity=".16"/>
      <stop offset="1" stop-color="#a3192b" stop-opacity="0"/>
    </radialGradient>
    <pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#efe6d6" opacity=".03"/>
    </pattern>
    <filter id="soft"><feGaussianBlur stdDeviation="1.1"/></filter>
    <clipPath id="win"><rect x="1" y="1" width="1198" height="{H - 2}" rx="6"/></clipPath>
  </defs>
  <style>
    text {{ font-family: 'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'DejaVu Sans Mono','Liberation Mono',monospace; font-size: 17px; }}
    .a {{ font-size: 17px; font-weight: 700; white-space: pre; }}
    .lid {{ fill: #efe6d6; }}
    .lash {{ fill: #8f86a6; }}
    .sc {{ fill: #5a5350; }}
    .iris {{ fill: #e0384f; }}
    .hi {{ fill: #fff7ea; }}
    .o {{ fill: transparent; }}
    .cap {{ fill: #8f86a6; font-size: 13px; letter-spacing: 3px; }}
    .jp {{ font-family: 'Noto Sans CJK JP','Noto Sans JP','Hiragino Sans','Yu Gothic','Meiryo',sans-serif; }}
    .k {{ fill: #e0384f; font-weight: 700; }}
    .v {{ fill: #e6dccb; }}
    .dim {{ fill: #6e6660; }}
    .host {{ fill: #d99aa6; font-weight: 700; }}
    .user {{ fill: #efe6d6; font-weight: 700; }}
    .at {{ fill: #e0384f; font-weight: 700; }}
    .title {{ fill: #8f86a6; font-size: 13px; letter-spacing: 2px; }}
    .l {{ animation: in .35s ease-out backwards; }}
    .cur {{ fill: #e0384f; animation: blink 1s infinite step-end; }}
    .fr {{ opacity: 0; animation: 12s infinite step-end; }}
    .f-c {{ animation-name: fc; }} .f-l {{ animation-name: fl; }}
    .f-r {{ animation-name: frr; }} .f-x {{ animation-name: fx; }}
    @keyframes fc  {{ 0% {{opacity:1}} 28% {{opacity:0}} 31% {{opacity:1}} 52% {{opacity:0}} 66% {{opacity:1}} 84% {{opacity:0}} 86% {{opacity:1}} }}
    @keyframes fx  {{ 0% {{opacity:0}} 28% {{opacity:1}} 31% {{opacity:0}} 84% {{opacity:1}} 86% {{opacity:0}} }}
    @keyframes fl  {{ 0% {{opacity:0}} 52% {{opacity:1}} 59% {{opacity:0}} }}
    @keyframes frr {{ 0% {{opacity:0}} 59% {{opacity:1}} 66% {{opacity:0}} }}
    .glitch {{ animation: gl 7s infinite steps(1); }}
    @keyframes gl {{ 0%,93%,100% {{ transform: translate(0,0); opacity:0; }} 94% {{ transform: translate(3px,0); opacity:.8; }} 96% {{ transform: translate(-2px,1px); opacity:.6; }} 98% {{ opacity:0; }} }}
    .hum {{ animation: hum 3.2s infinite ease-in-out; }}
    @keyframes hum {{ 50% {{ opacity: .55; }} }}
    @keyframes in {{ from {{ opacity: 0; transform: translateX(-8px); }} }}
    .flick {{ animation: fk 9s infinite steps(1); }}
    @keyframes fk {{ 0%,46%,49%,100% {{ opacity: 0; }} 47% {{ opacity: .06; }} 48% {{ opacity: .02; }} }}
  </style>

  <g clip-path="url(#win)">
  <rect width="1200" height="{H}" fill="#0b0a0d"/>
  <ellipse cx="245" cy="{Y0 + 8 * LH}" rx="300" ry="210" fill="url(#glow)"/>

  <!-- the wires hum -->
  <g class="hum" fill="none" stroke="#3b3540" stroke-width="1.4">
    {wires}
  </g>
  <g fill="#1c191f">
    <rect x="{POLE_X - 5}" y="48" width="10" height="{H}"/>
    <rect x="{POLE_X - 44}" y="88" width="88" height="7"/>
    <rect x="{POLE_X - 32}" y="104" width="64" height="5"/>
  </g>

  <!-- red shadows -->
  <g fill="#a3192b" opacity=".22" filter="url(#soft)">
    {dots}
  </g>

  <!-- title bar -->
  <rect width="1200" height="44" fill="#121014"/>
  <rect y="44" width="1200" height="1" fill="#2a2228"/>
  <rect x="24" y="17" width="10" height="10" fill="#e0384f"/>
  <text class="title" x="44" y="27">NAVI</text>
  <text class="title" x="600" y="27" text-anchor="middle">jean@navi :: copland os enterprise</text>
  <text class="title jp" x="1176" y="27" text-anchor="end">接続中</text>

  <text x="30" y="88"><tspan class="user">jean</tspan><tspan class="at">@</tspan><tspan class="host">navi</tspan><tspan class="dim">:~$ </tspan><tspan class="v">neofetch</tspan></text>

  <!-- the eye: four ASCII frames (open, left, right, closed) -->
  <g class="l" style="animation-delay:.2s">
    {eye}
  </g>
  <text class="cap" x="{X0 + COLS * 10.2 / 2:.0f}" y="{Y0 + ROWS * LH + 22}" text-anchor="middle">PRESENT DAY · PRESENT TIME</text>

  <!-- infos -->
  <text class="l" x="{IX}" y="118" style="animation-delay:.3s"><tspan class="user">jean</tspan><tspan class="at">@</tspan><tspan class="host">navi</tspan><tspan class="dim jp">  ― ワイヤードに接続</tspan></text>
  <g class="glitch" aria-hidden="true"><text x="{IX}" y="118" fill="#e0384f" opacity=".7"><tspan>jean@navi</tspan></text></g>
  <text class="l dim" x="{IX}" y="142" style="animation-delay:.35s">──────────────────────────────────</text>
    {info}
    <g class="l" style="animation-delay:{0.45 + len(rows) * 0.08 + 0.1:.2f}s">
      {palette}
    </g>

  <text x="30" y="{PROMPT_Y}"><tspan class="user">jean</tspan><tspan class="at">@</tspan><tspan class="host">navi</tspan><tspan class="dim">:~$ </tspan><tspan class="cur">█</tspan></text>
  <text class="dim" x="1170" y="{PROMPT_Y}" text-anchor="end" font-size="13">layer:07 · signal held 24/7</text>

  <rect width="1200" height="{H}" fill="url(#scan)"/>
  <rect width="1200" height="{H}" fill="url(#vig)"/>
  <rect class="flick" width="1200" height="{H}" fill="#efe6d6" opacity="0"/>
  </g>
  <rect x="1" y="1" width="1198" height="{H - 2}" rx="6" fill="none" stroke="#2a2228" stroke-width="2"/>
</svg>
'''
open(OUT, "w").write(svg)
print("ok", H)
