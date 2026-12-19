"""Build the toolkit images shown in the profile README.

GitHub shrinks README tables to fit their content, so the toolkit is drawn as
an SVG that stretches to the full width instead.

Edit ROWS, then run: python3 toolkit/build.py
"""

import re
import urllib.request
from dataclasses import dataclass
from pathlib import Path

ROWS = {
    "Frontend": [
        "tanstack",
        "nextjs",
        "reactjs",
        "nuxtjs",
        "vuejs",
        "typescript",
        "shadcnui",
        "tailwindcss",
    ],
    "Backend": ["laravel", "rust", "go", "php", "hono", "nodejs"],
    "Database": ["postgresql", "mysql", "supabase", "prisma", "drizzle"],
    "DevOps": ["amazonwebservices", "cloudflare", "laravelcloud", "vercel"],
}

ICON_API = "https://skills.syvixor.com/api/icons"
TOOLKIT_DIR = Path(__file__).parent
CUSTOM_ICONS_DIR = TOOLKIT_DIR / "icons"

WIDTH = 760
LABEL_WIDTH = 140
ROW_HEIGHT = 76
ICON_SIZE = 48
ICON_GAP = 8
ICON_PADDING = 20
ICON_SCALE = ICON_SIZE / 256  # Icons are drawn on a 256 × 256 canvas.
FONT = (
    "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
)


@dataclass(frozen=True)
class Theme:
    name: str
    text: str
    border: str
    stripe: str


THEMES = [
    Theme("dark", text="#f0f6fc", border="#3d444d", stripe="#151b23"),
    Theme("light", text="#1f2328", border="#d1d9e0", stripe="#f6f8fa"),
]


def load_icons() -> tuple[str, dict[str, str]]:
    """Return the shared icon styles and each icon's SVG, keyed by name."""
    custom = {
        path.stem: path.read_text().strip() for path in CUSTOM_ICONS_DIR.glob("*.svg")
    }
    names = [name for icons in ROWS.values() for name in icons if name not in custom]
    styles, fetched = fetch_icons(names)
    return styles, fetched | custom


def fetch_icons(names: list[str]) -> tuple[str, dict[str, str]]:
    request = urllib.request.Request(
        f"{ICON_API}?perline=15&i={','.join(names)}",
        headers={"User-Agent": "toolkit-build"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        sheet = response.read().decode()

    # The API returns one sprite sheet: shared <style>s in <defs>, then each icon in its own <g>.
    styles = re.search(r"<defs>(.*?)</defs>", sheet, re.DOTALL).group(1)
    icons = re.findall(
        r'<g transform="translate\(\d+, \d+\)">\s*(<svg.*?</svg>)\s*</g>',
        sheet,
        re.DOTALL,
    )
    if len(icons) != len(names):
        raise SystemExit(
            f"Expected {len(names)} icons from {ICON_API}, got {len(icons)}."
        )

    return styles, dict(zip(names, icons))


def render(theme: Theme, styles: str, icons: dict[str, str]) -> str:
    height = ROW_HEIGHT * len(ROWS)
    rows = [
        render_row(index, label, names, theme, icons)
        for index, (label, names) in enumerate(ROWS.items())
    ]
    svg_open = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{WIDTH}" height="{height + 1}" viewBox="0 0 {WIDTH} {height + 1}" fill="none">'
    )

    return "\n".join(
        [
            svg_open,
            f"<defs>{styles}</defs>",
            *rows,
            f'<line x1="{LABEL_WIDTH}" y1="0" x2="{LABEL_WIDTH}" y2="{height + 1}" stroke="{theme.border}"/>',
            f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height}" stroke="{theme.border}"/>',
            "</svg>",
        ]
    )


def render_row(
    index: int, label: str, names: list[str], theme: Theme, icons: dict[str, str]
) -> str:
    top = index * ROW_HEIGHT + 0.5
    parts = []

    if index % 2 == 1:
        parts.append(
            f'<rect x="0.5" y="{top}" width="{WIDTH - 1}" height="{ROW_HEIGHT}" fill="{theme.stripe}"/>'
        )

    parts.append(
        f'<text x="{LABEL_WIDTH / 2}" y="{top + ROW_HEIGHT / 2}" fill="{theme.text}" '
        f'font-family="{FONT}" font-size="16" font-weight="600" '
        f'text-anchor="middle" dominant-baseline="central">{label}</text>'
    )

    icon_top = top + (ROW_HEIGHT - ICON_SIZE) / 2
    for position, name in enumerate(names):
        x = LABEL_WIDTH + ICON_PADDING + position * (ICON_SIZE + ICON_GAP)
        parts.append(
            f'<g transform="translate({x} {icon_top}) scale({ICON_SCALE})">{icons[name]}</g>'
        )

    if index > 0:
        parts.append(
            f'<line x1="0" y1="{top}" x2="{WIDTH}" y2="{top}" stroke="{theme.border}"/>'
        )

    return "\n".join(parts)


def main() -> None:
    styles, icons = load_icons()
    for theme in THEMES:
        path = TOOLKIT_DIR / f"{theme.name}.svg"
        path.write_text(render(theme, styles, icons))
        print(f"Wrote {path.relative_to(TOOLKIT_DIR.parent)}")


if __name__ == "__main__":
    main()
