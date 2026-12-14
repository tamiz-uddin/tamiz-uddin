"""Draw an animated contributions chart (last 31 days) as an SVG.

Usage: GITHUB_TOKEN=... python activity.py <github-user> <output.svg>
Uses only the standard library. The token only needs to read public data.
"""
import datetime as dt
import json
import os
import sys
import urllib.request

user, out = sys.argv[1], sys.argv[2]
end = dt.datetime.now(dt.timezone.utc).replace(hour=23, minute=59, second=59, microsecond=0)
start = (end - dt.timedelta(days=30)).replace(hour=0, minute=0, second=0)
query = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){
  contributionsCollection(from:$from,to:$to){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": query, "variables": {"login": user, "from": start.isoformat(), "to": end.isoformat()}}).encode(),
    headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
)
data = json.load(urllib.request.urlopen(req, timeout=30))
weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
days = [d for w in weeks for d in w["contributionDays"]][-31:]
counts = [d["contributionCount"] for d in days]

W, H = 860, 280
L, R, T, B = 56, 24, 70, 44
pw, ph = W - L - R, H - T - B
peak = max(max(counts), 4)
step = next(s for s in (1, 2, 5, 10, 15, 20, 25, 50, 100, 250, 500) if s * 4 >= peak)
top = step * 4  # four grid steps of a round size
xs = [L + i * pw / (len(counts) - 1) for i in range(len(counts))]
ys = [T + ph - c / top * ph for c in counts]

line = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
area = f"{line} L{xs[-1]:.1f},{T + ph} L{xs[0]:.1f},{T + ph} Z"
total = sum(counts)
best = max(range(len(counts)), key=lambda i: counts[i])
active = sum(1 for c in counts if c)

grid = []
for k in range(5):
    v = step * k
    y = T + ph - ph * k / 4
    grid.append(f'<line x1="{L}" y1="{y:.1f}" x2="{W - R}" y2="{y:.1f}" stroke="#1F2430"/>'
                f'<text x="{L - 10}" y="{y + 4:.1f}" text-anchor="end" font-size="11" fill="#6B7280">{v}</text>')
labels = []
for i in list(range(0, len(days) - 3, 5)) + [len(days) - 1]:
    d = dt.date.fromisoformat(days[i]["date"])
    anchor = "end" if i == len(days) - 1 else "middle"
    labels.append(f'<text x="{xs[i]:.1f}" y="{H - 18}" text-anchor="{anchor}" font-size="11" fill="#6B7280">{d.day} {d.strftime("%b")}</text>')
dots = []
for i, (x, y) in enumerate(zip(xs, ys)):
    if counts[i]:
        b = 0.4 + 2.2 * i / len(xs)
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="0" fill="#38BDF8" stroke="#0A0D14" stroke-width="2">'
                    f'<animate attributeName="r" from="0" to="{5 if i == best else 3.5}" begin="{b:.2f}s" dur="0.3s" fill="freeze"/>'
                    f'<title>{days[i]["date"]}: {counts[i]}</title></circle>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{total} contributions in the last 31 days">
  <defs>
    <linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7928CA" stop-opacity=".55"/><stop offset="1" stop-color="#7928CA" stop-opacity="0"/></linearGradient>
    <linearGradient id="stroke" gradientUnits="userSpaceOnUse" x1="{L}" y1="0" x2="{W - R}" y2="0"><stop offset="0" stop-color="#38BDF8"/><stop offset=".5" stop-color="#7928CA"/><stop offset="1" stop-color="#C5A059"/></linearGradient>
    <clipPath id="reveal"><rect x="0" y="0" width="0" height="{H}"><animate attributeName="width" from="0" to="{W}" begin="0.3s" dur="2.6s" fill="freeze"/></rect></clipPath>
  </defs>
  <rect width="{W}" height="{H}" rx="14" fill="#0A0D14"/>
  <g font-family="Inter, Segoe UI, Helvetica, Arial, sans-serif">
    <text x="24" y="34" font-size="16" font-weight="700" fill="#F3F4F6">Contributions · last 31 days</text>
    <text x="24" y="54" font-size="12" fill="#9CA3AF">{total} contributions · {active} active days · best day {counts[best]}</text>
    <text x="{W - 24}" y="34" text-anchor="end" font-size="11" fill="#6B7280">updated {end:%d %b %Y}</text>
    {"".join(grid)}
    {"".join(labels)}
    <g clip-path="url(#reveal)">
      <path d="{area}" fill="url(#fill)"/>
      <path d="{line}" fill="none" stroke="url(#stroke)" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>
    </g>
    {"".join(dots)}
  </g>
</svg>
'''
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
with open(out, "w") as f:
    f.write(svg)
print(f"wrote {out}: {total} contributions over {len(counts)} days")
