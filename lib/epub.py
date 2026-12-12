"""Turn processed chapters into an EPUB with pandoc.

The reader is a grayscale e-ink screen at best, so code stays
uncolored. Token colors would vanish there and leave noisy spans.
"""
import html
import pathlib
import subprocess
import zipfile

LINKS = pathlib.Path(__file__).resolve().parent / "links.lua"


def make_epub(book, chapters, cover, styles, dist):
    dist.mkdir(exist_ok=True)
    target = dist / book.filename
    subprocess.run(_args(book, chapters, cover, styles, target), check=True)
    if cover:
        _tag_cover(target, book.title)
    return target


def _args(book, chapters, cover, styles, target):
    meta = {
        "title": book.title,
        "subtitle": book.subtitle,
        "author": book.author,
        "lang": book.language,
        "description": book.description,
    }
    args = ["pandoc", "--from=markdown", "--to=epub3",
            "--syntax-highlighting=none",
            f"--css={styles / 'kindle.css'}",
            "--toc", "--toc-depth=1", "--split-level=1",
            "--number-sections", f"--lua-filter={LINKS}",
            f"--metadata=identifier={_identifier(book)}",
            "-o", str(target)]
    for key, value in meta.items():
        if value:
            args.append(f"--metadata={key}:{value}")
    if cover:
        args.append(f"--epub-cover-image={cover}")
    return args + [str(c) for c in chapters]


def _identifier(book):
    """Stable for a slug and version, so a rebuild is the same book."""
    return f"urn:epubify:{book.root.name}:v{book.version}"


def _tag_cover(epub, title):
    """Give the cover image a title. Pandoc's cover page has none."""
    tmp = epub.with_suffix(".epub.tmp")
    with zipfile.ZipFile(epub) as src, zipfile.ZipFile(tmp, "w") as dst:
        for info in src.infolist():
            data = src.read(info.filename)
            if info.filename.endswith("cover.xhtml"):
                data = _insert_title(data, title)
            out = zipfile.ZipInfo(filename=info.filename,
                                  date_time=info.date_time)
            out.compress_type = info.compress_type
            out.external_attr = info.external_attr
            dst.writestr(out, data)
    tmp.replace(epub)


def _insert_title(xml, title):
    text = xml.decode()
    body = text.split("</head>", 1)[-1]
    if "<title>" in body:
        return xml
    start = text.find("<svg ")
    end = text.find(">", start)
    if start == -1 or end == -1:
        return xml
    titled = (f"{text[:end + 1]}<title>{html.escape(title)}</title>"
              f"{text[end + 1:]}")
    return titled.encode()
