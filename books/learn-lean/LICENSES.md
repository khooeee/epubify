# License check for Proving Software with Lean 4 Proofs

Checked 2026-12-16 for version 1. This is diligence for a personal
edition, not legal advice.

**Verdict** — no blocking issue found for personal reading. The
programs, explanations, examples and vector cover are original.
There is no imported artwork, dataset, program source or font file
in the book. The build renders the lettering into the cover image.

## Sources

| Source | Terms checked | Use |
|---|---|---|
| [Lean 4 distribution](https://github.com/leanprover/lean4/blob/v4.37.0/LICENSE) | Apache 2.0, installed license and library headers | Runs the examples and supplies library facts and diagnostics |
| [Language reference](https://github.com/leanprover/reference-manual/blob/main/LICENSE) | Apache 2.0 | Checked terminology, proof states and tactics |
| [Git merge manual](https://github.com/git/git/blob/master/Documentation/git-merge.adoc) | [GPL 2](https://github.com/git/git/blob/master/COPYING) | Background on the three inputs to a merge only |
| [Pandoc 3.14](https://github.com/jgm/pandoc/blob/3.14/COPYRIGHT) | GPL 2 or later, templates also BSD 3-clause | EPUB generation |

## Names

The [Lean FRO policy](https://lean-lang.org/trademark-policy/)
permits descriptive references in independent books. It asks for an
adjective followed by a noun. The title uses ordinary lettering.
The [Git project policy](https://git-scm.com/about/trademark) allows
factual references. Only our own model is verified. No logo or
endorsement. The preface identifies both owners. A title search
found no obvious exact match. Checked the Lean FRO mark and the
unrelated [Lean Technologies](https://www.leantech.me/) branding.

## Wording overlap

Compared the manuscript with 950 files using `bin/overlap learn-lean`.
The comparison used the installed 4.37.0 distribution's Init sources
(commit 8ace68f13a4e75a6379035dc8cb6366221ca8c1d), the Manual directory
of the language reference on main, the Git merge manual on master,
the two name policies, and the downloaded license and copyright files.
The .lean and .adoc inputs were staged as .txt in a temporary folder
so the checker could read them.

Reviewed all four matches of nine or more words. Three are standard
list or natural number induction syntax in chapter 5. One is the
reference manual link in Appendix A. The longest match was eleven
words. No sentences reached the 60% similarity threshold.

## Not checked

- Trademark registers, every name in other industries or other books.
- Redistribution rights for the macOS font used in rendered lettering.
- Every dependency of the build tools or all source files outside the
  comparison set. No upstream executables are bundled.

## Before publishing

- Recheck name policies and attribution for the intended market.
- Retain the independence notice. Check rendered font rights and
  include the repository MIT notice and applicable template and
  diagnostic notices with a distributed edition.
- Follow the publication guidance in the make-epub skill.
