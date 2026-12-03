#!/usr/bin/env python3
"""Builds assets/profile.svg: the whole profile as one animated card,
including a custom contribution calendar fetched from the GitHub GraphQL API.

Usage: GITHUB_TOKEN=... python3 scripts/build_profile.py [login]
Without a token it reuses the last fetched data in assets/contributions.json.
"""
import json
import os
import sys
import urllib.request
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "profile.svg"
CACHE = ROOT / "assets" / "contributions.json"
LOGIN = sys.argv[1] if len(sys.argv) > 1 else "Kamiwaza1"

# ---------------------------------------------------------------- content
NAME = "Zeki Lök"
TITLE = "Software Developer & Machine Learning Student"
SUB = "Fontys University of Applied Sciences, Eindhoven  ·  Data & AI track"
NOW = [
    ("Building", "a reinforcement learning model that detects prompt injections"),
    ("Into", "ML, full-stack development & backend architecture"),
    ("Patterns", "layered · clean · hexagonal · DDD · SOLID"),
    ("Open to", "internships in software engineering & ML"),
]
PROJECTS = [
    ("prompt-injection-rl", "RL agent that flags prompt injections"),
    ("fitness-app", "full-stack fitness tracking app"),
]
STACK = [
    ("LANGUAGES", ["Python", "Java", "C#", "TypeScript", "Dart", "Kotlin"]),
    ("BACKEND", ["Spring Boot", ".NET", "FastAPI", "Django", "Node.js"]),
    ("FRONTEND", ["React", "Next.js", "Flutter", "Tailwind"]),
    ("ML", ["PyTorch", "scikit-learn", "Pandas", "NumPy", "OpenCV"]),
    ("DATA", ["PostgreSQL", "MongoDB", "MySQL", "Redis", "Supabase"]),
    ("DEVOPS", ["Docker", "GitHub Actions", "GitLab CI", "Cloudflare"]),
]
LINKS = ["lokzeki.dev", "linkedin.com/in/lokzeki", "github.com/Kamiwaza1"]
LEVEL_COLORS = ["#ffffff0d", "#4a1016", "#8b0f1c", "#d7263d", "#ff5a5f"]
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
          "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

W = 900


# ---------------------------------------------------------------- data
def fetch_calendar():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        if CACHE.exists():
            return json.loads(CACHE.read_text())
        return {"total": 0, "weeks": []}
    query = """query($login:String!){user(login:$login){contributionsCollection{
      contributionCalendar{totalContributions weeks{contributionDays{
      date contributionCount contributionLevel}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise SystemExit(payload["errors"])
    cal = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    data = {
        "total": cal["totalContributions"],
        "weeks": [[{"date": d["date"], "count": d["contributionCount"],
                    "level": LEVELS.get(d["contributionLevel"], 0)}
                   for d in w["contributionDays"]] for w in cal["weeks"]],
    }
    CACHE.write_text(json.dumps(data, separators=(",", ":")))
    return data


def streaks(weeks):
    days = [d for w in weeks for d in w]
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] else 0
        longest = max(longest, run)
    current = 0
    for i, d in enumerate(reversed(days)):
        if d["count"]:
            current += 1
        elif i == 0:  # today may still be empty
            continue
        else:
            break
    return current, longest


# ---------------------------------------------------------------- helpers
def text_w(s, size):
    """Rough width of sans-serif text."""
    narrow, wide = set("il.,:;|!'I1 ·()"), set("mwMW@#%")
    em = sum(0.3 if c in narrow else 0.85 if c in wide else 0.58 for c in s)
    return em * size


def t(x, y, s, cls, delay=None, extra=""):
    style = f' style="animation-delay:{delay:.2f}s"' if delay is not None else ""
    c = f"{cls} fade" if delay is not None else cls
    return f'<text x="{x}" y="{y}" class="{c}"{style}{extra}>{escape(s)}</text>'


def tile(x, y, w, h, delay):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" '
            f'class="tile fade" style="animation-delay:{delay:.2f}s"/>')


def heading(x, y, s, delay):
    return (f'<g class="fade" style="animation-delay:{delay:.2f}s">'
            f'<rect x="{x}" y="{y - 9}" width="3" height="11" rx="1.5" class="dot"/>'
            f'<text x="{x + 12}" y="{y}" class="h">{escape(s)}</text></g>')



# ---------------------------------------------------------------- illustrations
def spin(cx, cy, dur, rev=False):
    a, b = (360, 0) if rev else (0, 360)
    return (f'<animateTransform attributeName="transform" type="rotate" from="{a} {cx} {cy}" '
            f'to="{b} {cx} {cy}" dur="{dur}" repeatCount="indefinite"/>')


def swing(cx, cy, deg, dur):
    return (f'<animateTransform attributeName="transform" type="rotate" values="{-deg} {cx} {cy};{deg} {cx} {cy};{-deg} {cx} {cy}" '
            f'dur="{dur}" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>')


def turbo(cx, cy):
    """Compressor side of a turbocharger, front view, wheel spinning."""
    blades = "".join(
        f'<path d="M0 -8 Q15 -17 10 -36 L4 -37 Q8 -21 -4 -8 Z" transform="rotate({i * 30} 0 0)" fill="url(#blade)"/>'
        for i in range(12))
    return f"""<g class="fade" style="animation-delay:.35s">
  <circle cx="{cx}" cy="{cy}" r="120" fill="url(#glow)"/>
  <rect x="{cx}" y="{cy - 68}" width="104" height="38" rx="5" fill="url(#housing)" stroke="#ff2e3d55"/>
  <rect x="{cx + 98}" y="{cy - 76}" width="12" height="54" rx="3" fill="url(#metal)"/>
  <circle cx="{cx}" cy="{cy}" r="68" fill="url(#housing)" stroke="#ff2e3d66" stroke-width="1.5"/>
  <path d="M{cx} {cy - 58} A58 58 0 1 1 {cx - 56} {cy + 16}" fill="none" stroke="#ff2e3d33" stroke-width="1.5"/>
  <circle cx="{cx}" cy="{cy}" r="46" fill="none" stroke="url(#metal)" stroke-width="7"/>
  <circle cx="{cx}" cy="{cy}" r="42" fill="#080304"/>
  <g transform="translate({cx} {cy})"><g>{blades}{spin(0, 0, ".45s")}</g>
    <circle r="39" fill="none" stroke="#ff2e3d" stroke-opacity=".35" stroke-width="2" stroke-dasharray="10 30">{spin(0, 0, "1.2s")}</circle>
    <circle r="8.5" fill="url(#metal)"/><circle r="3.5" fill="#3a2a2b"/>
  </g>
  <g fill="#ff2e3d" opacity=".75">
    {"".join(f'<circle cx="{cx + 58 * __import__("math").cos(a)}" cy="{cy + 58 * __import__("math").sin(a)}" r="2.2" fill="url(#metal)"/>' for a in [i * 0.785 + .4 for i in range(8)])}
  </g>
</g>"""


def gauge(cx, cy):
    ticks = "".join(
        f'<line x1="0" y1="-30" x2="0" y2="{-24 if i % 2 else -21}" stroke="{"#ff2e3d" if i > 7 else "#9c8586"}" '
        f'stroke-width="2" transform="rotate({-120 + i * 24})"/>' for i in range(11))
    return f"""<g class="fade" style="animation-delay:.45s"><g transform="translate({cx} {cy})">
  <circle r="38" fill="#0b0506" stroke="url(#metal)" stroke-width="3"/>
  {ticks}
  <path d="M{30 * 0.743:.1f} {-30 * 0.669:.1f} A30 30 0 0 1 {30 * 0.866:.1f} {30 * 0.5:.1f}" fill="none" stroke="#ff2e3d" stroke-width="3"/>
  <g><line x1="0" y1="6" x2="0" y2="-27" stroke="#ff5a5f" stroke-width="2.5" stroke-linecap="round"/>
    <animateTransform attributeName="transform" type="rotate" values="-110;95;70;100;-110" keyTimes="0;.35;.5;.7;1" dur="4s" repeatCount="indefinite"/></g>
  <circle r="4" fill="url(#metal)"/>
  <text y="22" class="lbl mono" text-anchor="middle" style="font-size:8.5px;letter-spacing:1.5px;fill:#ff8077">BOOST</text>
</g></g>"""


def barbell(x, cy):
    plates = [(16, 78, "url(#plate)"), (13, 62, "url(#plate2)"), (10, 46, "#3a1c1f")]
    def side(x0, d):
        out, px = [], x0
        for w, h, fill in plates:
            rx = px if d > 0 else px - w
            out.append(f'<rect x="{rx}" y="{cy - h / 2}" width="{w}" height="{h}" rx="3" fill="{fill}" stroke="#00000066"/>')
            px += d * (w + 2)
        return "".join(out)
    return f"""<g>
  <rect x="{x}" y="{cy - 3}" width="280" height="6" rx="3" fill="url(#metal)"/>
  <rect x="{x + 52}" y="{cy - 6}" width="8" height="12" rx="2" fill="url(#metal)"/>
  <rect x="{x + 220}" y="{cy - 6}" width="8" height="12" rx="2" fill="url(#metal)"/>
  {side(x + 50, -1)}{side(x + 230, 1)}
  <g stroke="#00000055" stroke-width="1">{"".join(f'<line x1="{x + 100 + i * 5}" y1="{cy - 2}" x2="{x + 100 + i * 5}" y2="{cy + 2}"/>' for i in range(17))}</g>
  <animateTransform attributeName="transform" type="translate" values="0 10;0 -16;0 -16;0 10;0 10" keyTimes="0;.35;.55;.85;1" dur="3s" repeatCount="indefinite" calcMode="spline" keySplines=".4 0 .2 1;0 0 1 1;.4 0 .2 1;0 0 1 1"/>
</g>"""


def kettlebell(cx, cy):
    return f"""<g>
  <path d="M{cx - 18} {cy - 14} C{cx - 22} {cy - 48} {cx + 22} {cy - 48} {cx + 18} {cy - 14}" fill="none" stroke="url(#metal)" stroke-width="8" stroke-linecap="round"/>
  <circle cx="{cx}" cy="{cy + 10}" r="30" fill="url(#bell)" stroke="#ff2e3d55"/>
  <rect x="{cx - 21}" y="{cy + 4}" width="42" height="12" rx="3" fill="#d7263d"/>
  <text x="{cx}" y="{cy + 14}" text-anchor="middle" style="font-size:9px;font-weight:800;fill:#fff">24KG</text>
  <ellipse cx="{cx - 11}" cy="{cy - 2}" rx="7" ry="4" fill="#ffffff14" transform="rotate(-30 {cx - 11} {cy - 2})"/>
  {swing(cx, cy - 70, 16, "2.4s")}
</g>"""


def dumbbell(cx, cy):
    def hexa(x):
        import math
        pts = " ".join(f"{x + 22 * math.cos(math.radians(60 * i + 30)):.1f},{cy + 22 * math.sin(math.radians(60 * i + 30)):.1f}" for i in range(6))
        return f'<polygon points="{pts}" fill="url(#bell)" stroke="#ff2e3d88" stroke-width="1.5"/><circle cx="{x}" cy="{cy}" r="6" fill="#d7263d"/>'
    return f"""<g>
  <rect x="{cx - 40}" y="{cy - 5}" width="80" height="10" rx="4" fill="url(#metal)"/>
  {hexa(cx - 44)}{hexa(cx + 44)}
  {swing(cx, cy, 8, "3.2s")}
</g>"""


def plate(cx, cy):
    holes = "".join(f'<circle cx="0" cy="-21" r="4.5" fill="#0b0506" transform="rotate({i * 60})"/>' for i in range(6))
    return f"""<g transform="translate({cx} {cy})"><g>
  <circle r="42" fill="url(#plate)" stroke="#00000088"/>
  <circle r="35" fill="none" stroke="#00000044" stroke-width="2"/>
  {holes}
  <circle r="10" fill="#1a0b0d" stroke="url(#metal)" stroke-width="3"/>
  <text y="-28" text-anchor="middle" style="font-size:8px;font-weight:800;fill:#ffffffcc;letter-spacing:1px" transform="rotate(0)">20 KG</text>
  <text y="34" text-anchor="middle" style="font-size:7px;font-weight:700;fill:#ffffff99;letter-spacing:1px">OLYMPIC</text>
  {spin(0, 0, "9s")}</g></g>"""


# ---------------------------------------------------------------- build
def build():
    cal = fetch_calendar()
    weeks = cal["weeks"][-53:]
    parts = []

    # header
    y = 24
    parts += [
        tile(24, y, 852, 200, 0),
        '<g clip-path="url(#hdr)"><rect class="sweep" x="24" y="24" width="220" height="200" fill="url(#sweep)"/></g>',
        gauge(612, 118),
        turbo(752, 128),
        t(56, 92, NAME, "name", .15),
        t(56, 124, TITLE, "title", .3),
        t(56, 150, SUB, "muted", .4),
        '<g class="fade" style="animation-delay:.5s">'
        '<rect x="56" y="172" width="164" height="30" rx="15" class="pill"/><circle cx="76" cy="187" r="4" class="dot"/>'
        '<circle cx="76" cy="187" r="4" class="ring"/><text x="90" y="192" class="pillt">Open to internships</text></g>',
    ]

    # now + projects
    y = 244
    h = 168
    parts += [tile(24, y, 524, h, .6), heading(48, y + 32, "NOW", .7)]
    for i, (k, v) in enumerate(NOW):
        yy = y + 64 + i * 28
        parts.append(f'<g class="fade" style="animation-delay:{.75 + i * .08:.2f}s">'
                     f'<text x="48" y="{yy}" class="key">{escape(k)}</text>'
                     f'<text x="128" y="{yy}" class="body">{escape(v)}</text></g>')
    px = 568
    parts += [tile(px, y, 308, h, .65), heading(px + 24, y + 32, "PROJECTS", .75)]
    for i, (name, desc) in enumerate(PROJECTS):
        yy = y + 52 + i * 54
        parts.append(f'<g class="fade" style="animation-delay:{.8 + i * .1:.2f}s">'
                     f'<rect x="{px + 20}" y="{yy}" width="268" height="44" rx="10" class="chip"/>'
                     f'<text x="{px + 34}" y="{yy + 19}" class="proj mono">▸ {escape(name)}</text>'
                     f'<text x="{px + 34}" y="{yy + 35}" class="muted" style="font-size:11.5px">{escape(desc)}</text></g>')

    # contributions
    y = 432
    cell, gap = 11, 3
    step = cell + gap
    gx, gy = 48 + 36, y + 72
    h = 72 + 7 * step + 44
    total = cal["total"]
    cur, longest = streaks(weeks)
    parts += [tile(24, y, 852, h, .9), heading(48, y + 32, "CONTRIBUTIONS", 1.0)]
    stats = f"{total:,} in the last year   ·   current streak {cur}d   ·   longest {longest}d"
    parts.append(t(852, y + 32, stats, "muted", 1.05, ' text-anchor="end"'))
    months, last_m = [], None
    for wi, w in enumerate(weeks):
        if not w:
            continue
        m = date.fromisoformat(w[0]["date"]).month
        if m != last_m:
            if wi < len(weeks) - 2 and (not months or wi - months[-1][0] >= 3):
                months.append((wi, date.fromisoformat(w[0]["date"]).strftime("%b")))
            last_m = m
    for wi, label in months:
        parts.append(t(gx + wi * step, gy - 10, label, "lbl"))
    for di, label in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        parts.append(t(48, gy + di * step + 9, label, "lbl"))
    cells = []
    for wi, w in enumerate(weeks):
        for d in w:
            di = date.fromisoformat(d["date"]).isoweekday() % 7  # Sunday = 0
            delay = 1.1 + wi * 0.018 + di * 0.01
            cells.append(f'<rect x="{gx + wi * step}" y="{gy + di * step}" width="{cell}" height="{cell}" '
                         f'rx="2.5" fill="{LEVEL_COLORS[d["level"]]}" class="pop" style="animation-delay:{delay:.2f}s">'
                         f'<title>{d["count"]} on {d["date"]}</title></rect>')
    parts.append("<g>" + "".join(cells) + "</g>")
    ly = gy + 7 * step + 18
    lx = 852 - 5 * step - 34
    parts.append(t(lx - 8, ly + 10, "Less", "lbl", None, ' text-anchor="end"'))
    for i, c in enumerate(LEVEL_COLORS):
        parts.append(f'<rect x="{lx + i * step}" y="{ly}" width="{cell}" height="{cell}" rx="2.5" fill="{c}"/>')
    parts.append(t(lx + 5 * step + 4, ly + 10, "More", "lbl"))
    parts.append(t(48, ly + 10, f"@{LOGIN}", "lbl mono"))
    y += h

    # off the keyboard
    y += 20
    h = 190
    parts += [tile(24, y, 852, h, 1.3), heading(48, y + 32, "OFF THE KEYBOARD", 1.35),
              t(852, y + 32, "gym  ·  cars  ·  turbos", "muted", 1.4, ' text-anchor="end"')]
    gy0 = y + 112
    art = [barbell(60, gy0), kettlebell(420, gy0 - 4), dumbbell(560, gy0), plate(720, gy0)]
    labels = [(200, "deadlift"), (420, "swing"), (560, "curl"), (720, "load")]
    for i, a in enumerate(art):
        parts.append(f'<g class="fade" style="animation-delay:{1.45 + i * .1:.2f}s">{a}</g>')
    for x, lab in labels:
        parts.append(t(x, y + h - 14, lab, "lbl mono", None, ' text-anchor="middle"'))
    y += h

    # stack
    y += 20
    row_h = 32
    h = 56 + len(STACK) * row_h + 8
    parts += [tile(24, y, 852, h, 1.4), heading(48, y + 32, "STACK", 1.5)]
    for ri, (cat, items) in enumerate(STACK):
        yy = y + 52 + ri * row_h
        d = 1.55 + ri * 0.07
        row = [f'<g class="fade" style="animation-delay:{d:.2f}s">',
               f'<text x="48" y="{yy + 17}" class="h" style="fill:#9c8586;letter-spacing:1.6px">{cat}</text>']
        x = 160
        for it in items:
            w = text_w(it, 12) + 24
            row.append(f'<rect x="{x}" y="{yy}" width="{w:.0f}" height="24" rx="12" class="chip"/>'
                       f'<text x="{x + w / 2:.0f}" y="{yy + 16}" class="chipt">{escape(it)}</text>')
            x += w + 8
        row.append("</g>")
        parts.append("".join(row))
    y += h

    # footer
    y += 30
    sep = "   ·   "
    parts.append(t(W / 2, y, sep.join(LINKS), "link", 2.0, ' text-anchor="middle"'))
    H = y + 26

    perim = 2 * (899 + H - 1)
    return HEAD.format(W=W, H=H, H1=H - 1, perim=perim, dash=perim - 300, defs=DEFS.format(W=W, H=H)) + "\n".join(parts) + "\n</svg>\n"


DEFS = """<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#140809"/><stop offset=".6" stop-color="#0d0607"/><stop offset="1" stop-color="#1a0a0c"/></linearGradient>
  <linearGradient id="name" x1="0" x2="1">
    <stop offset="0" stop-color="#ffe3e0"/><stop offset=".45" stop-color="#ff5a5f"/><stop offset="1" stop-color="#b3122a"/>
    <animate attributeName="x1" values="0;-.6;0" dur="8s" repeatCount="indefinite"/><animate attributeName="x2" values="1;.4;1" dur="8s" repeatCount="indefinite"/>
  </linearGradient>
  <radialGradient id="glow"><stop offset="0" stop-color="#ff2e3d" stop-opacity=".22"/><stop offset="1" stop-color="#ff2e3d" stop-opacity="0"/></radialGradient>
  <linearGradient id="sweep" x1="0" x2="1"><stop offset="0" stop-color="#ff2e3d" stop-opacity="0"/><stop offset=".5" stop-color="#ff2e3d" stop-opacity=".10"/><stop offset="1" stop-color="#ff2e3d" stop-opacity="0"/></linearGradient>
  <linearGradient id="border" x1="0" x2="1"><stop offset="0" stop-color="#ff2e3d" stop-opacity="0"/><stop offset=".5" stop-color="#ff2e3d" stop-opacity=".9"/><stop offset="1" stop-color="#ff2e3d" stop-opacity="0"/></linearGradient>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <clipPath id="hdr"><rect x="24" y="24" width="852" height="200" rx="14"/></clipPath>
  <linearGradient id="metal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4eeee"/><stop offset=".5" stop-color="#a39798"/><stop offset="1" stop-color="#4e4344"/></linearGradient>
  <linearGradient id="blade" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff3f2"/><stop offset="1" stop-color="#8a7a7b"/></linearGradient>
  <radialGradient id="housing" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#4a2327"/><stop offset=".6" stop-color="#22100f"/><stop offset="1" stop-color="#110707"/></radialGradient>
  <radialGradient id="bell" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#4b3d3e"/><stop offset=".7" stop-color="#1b1213"/><stop offset="1" stop-color="#0c0707"/></radialGradient>
  <linearGradient id="plate" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff4d5a"/><stop offset="1" stop-color="#8b0f1c"/></linearGradient>
  <linearGradient id="plate2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#c61f33"/><stop offset="1" stop-color="#5c0b14"/></linearGradient>
</defs>"""

HEAD = """<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Zeki Lök — Software Developer &amp; Machine Learning Student">
<title>Zeki Lök — Software Developer &amp; Machine Learning Student</title>
{defs}
<style>
  text{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;fill:#eadfe0}}
  .mono{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace}}
  .name{{font-size:48px;font-weight:800;letter-spacing:-1.2px;fill:url(#name)}}
  .title{{font-size:18px;font-weight:600;fill:#ffb3ad}}
  .muted{{font-size:13px;fill:#9c8586}}
  .body{{font-size:14.5px;fill:#eadfe0}}
  .h{{font-size:11.5px;font-weight:700;letter-spacing:2.4px;fill:#ff4d5a}}
  .proj{{font-size:13.5px;fill:#ffc9c4}}
  .key{{font-size:13px;font-weight:600;fill:#ff8077}}
  .lbl{{font-size:10.5px;fill:#8a7374}}
  .tile{{fill:#ffffff06;stroke:#ff2e3d26}}
  .chip{{fill:#ff2e3d12;stroke:#ff2e3d40}}
  .chipt{{font-size:12px;fill:#ffd6d2;text-anchor:middle}}
  .pill{{fill:#ff2e3d1a;stroke:#ff2e3d66}}
  .pillt{{font-size:12.5px;font-weight:600;fill:#ff8a8a}}
  .link{{font-size:13.5px;font-weight:600;fill:#ff6b6b}}
  .dot{{fill:#ff2e3d}}
  .ring{{fill:none;stroke:#ff2e3d;stroke-width:2;transform-box:fill-box;transform-origin:center;animation:ring 2s ease-out infinite}}
  .fade{{animation:fade .7s cubic-bezier(.2,.8,.2,1) backwards}}
  .pop{{transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.2,.8,.2,1) backwards}}
  .sweep{{animation:sweep 6s ease-in-out 1s infinite;transform:translateX(-260px)}}
  .orb{{transform-box:fill-box;transform-origin:center;animation:float 12s ease-in-out infinite}}
  .trace{{stroke-dasharray:300 {dash};animation:trace 12s linear infinite}}
  @keyframes fade{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
  @keyframes pop{{from{{opacity:0;transform:scale(.3)}}to{{opacity:1;transform:none}}}}
  @keyframes ring{{from{{opacity:.9;transform:scale(1)}}to{{opacity:0;transform:scale(3)}}}}
  @keyframes sweep{{0%{{transform:translateX(-260px)}}60%,100%{{transform:translateX(900px)}}}}
  @keyframes float{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(-50px,40px)}}}}
  @keyframes trace{{to{{stroke-dashoffset:-{perim}}}}}
  @media (prefers-reduced-motion:reduce){{.fade,.pop,.orb,.ring{{animation:none!important;opacity:1!important;transform:none!important}}.sweep,.trace{{display:none}}}}
</style>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <circle class="orb" cx="800" cy="60" r="260" fill="url(#glow)"/>
  <circle class="orb" cx="80" cy="{H}" r="240" fill="url(#glow)" style="animation-delay:-6s"/>
</g>
<rect x=".5" y=".5" width="899" height="{H1}" rx="18" fill="none" stroke="#ff2e3d2e"/>
<rect x=".5" y=".5" width="899" height="{H1}" rx="18" fill="none" stroke="url(#border)" stroke-width="1.5" class="trace"/>
"""


if __name__ == "__main__":
    svg = build()
    OUT.write_text(svg)
    print(f"wrote {OUT} ({len(svg):,} bytes)")
