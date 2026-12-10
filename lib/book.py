"""A book's settings, read from books/<slug>/book.toml."""
import dataclasses
import pathlib
import tomllib


@dataclasses.dataclass
class Book:
    root: pathlib.Path
    title: str
    version: int
    author: str
    language: str = "en"
    subtitle: str = ""
    description: str = ""
    runner: str = ""
    python: str = ""
    packages: list = dataclasses.field(default_factory=list)
    max_code_lines: int = 8
    max_output_lines: int = 10

    @classmethod
    def load(cls, root):
        root = pathlib.Path(root)
        with open(root / "book.toml", "rb") as f:
            data = tomllib.load(f)["book"]
        return cls(root=root, **data)

    @property
    def chapters(self):
        return sorted((self.root / "chapters").glob("*.md"))

    @property
    def filename(self):
        return f"{self.title} v{self.version}.epub"
