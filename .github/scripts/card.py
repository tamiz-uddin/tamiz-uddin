"""Draw one animated GitHub activity card: streak stats, a 31-day chart and the snake.

Usage: GITHUB_TOKEN=... python card.py <github-user> <snake.svg> <output.svg>
Standard library only. The token only needs to read public data.
"""
import datetime as dt
import json
import math
import os
import re
import sys
import urllib.request

user, snake_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
FONT = "Inter, Segoe UI, Helvetica, Arial, sans-serif"
MONO = "JetBrains Mono, Consolas, monospace"


def gql(query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    body = json.load(urllib.request.urlopen(req, timeout=30))
    if body.get("errors"):
        raise SystemExit(f"GraphQL error: {body['errors']}")
    return body["data"]


# ---------- data ----------
now = dt.datetime.now(dt.timezone.utc)
today = now.date()
created = dt.datetime.fromisoformat(
    gql("query($l:String!){user(login:$l){createdAt}}", l=user)["user"]["createdAt"].replace("Z", "+00:00"))
days = {}
start = created
while start < now:  # contributionsCollection spans at most one year
    end = min(start + dt.timedelta(days=365), now)
    data = gql("""query($l:String!,$f:DateTime!,$t:DateTime!){user(login:$l){contributionsCollection(from:$f,to:$t){
      contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}""",
               l=user, f=start.isoformat(), t=end.isoformat())
    for w in data["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]:
        for d in w["contributionDays"]:
            days[d["date"]] = d["contributionCount"]
    start = end

dates = sorted(d for d in days if d <= today.isoformat())
total = sum(days[d] for d in dates)
first = next((d for d in dates if days[d]), dates[0])

cur_len, cur_start = 0, None
day = today if days.get(today.isoformat()) else today - dt.timedelta(days=1)
cur_end = day
while days.get(day.isoformat(), 0) > 0:
    cur_len, cur_start = cur_len + 1, day
    day -= dt.timedelta(days=1)

best_len = run = 0
best_start = best_end = run_start = None
for ds in dates:
    if days[ds] > 0:
        run_start = ds if run == 0 else run_start
        run += 1
        if run > best_len:
            best_len, best_start, best_end = run, run_start, ds
    else:
        run = 0

last31 = dates[-31:]
counts = [days[d] for d in last31]


def as_date(d):
    return dt.date.fromisoformat(d) if isinstance(d, str) else d


def fmt(d):
    d = as_date(d)
    return f"{d.day} {d:%b %Y}"


def span(a, b):
    a, b = as_date(a), as_date(b)
    return f"{a.day} {a:%b} – {b.day} {b:%b %Y}" if a.year == b.year else f"{fmt(a)} – {fmt(b)}"


def counter(x, y, value, size, begin, frames=12, dur=1.2):
    frames = max(1, min(frames, value or 1))
    step, parts = dur / frames, []
    for i in range(frames + 1):
        v = round(value * (1 - (1 - i / frames) ** 3))
        t0 = begin + i * step
        anim = f'<set attributeName="opacity" to="1" begin="{t0:.2f}s"/>'
        if i < frames:
            anim += f'<set attributeName="opacity" to="0" begin="{t0 + step:.2f}s"/>'
        parts.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="800" '
                     f'fill="#F3F4F6" opacity="0">{v:,}{anim}</text>')
    return "".join(parts)


def fade(begin, inner, dy=8):
    return (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{begin}s" dur="0.5s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 {dy}" to="0 0" begin="{begin}s" dur="0.5s" fill="freeze"/>'
            f'{inner}</g>')


# ---------- layout ----------
W, PAD = 900, 20
svg = []
STATS_Y, STATS_H = 64, 190
CHART_Y, CHART_H = STATS_Y + STATS_H + 16, 250
SNAKE_Y, SNAKE_H = CHART_Y + CHART_H + 16, 206
H = SNAKE_Y + SNAKE_H + PAD

svg.append(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img"
  aria-label="GitHub activity for {user}: {total:,} contributions since {fmt(first)}, current streak {cur_len} days, longest streak {best_len} days, {sum(counts)} contributions in the last 31 days">
  <defs>
    <linearGradient id="k-edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#C5A059"/><stop offset=".5" stop-color="#7928CA"/><stop offset="1" stop-color="#38BDF8"/></linearGradient>
    <linearGradient id="k-ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#38BDF8"/><stop offset=".5" stop-color="#7928CA"/><stop offset="1" stop-color="#C5A059"/></linearGradient>
    <linearGradient id="k-flame" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#C5A059"/><stop offset="1" stop-color="#FDE68A"/></linearGradient>
    <linearGradient id="k-fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7928CA" stop-opacity=".55"/><stop offset="1" stop-color="#7928CA" stop-opacity="0"/></linearGradient>
    <radialGradient id="k-glow" cx=".5" cy="0" r=".7"><stop offset="0" stop-color="#7928CA" stop-opacity=".16"/><stop offset="1" stop-color="#7928CA" stop-opacity="0"/></radialGradient>
  </defs>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="#0A0D14" stroke="url(#k-edge)" stroke-opacity=".55"/>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#k-glow)"/>
  <g font-family="{FONT}">
    <text x="{PAD + 4}" y="40" font-size="18" font-weight="700" fill="#F3F4F6">GitHub activity</text>
    <text x="{PAD + 152}" y="40" font-size="13" fill="#6B7280" font-family="{MONO}">@{user}</text>
    <text x="{W - PAD - 4}" y="40" text-anchor="end" font-size="11" fill="#6B7280">updated {fmt(today)} · UTC</text>''')

# ---------- stats row ----------
tw = (W - 2 * PAD - 2 * 16) / 3
tiles = [PAD + i * (tw + 16) for i in range(3)]
for i, x in enumerate(tiles):
    svg.append(fade(0.15 + i * 0.12, f'<rect x="{x:.0f}" y="{STATS_Y}" width="{tw:.0f}" height="{STATS_H}" rx="14" fill="#10141E" stroke="#1F2430"/>'))
cx = [x + tw / 2 for x in tiles]

svg.append(counter(f"{cx[0]:.0f}", STATS_Y + 92, total, 40, 0.5))
svg.append(fade(0.6, f'<text x="{cx[0]:.0f}" y="{STATS_Y + 128}" text-anchor="middle" font-size="14" fill="#9CA3AF">Total contributions</text>'
                     f'<text x="{cx[0]:.0f}" y="{STATS_Y + 152}" text-anchor="middle" font-size="12" fill="#6B7280">{fmt(first)} – present</text>', 0))

ry, r = STATS_Y + 82, 44
C = 2 * math.pi * r
svg.append(f'''<circle cx="{cx[1]:.0f}" cy="{ry}" r="{r}" fill="none" stroke="#1F2430" stroke-width="6"/>
    <circle cx="{cx[1]:.0f}" cy="{ry}" r="{r}" fill="none" stroke="url(#k-ring)" stroke-width="6" stroke-linecap="round"
      stroke-dasharray="{C:.1f}" stroke-dashoffset="{C:.1f}" transform="rotate(-90 {cx[1]:.0f} {ry})">
      <animate attributeName="stroke-dashoffset" from="{C:.1f}" to="0" begin="0.4s" dur="1.4s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.3 0 0.2 1"/>
    </circle>
    <g transform="translate({cx[1]:.0f},{ry - r})">
      <circle r="13" fill="#10141E"/>
      <g>
        <path d="M0,-12 C5,-6 9,-2 9,3 A9,9 0 0 1 -9,3 C-9,-1 -5,-3 -3,-7 C-2,-3 0,-2 1,-2 C1,-6 0,-9 0,-12 Z" fill="url(#k-flame)"/>
        <path d="M0,0 C2,2 4,3 4,5 A4,4 0 0 1 -4,5 C-4,3 -2,2 0,0 Z" fill="#FFF7D6" opacity=".9"/>
        <animateTransform attributeName="transform" type="scale" values="1;1.08;0.95;1.04;1" dur="1.6s" repeatCount="indefinite"/>
      </g>
    </g>''')
svg.append(counter(f"{cx[1]:.0f}", ry + 12, cur_len, 34, 0.6, dur=1.0))
cur_text = span(cur_start, cur_end) if cur_len else "start one today"
svg.append(fade(0.7, f'<text x="{cx[1]:.0f}" y="{STATS_Y + 152}" text-anchor="middle" font-size="14" font-weight="700" fill="#38BDF8">Current streak</text>'
                     f'<text x="{cx[1]:.0f}" y="{STATS_Y + 172}" text-anchor="middle" font-size="12" fill="#6B7280">{cur_text}</text>', 0))

svg.append(counter(f"{cx[2]:.0f}", STATS_Y + 92, best_len, 40, 0.7))
svg.append(fade(0.8, f'<text x="{cx[2]:.0f}" y="{STATS_Y + 128}" text-anchor="middle" font-size="14" fill="#9CA3AF">Longest streak</text>'
                     f'<text x="{cx[2]:.0f}" y="{STATS_Y + 152}" text-anchor="middle" font-size="12" fill="#6B7280">{span(best_start, best_end)}</text>', 0))

# ---------- 31-day chart ----------
svg.append(fade(0.5, f'<rect x="{PAD}" y="{CHART_Y}" width="{W - 2 * PAD}" height="{CHART_H}" rx="14" fill="#10141E" stroke="#1F2430"/>'))
L, R, T, B = PAD + 46, W - PAD - 20, CHART_Y + 62, CHART_Y + CHART_H - 34
pw, ph = R - L, B - T
peak = max(max(counts), 4)
step = next(s for s in (1, 2, 5, 10, 15, 20, 25, 50, 100, 250, 500) if s * 4 >= peak)
top = step * 4
xs = [L + i * pw / (len(counts) - 1) for i in range(len(counts))]
ys = [B - c / top * ph for c in counts]
line = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
area = f"{line} L{xs[-1]:.1f},{B} L{xs[0]:.1f},{B} Z"
best = max(range(len(counts)), key=lambda i: counts[i])
active = sum(1 for c in counts if c)
svg.append(f'<clipPath id="k-reveal"><rect x="0" y="0" width="0" height="{H}"><animate attributeName="width" from="0" to="{W}" begin="0.9s" dur="2.4s" fill="freeze"/></rect></clipPath>')
chart = [f'<text x="{PAD + 18}" y="{CHART_Y + 28}" font-size="15" font-weight="700" fill="#F3F4F6">Last 31 days</text>',
         f'<text x="{PAD + 18}" y="{CHART_Y + 46}" font-size="12" fill="#9CA3AF">{sum(counts)} contributions · {active} active days · best day {counts[best]}</text>']
for k in range(5):
    y = B - ph * k / 4
    chart.append(f'<line x1="{L}" y1="{y:.1f}" x2="{R}" y2="{y:.1f}" stroke="#1F2430"/>'
                 f'<text x="{L - 10}" y="{y + 4:.1f}" text-anchor="end" font-size="11" fill="#6B7280">{step * k}</text>')
for i in list(range(0, len(last31) - 3, 5)) + [len(last31) - 1]:
    d = as_date(last31[i])
    anchor = "end" if i == len(last31) - 1 else "middle"
    chart.append(f'<text x="{xs[i]:.1f}" y="{B + 20}" text-anchor="{anchor}" font-size="11" fill="#6B7280">{d.day} {d:%b}</text>')
svg.append(fade(0.6, "".join(chart), 0))
svg.append(f'<g clip-path="url(#k-reveal)"><path d="{area}" fill="url(#k-fill)"/>'
           f'<path d="{line}" fill="none" stroke="url(#k-ring)" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/></g>')
for i, (x, y) in enumerate(zip(xs, ys)):
    if counts[i]:
        b = 1.0 + 2.2 * i / len(xs)
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="0" fill="#38BDF8" stroke="#10141E" stroke-width="2">'
                   f'<animate attributeName="r" from="0" to="{5 if i == best else 3.5}" begin="{b:.2f}s" dur="0.3s" fill="freeze"/>'
                   f'<title>{last31[i]}: {counts[i]}</title></circle>')

# ---------- snake ----------
svg.append(fade(0.7, f'<rect x="{PAD}" y="{SNAKE_Y}" width="{W - 2 * PAD}" height="{SNAKE_H}" rx="14" fill="#10141E" stroke="#1F2430"/>'
                     f'<text x="{PAD + 18}" y="{SNAKE_Y + 28}" font-size="15" font-weight="700" fill="#F3F4F6">Last 12 months</text>'
                     f'<text x="{PAD + 18}" y="{SNAKE_Y + 46}" font-size="12" fill="#9CA3AF">every square is a day; the snake eats them in order</text>'))
try:
    snake = open(snake_path).read()
    m = re.search(r'<svg([^>]*)>(.*)</svg>', snake, re.S)
    vx, vy, vw, vh = (float(v) for v in re.search(r'viewBox="([^"]+)"', m.group(1)).group(1).split())
    vh -= 40  # trim the empty margin snk leaves below the grid
    vb = f"{vx:g} {vy:g} {vw:g} {vh:g}"
    inner = m.group(2)
    sw = W - 2 * PAD - 20
    sh = round(sw * vh / vw)
    svg.append(f'<svg x="{PAD + 10}" y="{SNAKE_Y + 46}" width="{sw}" height="{sh}" viewBox="{vb}" preserveAspectRatio="xMidYMid meet">{inner}</svg>')
except (OSError, AttributeError) as e:
    svg.append(f'<text x="{W / 2}" y="{SNAKE_Y + SNAKE_H / 2}" text-anchor="middle" font-size="12" fill="#6B7280">snake unavailable</text>')
    print(f"warning: snake not embedded: {e}", file=sys.stderr)

svg.append("  </g>\n</svg>\n")
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
with open(out, "w") as f:
    f.write("\n".join(svg))
print(f"wrote {out}: total {total}, current {cur_len}, longest {best_len}, last31 {sum(counts)}")
