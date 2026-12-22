"""Draws the profile banner and the project cards as SVG files, in a dark and a
light version (GitHub shows the one that matches the visitor's theme).

Change PROFILE or PROJECTS below, then run:   python scripts/build_assets.py
Only the Python standard library is used.
"""
import random
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "'Cascadia Code', 'Fira Code', Consolas, 'Courier New', monospace"

PROFILE = {
    "name": "Abhinav Varshney",
    "roles": ["ML Engineer", "Agentic AI Developer", "Full Stack Developer", "Open Source Enthusiast",
              "Building AI Solutions"],
    "tagline": "Turning ideas into intelligent AI applications.",
    "place": "Moradabad",
}

THEMES = {
    "dark": dict(bg1="#0a0f1f", bg2="#121a35", text="#e6edf3", muted="#93a1b8", faint="#24324f",
                 card="#0d1526", border="#1f2b45", node_fill="#0d1526", accent1="#22d3ee",
                 accent2="#a78bfa", pill="#17223b", pill_text="#c7d2fe", dots="#1b2742"),
    "light": dict(bg1="#f6f9ff", bg2="#eceffd", text="#0f172a", muted="#526077", faint="#cfd7ee",
                  card="#ffffff", border="#d0d7de", node_fill="#ffffff", accent1="#0891b2",
                  accent2="#7c3aed", pill="#eef2ff", pill_text="#3730a3", dots="#dde3f4"),
}

# Icons are drawn on a 24 x 24 grid with lines (no fill).
ICONS = {
    "shirt": '<path d="M8 3 3.5 6.5 6 11l2-1v11h8V10l2 1 2.5-4.5L16 3c-.6 1.6-2.1 2.6-4 2.6S8.6 4.6 8 3Z"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6"/><path d="m15 15 5.5 5.5"/><path d="M8 10.5h5M10.5 8v5"/>',
    "heart": '<path d="M12 20s-7.5-4.6-7.5-10.4A4.1 4.1 0 0 1 12 7.2a4.1 4.1 0 0 1 7.5 2.4C19.5 15.4 12 20 12 20Z"/>',
    "plug": '<path d="M9 3v5M15 3v5M6.5 8h11v3a5.5 5.5 0 0 1-11 0V8ZM12 16.5V21"/>',
    "passport": '<rect x="5.5" y="3" width="13" height="18" rx="2"/><circle cx="12" cy="10" r="3"/><path d="M9 16.5h6"/>',
    "drop": '<path d="M12 3s6.5 6.8 6.5 11.3a6.5 6.5 0 0 1-13 0C5.5 9.8 12 3 12 3Z"/><path d="M9 14.5a3 3 0 0 0 3 3"/>',
}

# Facts come from each project's own README, code or live site.
PROJECTS = [
    dict(repo="try-on-studio", title="TryOn Studio", icon="shirt", accent=("#f97316", "#ec4899"),
         text="A clothing shop with generative AI virtual try-on: your photo and a garment "
              "become a new photo of you wearing it.",
         tags=["FastAPI", "Hugging Face", "Gradio"], language=("Python", "#3572A5")),
    dict(repo="multi-source-research-agent", title="Multi-Source Research Agent", icon="search",
         accent=("#06b6d4", "#3b82f6"),
         text="A LangGraph agent that searches Google, Bing, Reddit and LinkedIn, studies "
              "each source with Groq LLMs and writes one answer.",
         tags=["LangGraph", "LangChain", "Groq"], language=("Python", "#3572A5")),
    dict(repo="AI-therapist-agent", title="SafeSpace AI Therapist", icon="heart",
         accent=("#f43f5e", "#a855f7"),
         text="A mental health support agent running MedGemma locally with Ollama, with a "
              "Twilio emergency-call tool.",
         tags=["LangGraph", "FastAPI", "Streamlit", "Ollama"], language=("Python", "#3572A5")),
    dict(repo="MCP-server", title="MCP Docs Server", icon="plug", accent=("#10b981", "#06b6d4"),
         text="An MCP server that finds and scrapes library documentation for AI "
              "assistants, built on FastMCP, Serper.dev and Groq.",
         tags=["MCP", "FastMCP", "Groq"], language=("Python", "#3572A5")),
    dict(repo="visa-processing-automation", title="Visa Processing Automation", icon="passport",
         accent=("#8b5cf6", "#6366f1"),
         text="A WhatsApp chatbot that onboards visa applicants, reads passports with OCR "
              "and fills a Google Sheets CRM using an LLM.",
         tags=["n8n", "Twilio", "LlamaParse", "Groq"], language=("n8n workflow", "#ea4b71")),
    dict(repo="AI-Water-Tracker", title="AI Water Tracker", icon="drop", accent=("#0ea5e9", "#22d3ee"),
         text="A hydration tracker with a dashboard, history and personal AI tips from "
              "Llama 3.3 70B through OpenRouter.",
         tags=["Streamlit", "SQLite", "OpenRouter"], language=("Python", "#3572A5")),
]


def wrap(text: str, width: int) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return lines + [line] if line else lines


# ------------------------------------------------------------------ banner

def banner(theme: str) -> str:
    t = THEMES[theme]
    width, height = 1200, 330
    rng = random.Random(7)               # the same "random" network every time
    layers = [(770, 4), (880, 6), (990, 6), (1100, 3)]
    nodes = []
    for x, count in layers:
        gap = 230 / (count - 1)
        nodes.append([(x + rng.uniform(-6, 6), 50 + gap * i + rng.uniform(-6, 6)) for i in range(count)])

    edges, flows = [], []
    for left, right in zip(nodes, nodes[1:]):
        for a in left:
            for b in right:
                edges.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}"/>')
                if rng.random() < 0.22:
                    delay = rng.uniform(0, 3)
                    flows.append(f'<line class="flow" style="animation-delay:-{delay:.2f}s" '
                                 f'x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}"/>')

    pulses = []
    for i in range(6):                   # signals running from the first layer to the last
        path = [rng.choice(layer) for layer in nodes]
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in path)
        pulses.append(f'<circle r="4" fill="url(#pulse)"><animateMotion dur="3.6s" begin="{i * 0.6:.1f}s" '
                      f'repeatCount="indefinite" path="{d}"/></circle>')

    circles = []
    for li, layer in enumerate(nodes):
        for ni, (x, y) in enumerate(layer):
            delay = (li * 0.45 + ni * 0.3) % 3
            circles.append(f'<circle class="node" cx="{x:.1f}" cy="{y:.1f}" r="8"/>'
                           f'<circle class="core" style="animation-delay:{delay:.2f}s" cx="{x:.1f}" cy="{y:.1f}" r="3.4"/>')

    count = len(PROFILE["roles"])
    slot = 100 / count                   # each role is shown for 3 seconds
    roles = "".join(
        f'<text class="role{" first" if i == 0 else ""}" style="animation-delay:{i * 3}s" x="104" y="222">{escape(role)}</text>'
        for i, role in enumerate(PROFILE["roles"]))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(PROFILE['name'])}: {escape(', '.join(PROFILE['roles']))}">
<title>{escape(PROFILE['name'])}</title>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['bg1']}"/><stop offset="1" stop-color="{t['bg2']}"/></linearGradient>
  <linearGradient id="name" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t['accent1']}"/><stop offset="1" stop-color="{t['accent2']}"/></linearGradient>
  <radialGradient id="glowA"><stop offset="0" stop-color="{t['accent1']}" stop-opacity=".22"/><stop offset="1" stop-color="{t['accent1']}" stop-opacity="0"/></radialGradient>
  <radialGradient id="glowB"><stop offset="0" stop-color="{t['accent2']}" stop-opacity=".2"/><stop offset="1" stop-color="{t['accent2']}" stop-opacity="0"/></radialGradient>
  <radialGradient id="pulse"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="{t['accent1']}"/><stop offset="1" stop-color="{t['accent1']}" stop-opacity="0"/></radialGradient>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="{t['dots']}"/></pattern>
  <clipPath id="frame"><rect width="{width}" height="{height}" rx="22"/></clipPath>
</defs>
<style>
  .edges line {{ stroke: {t['faint']}; stroke-width: 1; }}
  .flow {{ stroke: {t['accent1']}; stroke-width: 1.6; stroke-dasharray: 6 14; opacity: .75; animation: flow 3s linear infinite; }}
  .node {{ fill: {t['node_fill']}; stroke: {t['accent1']}; stroke-width: 2; }}
  .core {{ fill: {t['accent2']}; animation: twinkle 3s ease-in-out infinite; }}
  .role {{ font: 600 26px {MONO}; fill: {t['accent1']}; opacity: 0; animation: role {count * 3}s infinite; }}
   @keyframes flow {{ to {{ stroke-dashoffset: -40; }} }}
  @keyframes twinkle {{ 0%, 100% {{ opacity: .35; }} 50% {{ opacity: 1; }} }}
  @keyframes role {{ 0% {{ opacity: 0; }} {slot * .12:.2f}% {{ opacity: 1; }} {slot * .88:.2f}% {{ opacity: 1; }} {slot:.2f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ .flow, .core {{ animation: none; }} .role {{ animation: none; }} .role.first {{ opacity: 1; }} }}
</style>
<g clip-path="url(#frame)">
  <rect width="{width}" height="{height}" fill="url(#bg)"/>
  <rect width="{width}" height="{height}" fill="url(#dots)"/>
  <circle cx="980" cy="60" r="260" fill="url(#glowB)"/>
  <circle cx="160" cy="300" r="300" fill="url(#glowA)"/>
  <g class="edges">{''.join(edges)}</g>
  <g>{''.join(flows)}</g>
  <g>{''.join(pulses)}</g>
  <g>{''.join(circles)}</g>
  <text x="72" y="104" font-family="{SANS}" font-size="15" font-weight="600" letter-spacing="4" fill="{t['muted']}">HI THERE, I'M</text>
  <text x="68" y="170" font-family="{SANS}" font-size="62" font-weight="700" fill="url(#name)">{escape(PROFILE['name'])}</text>
  <text x="72" y="222" font-family="{MONO}" font-size="26" font-weight="600" fill="{t['muted']}">$</text>
  {roles}
  <text x="72" y="266" font-family="{SANS}" font-size="19" fill="{t['text']}" opacity=".9">{escape(PROFILE['tagline'])}</text>
  <g transform="translate(72 284)" fill="none" stroke="{t['muted']}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <path d="M8 20s6-5.6 6-10.5A6 6 0 0 0 2 9.5C2 14.4 8 20 8 20Z"/><circle cx="8" cy="9.5" r="2.2"/>
  </g>
  <text x="94" y="301" font-family="{SANS}" font-size="15" fill="{t['muted']}">{escape(PROFILE['place'])}</text>
</g>
</svg>
'''


# ------------------------------------------------------------------- cards

def card(project: dict, theme: str) -> str:
    t = THEMES[theme]
    width, height = 460, 220
    a1, a2 = project["accent"]
    lines = wrap(project["text"], 54)[:3]
    description = "".join(
        f'<text x="24" y="{106 + i * 21}" font-family="{SANS}" font-size="14" fill="{t["text"]}" opacity=".88">{escape(line)}</text>'
        for i, line in enumerate(lines))
    pills, x = [], 24
    for tag in project["tags"]:
        w = round(len(tag) * 6.9 + 22)
        pills.append(f'<rect x="{x}" y="174" width="{w}" height="26" rx="13" fill="{t["pill"]}"/>'
                     f'<text x="{x + w / 2:.1f}" y="191.5" text-anchor="middle" font-family="{SANS}" '
                     f'font-size="12.5" font-weight="600" fill="{t["pill_text"]}">{escape(tag)}</text>')
        x += w + 8
    language, colour = project["language"]
    lang_width = len(language) * 7.4
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(project['title'])}: {escape(project['text'])}">
<title>{escape(project['title'])}</title>
<defs>
  <linearGradient id="accent" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a1}"/><stop offset="1" stop-color="{a2}"/></linearGradient>
  <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <radialGradient id="glow"><stop offset="0" stop-color="{a2}" stop-opacity="{'.22' if theme == 'dark' else '.12'}"/><stop offset="1" stop-color="{a2}" stop-opacity="0"/></radialGradient>
  <clipPath id="frame"><rect width="{width}" height="{height}" rx="16"/></clipPath>
</defs>
<style>
  .shine {{ animation: shine 4.5s ease-in-out infinite; }}
  @keyframes shine {{ 0% {{ transform: translateX(-180px); }} 60%, 100% {{ transform: translateX({width + 40}px); }} }}
  @media (prefers-reduced-motion: reduce) {{ .shine {{ animation: none; opacity: 0; }} }}
</style>
<g clip-path="url(#frame)">
  <rect width="{width}" height="{height}" fill="{t['card']}"/>
  <circle cx="{width - 40}" cy="10" r="170" fill="url(#glow)"/>
  <rect width="{width}" height="4" fill="url(#accent)"/>
  <rect class="shine" width="140" height="4" fill="url(#shine)"/>
</g>
<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="15.5" fill="none" stroke="{t['border']}"/>
<rect x="24" y="26" width="46" height="46" rx="13" fill="url(#accent)"/>
<g transform="translate(35 37)" fill="none" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{ICONS[project['icon']]}</g>
<text x="86" y="48" font-family="{SANS}" font-size="19" font-weight="700" fill="{t['text']}">{escape(project['title'])}</text>
<text x="86" y="68" font-family="{MONO}" font-size="12" fill="{t['muted']}">way2abhii/{escape(project['repo'])}</text>
{description}
{''.join(pills)}
<circle cx="{width - 24 - lang_width - 10:.1f}" cy="187" r="5.5" fill="{colour}"/>
<text x="{width - 24}" y="191.5" text-anchor="end" font-family="{SANS}" font-size="13" fill="{t['muted']}">{escape(language)}</text>
</svg>
'''


def main() -> None:
    (ASSETS / "cards").mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (ASSETS / f"header-{theme}.svg").write_text(banner(theme), encoding="utf-8")
        for project in PROJECTS:
            (ASSETS / "cards" / f"{project['repo']}-{theme}.svg").write_text(card(project, theme), encoding="utf-8")
    print(f"Drew the banner and {len(PROJECTS)} cards in {len(THEMES)} themes into {ASSETS}")


if __name__ == "__main__":
    main()
