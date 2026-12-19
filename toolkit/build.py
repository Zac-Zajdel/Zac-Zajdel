"""Build the full-width toolkit table images shown in the profile README.

GitHub sizes README tables to their content, so the toolkit is drawn as an
SVG instead, which scales to the full width like the snake does.

Edit ROWS, then run: python3 toolkit/build.py
"""

import re
import urllib.request
from pathlib import Path

ROWS = [
    ("Frontend", ["tanstack", "nextjs", "reactjs", "nuxtjs", "vuejs", "typescript", "shadcnui", "tailwindcss"]),
    ("Backend", ["laravel", "rust", "go", "php", "hono", "nodejs"]),
    ("Database", ["postgresql", "mysql", "supabase", "prisma", "drizzle"]),
    ("DevOps", ["amazonwebservices", "cloudflare", "laravelcloud", "vercel"]),
]

THEMES = {
    "dark": {"text": "#f0f6fc", "border": "#3d444d", "stripe": "#151b23"},
    "light": {"text": "#1f2328", "border": "#d1d9e0", "stripe": "#f6f8fa"},
}

# Icons the icon service doesn't have, drawn as tiles that switch colors the same way its icons do.
CUSTOM_ICONS = {
    "laravelcloud": (
        '<svg id="laravelcloud" width="256" height="256" viewBox="0 0 256 256" fill="none">'
        "<style>#laravelcloud rect {fill: #15191C} #laravelcloud path {fill: #F4F2ED} "
        "@media (prefers-color-scheme: light) {#laravelcloud rect {fill: #F4F2ED} #laravelcloud path {fill: #15191C}}</style>"
        '<rect width="256" height="256" rx="40"/>'
        '<path transform="translate(48 48) scale(10)" '
        'd="M15 10.33 10.33 15H1V5.67L5.67 1H15zM5.67 3.8v.93h5.6v5.6h.93V3.8zm0-.93h7.47v7.47h.93V1.93h-8.4v.93Zm0 2.8v4.67h4.67V5.67z"/>'
        "</svg>"
    ),
}

WIDTH = 760
LABEL_WIDTH = 140
ROW_HEIGHT = 76
ICON_SIZE = 48
ICON_GAP = 8
ICON_PADDING = 20
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"


def fetch_icons(names: list[str]) -> tuple[str, dict[str, str]]:
    url = f"https://skills.syvixor.com/api/icons?perline=15&i={','.join(names)}"
    request = urllib.request.Request(url, headers={"User-Agent": "toolkit-build"})
    with urllib.request.urlopen(request, timeout=30) as response:
        svg = response.read().decode()

    styles = re.search(r"<defs>(.*?)</defs>", svg, re.S).group(1)
    icons = re.findall(r'<g transform="translate\(\d+, \d+\)">\s*(<svg.*?</svg>)\s*</g>', svg, re.S)
    if len(icons) != len(names):
        raise SystemExit(f"expected {len(names)} icons, got {len(icons)}")
    return styles, dict(zip(names, icons))


def build(theme: dict, styles: str, icons: dict[str, str]) -> str:
    height = ROW_HEIGHT * len(ROWS)
    scale = ICON_SIZE / 256
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{WIDTH}" height="{height + 1}" viewBox="0 0 {WIDTH} {height + 1}" fill="none">',
        f"<defs>{styles}</defs>",
    ]

    for index, (label, names) in enumerate(ROWS):
        top = index * ROW_HEIGHT + 0.5
        if index % 2 == 1:
            parts.append(f'<rect x="0.5" y="{top}" width="{WIDTH - 1}" height="{ROW_HEIGHT}" fill="{theme["stripe"]}"/>')
        parts.append(
            f'<text x="{LABEL_WIDTH / 2}" y="{top + ROW_HEIGHT / 2}" fill="{theme["text"]}" '
            f'font-family="{FONT}" font-size="16" font-weight="600" '
            f'text-anchor="middle" dominant-baseline="central">{label}</text>'
        )
        for position, name in enumerate(names):
            x = LABEL_WIDTH + ICON_PADDING + position * (ICON_SIZE + ICON_GAP)
            y = top + (ROW_HEIGHT - ICON_SIZE) / 2
            icon = icons.get(name) or CUSTOM_ICONS[name]
            parts.append(f'<g transform="translate({x} {y}) scale({scale})">{icon}</g>')
        if index:
            parts.append(f'<line x1="0" y1="{top}" x2="{WIDTH}" y2="{top}" stroke="{theme["border"]}"/>')

    parts.append(f'<line x1="{LABEL_WIDTH}" y1="0" x2="{LABEL_WIDTH}" y2="{height + 1}" stroke="{theme["border"]}"/>')
    parts.append(f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height}" stroke="{theme["border"]}"/>')
    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    names = [name for _, row in ROWS for name in row if name not in CUSTOM_ICONS]
    styles, icons = fetch_icons(names)
    out = Path(__file__).parent
    for theme_name, theme in THEMES.items():
        (out / f"{theme_name}.svg").write_text(build(theme, styles, icons))
        print(f"wrote toolkit/{theme_name}.svg")
