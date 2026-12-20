"""Generate the Build Shelf project cards (assets/shelf/*.svg).

Usage: python build_shelf.py <cover-images-dir> <output-dir>
Cover images (<slug>-cover.jpg, 880x400) are embedded as base64 so the SVG
works inside a GitHub <img>. Cards without an image get an animated cover.
Run by hand when a project changes; the output is committed.
"""
import base64
import os
import sys

if len(sys.argv) != 3:
    raise SystemExit("Usage: python build_shelf.py <cover-images-dir> <output-dir>")

src, out = sys.argv[1], sys.argv[2]
W, H, CH = 440, 352, 200
FONT = "Inter, Segoe UI, Helvetica, Arial, sans-serif"
MONO = "JetBrains Mono, Consolas, monospace"

PROJECTS = [
    dict(slug="layoffos", title="Layoff OS", kind="Linux distribution", accent="#C5A059",
         lines=["Arch Linux with a Golden Gate Liquid Glass desktop:",
                "KDE Plasma 6, Wayland, graphical installer, pacman."],
         chips=["Arch Linux", "KDE Plasma 6", "Wayland"], tag="ISO + website"),
    dict(slug="pcopt", title="PC Optimizer 4", kind="Windows app", accent="#3B82F6",
         lines=["Monitor, clean and tune Windows 10/11, with an AI",
                "agent. Zero telemetry, no permanent admin rights."],
         chips=[".NET 10", "WinUI 3", "C#"], tag="MSI installer"),
    dict(slug="relay", title="Relay", kind="Desktop API client", accent="#8B5CF6",
         lines=["Local-first API client: HTTP/2, GraphQL, WebSocket,",
                "SSE, gRPC, MQTT. Collections live in git as YAML."],
         chips=["Rust", "Tauri v2", "Linux · Win · macOS"], tag="Installers"),
    dict(slug="fastbrowser", title="fast-browser-mcp", kind="AI tooling", accent="#38BDF8",
         lines=["Lets an AI drive your real, logged-in Chrome: smart",
                "waits, page diffs, self-healing macros, 2FA pauses."],
         chips=["MCP", "Chrome MV3", "Node.js"], tag="Open source"),
    dict(slug="procam", title="ProCam", kind="Android app", accent="#F59E0B",
         lines=["Camera app with a Liquid Glass UI, portrait bokeh,",
                "Smart HDR, lens switching and a pro manual deck."],
         chips=["Kotlin", "Jetpack Compose", "CameraX"], tag="Open source"),
    dict(slug="glassvideo", title="Glass Video Editor", kind="Android app", accent="#EC4899",
         lines=["Flutter video editor with a native Media3 engine:",
                "multi-clip trim and join, text, H.264 export."],
         chips=["Flutter", "Dart", "Media3"], tag="Open source"),
    dict(slug="vidloader", title="VidLoader Studio", kind="Web app · PWA · extension", accent="#22D3EE",
         lines=["Video and audio downloader with an FFmpeg queue,",
                "SSRF guards, rate limiting and auto-cleanup."],
         chips=["Node.js", "FFmpeg", "PWA"], tag="Open source"),
    dict(slug="aura", title="Aura Player", kind="Mobile app", accent="#A78BFA",
         lines=["React Native audio player: visualiser, sleep timer,",
                "speed control, Jamendo streaming and local files."],
         chips=["React Native", "Expo", "TypeScript"], tag="Open source"),
]


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def cover_image(slug, accent):
    cover_path = os.path.join(src, f"{slug}-cover.jpg")
    if not os.path.isfile(cover_path):
        print(f"warning: {cover_path} not found; using generated cover")
        return base_cover(accent, f'''
      <rect x="62" y="48" width="316" height="104" rx="52" fill="#121722" stroke="{accent}" stroke-width="2"/>
      <circle cx="220" cy="100" r="38" fill="{accent}" fill-opacity=".18" stroke="{accent}" stroke-width="2"/>
      <path d="M205,100 L216,111 L237,88" fill="none" stroke="{accent}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
      <text x="220" y="184" text-anchor="middle" font-size="18" font-weight="700" fill="#F3F4F6">PROJECT PREVIEW</text>
    ''')
    with open(cover_path, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    # slow "Ken Burns" zoom
    return f'''<g clip-path="url(#cover)">
      <image href="data:image/jpeg;base64,{data}" x="0" y="0" width="{W}" height="{CH}" preserveAspectRatio="xMidYMid slice">
        <animateTransform attributeName="transform" type="scale" values="1;1.06;1" dur="18s" repeatCount="indefinite" additive="sum"/>
      </image>
      <rect width="{W}" height="{CH}" fill="url(#shade)"/>
    </g>'''


def base_cover(accent, inner):
    return f'''<g clip-path="url(#cover)">
      <rect width="{W}" height="{CH}" fill="#0C1019"/>
      <rect width="{W}" height="{CH}" fill="url(#halo)"/>
      <g stroke="#ffffff" stroke-opacity=".04">{"".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{CH}"/>' for x in range(0, W, 22))}{"".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}"/>' for y in range(0, CH, 22))}</g>
      {inner}
      <rect width="{W}" height="{CH}" fill="url(#shade)"/>
    </g>'''


def cover_relay(a):
    nodes = [(90, 100), (220, 60), (220, 140), (350, 100)]
    paths = ["M90,100 C150,100 160,60 220,60", "M90,100 C150,100 160,140 220,140",
             "M220,60 C280,60 290,100 350,100", "M220,140 C280,140 290,100 350,100"]
    g = []
    for i, p in enumerate(paths):
        g.append(f'<path id="rp{i}" d="{p}" fill="none" stroke="{a}" stroke-opacity=".45" stroke-width="2"/>')
        g.append(f'<circle r="4" fill="#fff"><animateMotion dur="2.2s" begin="{i * 0.45}s" repeatCount="indefinite"><mpath href="#rp{i}"/></animateMotion></circle>')
    for x, y in nodes:
        g.append(f'<circle cx="{x}" cy="{y}" r="16" fill="#121722" stroke="{a}" stroke-width="2"/><circle cx="{x}" cy="{y}" r="5" fill="{a}"/>')
    for i, (t, x, y) in enumerate([("HTTP/2", 40, 40), ("GraphQL", 300, 34), ("gRPC", 330, 164), ("MQTT", 38, 160), ("WebSocket", 150, 178), ("SSE", 160, 22)]):
        w = len(t) * 7 + 16
        g.append(f'<g opacity=".0"><animate attributeName="opacity" values="0;.9;.9;0" keyTimes="0;.15;.85;1" dur="6s" begin="{i}s" repeatCount="indefinite"/>'
                 f'<rect x="{x}" y="{y - 13}" width="{w}" height="20" rx="10" fill="#121722" stroke="{a}" stroke-opacity=".6"/>'
                 f'<text x="{x + w / 2}" y="{y + 1}" text-anchor="middle" font-size="11" fill="#E5E7EB" font-family="{MONO}">{t}</text></g>')
    return base_cover(a, "".join(g))


def cover_browser(a):
    return base_cover(a, f'''
      <rect x="70" y="30" width="300" height="150" rx="10" fill="#121722" stroke="#2A2E39"/>
      <rect x="70" y="30" width="300" height="24" rx="10" fill="#1A1F2B"/>
      <circle cx="84" cy="42" r="4" fill="#FF5F57"/><circle cx="97" cy="42" r="4" fill="#FEBC2E"/><circle cx="110" cy="42" r="4" fill="#28C840"/>
      <rect x="124" y="36" width="200" height="12" rx="6" fill="#0C1019"/>
      <rect x="90" y="70" width="140" height="10" rx="5" fill="#2A2E39"/>
      <rect x="90" y="88" width="200" height="8" rx="4" fill="#1F2430"/>
      <rect x="90" y="102" width="170" height="8" rx="4" fill="#1F2430"/>
      <rect x="90" y="126" width="110" height="18" rx="9" fill="none" stroke="#2A2E39"/>
      <rect x="250" y="122" width="96" height="26" rx="13" fill="{a}">
        <animate attributeName="opacity" values="1;1;.55;1;1" keyTimes="0;.55;.6;.66;1" dur="4s" repeatCount="indefinite"/>
      </rect>
      <text x="298" y="139" text-anchor="middle" font-size="12" font-weight="700" fill="#0A0D14">Continue</text>
      <circle cx="298" cy="135" r="4" fill="none" stroke="#fff" stroke-width="2" opacity="0">
        <animate attributeName="r" values="4;4;18;18" keyTimes="0;.58;.7;1" dur="4s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0;0;.8;0" keyTimes="0;.57;.6;.72" dur="4s" repeatCount="indefinite"/>
      </circle>
      <path d="M0,0 L0,16 L4.5,12 L8,19 L10.5,18 L7,11 L13,11 Z" fill="#fff" stroke="#0A0D14" stroke-width="1">
        <animateTransform attributeName="transform" type="translate" values="150,160; 150,160; 296,133; 296,133; 150,160" keyTimes="0;.15;.55;.85;1" dur="4s" repeatCount="indefinite" calcMode="spline" keySplines="0 0 1 1;.4 0 .2 1;0 0 1 1;.4 0 .2 1"/>
      </path>
      <text x="380" y="190" text-anchor="end" font-size="10" fill="#6B7280" font-family="{MONO}">browser_act ▸ click_text</text>''')


def cover_lens(a):
    blades = "".join(
        f'<path d="M0,-58 L40,-20 L0,-6 Z" fill="{a}" fill-opacity="{0.25 + 0.08 * (i % 3)}" transform="rotate({i * 60})"/>' for i in range(6))
    return base_cover(a, f'''
      <g transform="translate(220,100)">
        <circle r="78" fill="none" stroke="#2A2E39" stroke-width="10"/>
        <circle r="78" fill="none" stroke="{a}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="4 8">
          <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="30s" repeatCount="indefinite"/>
        </circle>
        <circle r="62" fill="#0A0D14" stroke="#1F2430" stroke-width="3"/>
        <g>{blades}<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="14s" repeatCount="indefinite"/></g>
        <circle r="14" fill="#0A0D14"><animate attributeName="r" values="12;22;12" dur="5s" repeatCount="indefinite"/></circle>
        <circle cx="-20" cy="-24" r="6" fill="#fff" opacity=".35"/>
      </g>
      <text x="24" y="186" font-size="11" fill="#9CA3AF" font-family="{MONO}">f/1.4 · ISO 100 · 1/250</text>
      <text x="416" y="186" text-anchor="end" font-size="11" fill="{a}" font-family="{MONO}">PORTRAIT</text>''')


def cover_timeline(a):
    clips = [(40, 70, "#8B5CF6"), (116, 110, a), (232, 60, "#38BDF8"), (298, 100, "#C5A059")]
    g = [f'<rect x="30" y="40" width="380" height="74" rx="8" fill="#121722" stroke="#2A2E39"/>',
         f'<text x="220" y="84" text-anchor="middle" font-size="13" fill="#6B7280" font-family="{MONO}">00:00:12:08</text>']
    for i, (x, w, c) in enumerate(clips):
        g.append(f'<rect x="{x}" y="128" width="{w}" height="26" rx="6" fill="{c}" fill-opacity=".75"/>')
        g.append(f'<rect x="{x + 10 + i * 6}" y="160" width="{w - 30}" height="12" rx="4" fill="{c}" fill-opacity=".35"/>')
    g.append(f'''<g><line x1="0" y1="122" x2="0" y2="180" stroke="#fff" stroke-width="2"/><path d="M-6,118 L6,118 L0,126 Z" fill="#fff"/>
      <animateTransform attributeName="transform" type="translate" from="40 0" to="398 0" dur="6s" repeatCount="indefinite"/></g>''')
    return base_cover(a, "".join(g))


def cover_eq(a):
    bars = []
    for i in range(24):
        x = 60 + i * 13.5
        hs = [20 + ((i * 37 + k * 53) % 90) for k in range(5)]
        hs.append(hs[0])
        dur = f"{1.6 + (i % 5) * 0.25:.2f}s"
        bars.append(f'<rect x="{x:.1f}" y="{150 - hs[0]}" width="8" height="{hs[0]}" rx="4" fill="{a}" fill-opacity="{0.45 + (i % 4) * 0.15:.2f}">'
                    f'<animate attributeName="height" values="{";".join(map(str, hs))}" dur="{dur}" repeatCount="indefinite"/>'
                    f'<animate attributeName="y" values="{";".join(str(150 - h) for h in hs)}" dur="{dur}" repeatCount="indefinite"/></rect>')
    return base_cover(a, f'''{"".join(bars)}
      <rect x="60" y="164" width="320" height="4" rx="2" fill="#2A2E39"/>
      <rect x="60" y="164" width="0" height="4" rx="2" fill="{a}"><animate attributeName="width" from="0" to="320" dur="12s" repeatCount="indefinite"/></rect>
      <text x="60" y="186" font-size="10" fill="#6B7280" font-family="{MONO}">now playing · 1.25x · sleep in 20m</text>''')


DRAWN = {"relay": cover_relay, "fastbrowser": cover_browser, "procam": cover_lens, "glassvideo": cover_timeline, "aura": cover_eq}


def card(p):
    a = p["accent"]
    cov = DRAWN[p["slug"]](a) if p["slug"] in DRAWN else cover_image(p["slug"], a)
    chips, x = [], 22
    for c in p["chips"]:
        w = len(c) * 6.9 + 22
        chips.append(f'<rect x="{x:.0f}" y="290" width="{w:.0f}" height="24" rx="12" fill="#121722" stroke="{a}" stroke-opacity=".45"/>'
                     f'<text x="{x + w / 2:.0f}" y="306" text-anchor="middle" font-size="12" fill="#E5E7EB">{esc(c)}</text>')
        x += w + 8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(p["title"])}: {esc(" ".join(p["lines"]))}">
  <defs>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
    <clipPath id="cover"><rect width="{W}" height="{CH}"/></clipPath>
    <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset=".55" stop-color="#0A0D14" stop-opacity="0"/><stop offset="1" stop-color="#0A0D14" stop-opacity=".85"/></linearGradient>
    <radialGradient id="halo" cx=".5" cy=".55" r=".6"><stop offset="0" stop-color="{a}" stop-opacity=".28"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="#7928CA"/></linearGradient>
    <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".10"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  </defs>
  <g clip-path="url(#card)" font-family="{FONT}">
    <rect width="{W}" height="{H}" fill="#0A0D14"/>
    {cov}
    <rect x="-160" y="0" width="120" height="{CH}" fill="url(#sheen)" transform="skewX(-20)">
      <animate attributeName="x" values="-160;-160;600" keyTimes="0;.7;1" dur="7s" repeatCount="indefinite"/>
    </rect>
    <rect x="16" y="16" width="{len(p["kind"]) * 6.6 + 24:.0f}" height="24" rx="12" fill="#0A0D14" fill-opacity=".75" stroke="{a}" stroke-opacity=".6"/>
    <text x="{16 + (len(p["kind"]) * 6.6 + 24) / 2:.0f}" y="32" text-anchor="middle" font-size="11.5" font-weight="600" fill="#F3F4F6">{esc(p["kind"])}</text>
    <text x="22" y="234" font-size="20" font-weight="800" fill="#F3F4F6">{esc(p["title"])}</text>
    <text x="{W - 22}" y="233" text-anchor="end" font-size="11" fill="{a}">{esc(p["tag"])}</text>
    <text x="22" y="256" font-size="12.5" fill="#9CA3AF">{esc(p["lines"][0])}</text>
    <text x="22" y="274" font-size="12.5" fill="#9CA3AF">{esc(p["lines"][1])}</text>
    {"".join(chips)}
    <text x="{W - 22}" y="336" text-anchor="end" font-size="11.5" fill="#6B7280">View on GitHub →</text>
    <rect x="22" y="330" width="40" height="3" rx="1.5" fill="{a}"/>
  </g>
  <rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="15.5" fill="none" stroke="url(#edge)" stroke-opacity=".45" stroke-width="1.5">
    <animate attributeName="stroke-opacity" values=".25;.7;.25" dur="5s" repeatCount="indefinite"/>
  </rect>
</svg>
'''


os.makedirs(out, exist_ok=True)
for p in PROJECTS:
    path = os.path.join(out, f"{p['slug']}.svg")
    with open(path, "w") as f:
        f.write(card(p))
    print(f"wrote {path} ({os.path.getsize(path) // 1024} KB)")
