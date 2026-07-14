"""Generate ASCII art and themed terminal SVGs for the profile README.

Run from the repository root:
    python3 gitreadme/generate_profile.py

Or run from inside the ``gitreadme`` directory:
    python3 generate_profile.py

This regenerates ``portrait.txt``, ``light.svg``, and ``dark.svg`` next to
this script.
"""

from html import escape
from pathlib import Path
from typing import cast

from PIL import Image, ImageChops, ImageEnhance, ImageFilter, ImageOps

ROOT = Path(__file__).parent
SOURCE = ROOT / "example.jpeg"
ASCII_OUTPUT = ROOT / "portrait.txt"
WIDTH = 94
HEIGHT = 42
# Monospace characters are roughly twice as tall as they are wide. Compensate
# for that so the complete source image fills the available ASCII column.
CHARACTER_ASPECT_RATIO = 0.5
CHARACTERS = "@%#*+=-:. "


def image_to_ascii() -> list[str]:
    image = Image.open(SOURCE).convert("L")
    image = ImageOps.autocontrast(image, cutoff=1)
    image = ImageEnhance.Contrast(image).enhance(1.2)

    # Preserve the fine outlines of the smaller chess pieces. Brightness-only
    # conversion lets the large checkerboard overpower those details, so blend
    # a sharpened edge map into the grayscale source before reducing its size.
    edges = image.filter(ImageFilter.FIND_EDGES)
    edges = ImageOps.invert(ImageOps.autocontrast(edges, cutoff=1))
    image = ImageChops.darker(image, edges)
    image = image.filter(ImageFilter.UnsharpMask(radius=1.2, percent=180, threshold=2))
    source_width, source_height = image.size
    rendered_height = round(
        WIDTH * (source_height / source_width) * CHARACTER_ASPECT_RATIO
    )
    rendered_height = min(rendered_height, HEIGHT)
    image = image.resize((WIDTH, rendered_height), Image.Resampling.LANCZOS)

    canvas = Image.new("L", (WIDTH, HEIGHT), 255)
    offset = ((WIDTH - image.width) // 2, (HEIGHT - image.height) // 2)
    canvas.paste(image, offset)

    # The canvas is explicitly in grayscale (``L``) mode, so Pillow returns
    # one integer intensity per pixel despite its broader type annotation.
    pixels = cast(list[int], list(canvas.get_flattened_data()))
    rows = []
    for y in range(HEIGHT):
        row = pixels[y * WIDTH : (y + 1) * WIDTH]
        rows.append(
            "".join(CHARACTERS[p * (len(CHARACTERS) - 1) // 255] for p in row).rstrip()
        )
    return rows


def build_svg(lines: list[str], *, dark: bool) -> str:
    background = "#0d1117" if dark else "#f6f8fa"
    text = "#c9d1d9" if dark else "#24292f"
    muted = "#8b949e" if dark else "#57606a"
    cyan = "#39c5cf" if dark else "#0969da"
    green = "#7ee787" if dark else "#1a7f37"
    red = "#ff7b72" if dark else "#cf222e"

    ascii_rows = []
    for index, line in enumerate(lines):
        ascii_rows.append(
            f'<tspan x="-10" y="{index * 10}">{escape(line) or " "}</tspan>'
        )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" font-family="ConsolasFallback,Consolas,monospace" width="1180px" height="530px" font-size="15px" role="img" aria-labelledby="title desc">
  <title id="title">Ryan's terminal profile</title>
  <desc id="desc">ASCII chess illustration beside a short developer profile.</desc>
  <style>
    @font-face {{
      src: local('Consolas'), local('Consolas Bold');
      font-family: 'ConsolasFallback';
      font-display: swap;
      -webkit-size-adjust: 109%;
      size-adjust: 109%;
    }}
    .key {{ fill: {cyan}; }}
    .value {{ fill: {text}; }}
    .addColor {{ fill: {green}; }}
    .delColor {{ fill: {red}; }}
    .cc {{ fill: {muted}; }}
    text, tspan {{ white-space: pre; }}
  </style>
  <rect width="1180px" height="530px" fill="{background}" rx="15"/>
  <g transform="translate(22,55) scale(0.50,1)">
    <text x="0" y="0" class="key ascii">{''.join(ascii_rows)}</text>
  </g>
  <text x="500" y="30" class="value">
    <tspan x="520" y="30" class="key" font-size="17px">Ryan</tspan><tspan class="value"> ─────────────────────────────────────────</tspan>
    <tspan x="520" y="52" class="cc">. </tspan><tspan class="key">Subject</tspan><tspan class="value">:</tspan><tspan class="cc"> .................... </tspan><tspan x="810" class="value">Ryan</tspan>
    <tspan x="520" y="74" class="cc">. </tspan><tspan class="key">Focus</tspan><tspan class="value">:</tspan><tspan class="cc"> ...................... </tspan><tspan x="810" class="value">Software Engineering</tspan>
    <tspan x="520" y="96" class="cc">. </tspan><tspan class="key">Security</tspan><tspan class="value">:</tspan><tspan class="cc"> ................... </tspan><tspan x="810" class="value">Cybersecurity</tspan>
    <tspan x="520" y="118" class="cc">. </tspan><tspan class="key">Role</tspan><tspan class="value">:</tspan><tspan class="cc"> ....................... </tspan><tspan x="810" class="value">AI Engineer</tspan>
    <tspan x="520" y="140" class="cc">. </tspan><tspan class="key">Status</tspan><tspan class="value">:</tspan><tspan class="cc"> ..................... </tspan><tspan x="810" class="value">Building • Learning • Shipping</tspan>
    <tspan x="520" y="162" class="cc">. </tspan>
    <tspan x="520" y="184" class="cc">. </tspan><tspan class="key">Neural.Core</tspan><tspan class="value">:</tspan><tspan class="cc"> ................ </tspan><tspan x="810" class="value">Python, Javascript, React, Vue.js</tspan>
    <tspan x="520" y="206" class="cc">. </tspan><tspan class="key">Neural.AI</tspan><tspan class="value">:</tspan><tspan class="cc"> .................. </tspan><tspan x="810" class="value">LangChain, Langgraph, RAG, Transformers</tspan>
    <tspan x="520" y="228" class="cc">. </tspan><tspan class="key">Neural.Frontend</tspan><tspan class="value">:</tspan><tspan class="cc"> ............ </tspan><tspan x="810" class="value">HTML/CSS, React, Streamlit, Figma</tspan>
    <tspan x="520" y="250" class="cc">. </tspan><tspan class="key">Neural.Backend</tspan><tspan class="value">:</tspan><tspan class="cc"> ............. </tspan><tspan x="810" class="value">Flask, Fast API, Mongo DB</tspan>
    <tspan x="520" y="272" class="cc">. </tspan><tspan class="key">Neural.Stack</tspan><tspan class="value">:</tspan><tspan class="cc"> ............... </tspan><tspan x="810" class="value">Agentic AI, LLMs, Prompt Engineering</tspan>
    <tspan x="520" y="294" class="cc">. </tspan><tspan class="key">Neural.Cloud</tspan><tspan class="value">:</tspan><tspan class="cc"> ............... </tspan><tspan x="810" class="value">AWS, Microsoft Azure</tspan>
    <tspan x="520" y="316" class="cc">. </tspan>
    <tspan x="520" y="338" class="delColor">─ Contact</tspan><tspan class="value"> ───────────────────────────────────────</tspan>
    <tspan x="520" y="366" class="cc">. </tspan><tspan class="key">Grid.GitHub</tspan><tspan class="value">:</tspan><tspan class="cc"> ................ </tspan><tspan x="810" class="value">github.com/ryannator</tspan>
    <tspan x="520" y="388" class="cc">. </tspan>
    <tspan x="520" y="410" class="delColor">─ GitHub</tspan><tspan class="value"> ─────────────────────────────────────────</tspan>
    <tspan x="520" y="438" class="cc">. </tspan><tspan class="key">Profile</tspan><tspan class="value">:</tspan><tspan class="cc"> .................... </tspan><tspan x="810" class="value">@ryannator</tspan>
    <tspan x="520" y="466" class="cc">. </tspan><tspan class="key">Mission</tspan><tspan class="value">:</tspan><tspan class="cc"> .................... </tspan><tspan x="810" class="addColor">Collaborate • Build • Grow</tspan>
  </text>
</svg>
"""


def main() -> None:
    lines = image_to_ascii()
    ASCII_OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (ROOT / "dark.svg").write_text(build_svg(lines, dark=True), encoding="utf-8")
    (ROOT / "light.svg").write_text(build_svg(lines, dark=False), encoding="utf-8")
    print(f"Generated {len(lines)} ASCII rows and two themed SVGs.")


if __name__ == "__main__":
    main()
