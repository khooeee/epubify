"""Turn processed chapters into an EPUB with pandoc.

The reader is a grayscale e-ink screen at best, so code stays
uncolored. Token colors would vanish there and leave noisy spans.
"""
import subprocess


def make_epub(book, chapters, cover, styles, dist):
    dist.mkdir(exist_ok=True)
    target = dist / book.filename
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
            "--toc", "--toc-depth=2", "--split-level=1",
            "--number-sections", "-o", str(target)]
    for key, value in meta.items():
        if value:
            args.append(f"--metadata={key}:{value}")
    if cover:
        args.append(f"--epub-cover-image={cover}")
    subprocess.run(args + [str(c) for c in chapters], check=True)
    return target
