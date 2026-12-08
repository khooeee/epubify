"""Turn processed chapters into an EPUB with pandoc."""
import subprocess


def make_epub(book, chapters, styles, dist):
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
            f"--css={styles / 'kindle.css'}",
            "--toc", "--toc-depth=2", "--split-level=1",
            "--number-sections", "-o", str(target)]
    for key, value in meta.items():
        if value:
            args.append(f"--metadata={key}:{value}")
    cover = book.root / "cover.png"
    if cover.exists():
        args.append(f"--epub-cover-image={cover}")
    subprocess.run(args + [str(c) for c in chapters], check=True)
    return target
