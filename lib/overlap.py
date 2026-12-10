"""Find wording a book shares with the sources it drew on.

Reports two things: long runs of identical words, and sentences that
use mostly the same words. Both are leads to read, not verdicts; code
and stock phrases match too.
"""
import collections
import json
import re

RUN = 9  # identical words in a row
SIMILAR = 0.6  # shared words / all words, in two sentences
CANDIDATES = 40  # source sentences compared with each book sentence
RARE = 8  # words used to pick those candidates
COMMON = 4000  # a word in more source sentences than this picks nothing

SUFFIXES = {".html", ".ipynb", ".md", ".mdx", ".py", ".pyi", ".rst",
            ".sh", ".sql", ".stim", ".tex", ".toml", ".txt"}
PROSE = {".html", ".ipynb", ".md", ".mdx", ".rst", ".tex", ".txt"}
STOP = set("a an and are as at be by can each for from has have if in is it "
           "its not of on one or that the this to with you your".split())

Match = collections.namedtuple("Match", "size chapter text source")


def find_overlap(book, roots):
    """Return (files read, identical runs, similar sentences)."""
    paths = [p for root in roots for p in _files(root)]
    sources = [(str(p), p.suffix, _read(p)) for p in paths]
    chapters = [(c.name, c.read_text()) for c in book.chapters]
    prose = [(name, text) for name, suffix, text in sources if suffix in PROSE]
    return (len(sources),
            _runs(chapters, [(name, text) for name, _, text in sources]),
            _similar(chapters, prose))


def _files(root):
    found = [root] if root.is_file() else sorted(root.rglob("*"))
    return [p for p in found if p.is_file() and p.suffix in SUFFIXES
            and ".git" not in p.parts]


def _read(path):
    text = path.read_text(errors="ignore")
    if path.suffix == ".html":
        return re.sub(r"<[^>]+>", " ", text)
    if path.suffix == ".ipynb":
        try:
            cells = json.loads(text)["cells"]
        except (ValueError, KeyError, TypeError):
            return text
        return "\n\n".join("".join(c.get("source", "")) for c in cells)
    return text


def _words(text):
    return re.findall(r"[a-z0-9_]+", text.lower())


def _grams(words):
    return (tuple(words[i:i + RUN]) for i in range(len(words) - RUN + 1))


def _runs(chapters, sources):
    wanted = {g for _, text in chapters for g in _grams(_words(text))}
    seen = {}
    for name, text in sources:
        for gram in _grams(_words(text)):
            if gram in wanted:
                seen.setdefault(gram, name)
    out = []
    for chapter, text in chapters:
        words = _words(text)
        start = end = 0
        source = None
        for i, gram in enumerate(_grams(words)):
            if gram not in seen:
                continue
            if source is None or i > end:
                if source:
                    out.append(_run(chapter, words[start:end], source))
                start, source = i, seen[gram]
            end = i + RUN
        if source:
            out.append(_run(chapter, words[start:end], source))
    return sorted(out, reverse=True)


def _run(chapter, words, source):
    return Match(len(words), chapter, " ".join(words), source)


def _similar(chapters, sources):
    known, index = [], collections.defaultdict(list)
    seen = set()
    for name, text in sources:
        for sentence, words in _sentences(text):
            if words in seen:
                continue
            seen.add(words)
            for word in words:
                index[word].append(len(known))
            known.append((sentence, words, name))
    out = []
    for chapter, text in chapters:
        for sentence, words in _sentences(text):
            votes = collections.Counter()
            hits = (index[w] for w in words if w in index)
            for rows in sorted(hits, key=len)[:RARE]:
                if len(rows) <= COMMON:
                    votes.update(rows)
            scored = [(len(words & known[i][1]) / len(words | known[i][1]), i)
                      for i, _ in votes.most_common(CANDIDATES)]
            score, i = max(scored, default=(0, None))
            if score >= SIMILAR:
                theirs, _, name = known[i]
                out.append(Match(round(score, 2), chapter,
                                 f"{sentence} <> {theirs}", name))
    return sorted(out, reverse=True)


def _sentences(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    for block in re.split(r"\n\s*\n", text):
        for sentence in re.split(r"(?<=[.!?])\s+", " ".join(block.split())):
            words = frozenset(_words(sentence)) - STOP
            if 7 <= len(words) <= 50:
                yield sentence, words
