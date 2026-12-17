"""Draw a book's cover: its cover.svg art with the title set on top."""
import html
import subprocess
import textwrap

WIDTH = 1600
MARGIN = 130
SERIES = "Bedtime Series"
CREAM = "#f6ecd2"
FONT = "Iowan Old Style, Palatino, Georgia, serif"
RENDERER = "resvg-py==0.5.0"
RENDER = """
import pathlib, sys, resvg_py
art, png = map(pathlib.Path, sys.argv[1:])
png.write_bytes(bytes(resvg_py.svg_to_bytes(svg_string=art.read_text())))
"""


def make_cover(book, cache):
    """Return the path of the book's cover image, or None without art."""
    ready = book.root / "cover.png"
    if ready.exists():
        return ready
    art = book.root / "cover.svg"
    if not art.exists():
        return None
    cache.mkdir(parents=True, exist_ok=True)
    svg, png = cache / "cover.svg", cache / "cover.png"
    body, _ = art.read_text().rsplit("</svg>", 1)
    svg.write_text(f"{body}{_lettering(book)}</svg>\n")
    subprocess.run(["uv", "run", "--no-project", "--quiet", "--with", RENDERER,
                    "python", "-c", RENDER, str(svg), str(png)], check=True)
    return png


def _lettering(book):
    """The series, title and subtitle at the top, the author below."""
    # Let longer titles use the width of the cover before shrinking
    # the type to squeeze a fourth line into the title area.
    width = 9
    title = textwrap.wrap(book.title, width, break_long_words=False)
    while len(title) > 3:
        width += 1
        title = textwrap.wrap(book.title, width, break_long_words=False)
    longest = max(map(len, title))
    size = round(min(245, 540 / len(title),
                     (WIDTH - 2 * MARGIN) / (0.54 * longest)))
    y, out = 210, [_small_capitals(SERIES, 190)]
    for line in title:
        y += round(size * 0.94)
        out.append(_text(line, y, size, 'font-weight="bold"'))
    y += 30
    for line in textwrap.wrap(book.subtitle, 40):
        y += 84
        out.append(_text(line, y, 66, 'font-style="italic"'))
    out.append(_small_capitals(book.author, 2460))
    return "\n".join(out)


def _small_capitals(line, y):
    return _text(line.upper(), y, 52, 'letter-spacing="10"')


def _text(line, y, size, extra):
    return (f'<text x="{MARGIN}" y="{y}" font-family="{FONT}" '
            f'font-size="{size}" fill="{CREAM}" {extra}>'
            f"{html.escape(line)}</text>")
