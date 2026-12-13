# Preface {.unnumbered}

A Rust compiler already checks a great deal. It proves your types line
up and, for safe code, that memory stays inside its bounds. What it
cannot prove is that the program does what you meant. A function that
adds one instead of two compiles fine. So does one that returns the
wrong answer on a rare input, or an `unsafe` block whose pointer is one
byte off.

Anneal is a new tool that tries to close that gap. You give it three
things: your program, a written specification of what the program
should do, and a proof that the program meets the specification. It
checks all three against each other and hands back a receipt that says
what was proven, what was assumed, and what was not checked at all.

Anneal is alpha software, version 0.2.0-alpha, and it says so on every
run. It verifies only a small part of Rust today. This book teaches
what it does now, honestly: what the receipt means, how to read a
failed run, and where the edges of the supported subset lie. Treat
every green check as a useful signal, not a guarantee.

## Who this book is for {.unnumbered}

You write Rust, or want to. You know what a function, a pointer and
an `unsafe` block are. You do not need to know anything about formal
verification or proof assistants; the book explains the few Lean 4
ideas the examples use, and keeps them small.

## The running example {.unnumbered}

The book builds one tiny crate, `scalar`, a single Rust file with a
handful of small functions. It starts with a function that returns
zero, gets a specification and a proof, and then grows: a second
function, a deliberate bug, a function the current version refuses,
and finally an `unsafe` function verified under Anneal's newer,
experimental profile.

Along the way the same four files appear again and again: the Rust
source, a `request.json` that says what to verify, a `Spec.lean` that
states the intended behavior, and a `Proof.lean` that proves it. Once
you know those four files, everything else is detail.

## How the book is organised {.unnumbered}

1. **The idea** (chapters 1–3): what Anneal proves, how to install it,
   and your first verified function.
2. **The four files** (chapters 4–6): the request, the specification,
   and the proof, one file at a time.
3. **When it says no** (chapters 7–8): reading a failure, and the edge
   of what the current version accepts.
4. **Further** (chapters 9–12): real Cargo packages, the experimental
   profile for references and pointers, receipts and the trust model,
   and where the project is going.

Each chapter ends with a summary and a few questions to think about.
The answers are in Appendix B.

## Following along {.unnumbered}

Every runnable example was tested with **cargo-anneal
0.2.0-alpha.16** on Ubuntu Linux (x86-64) in December 2026, with its
pinned toolchain installed by `cargo anneal setup`. The output you see
is the real output, captured when the book was built. Install the same
version with:

```bash
cargo install --locked cargo-anneal --version 0.2.0-alpha.16
```

then fetch its toolchain:

```console
cargo anneal setup
```

Two small edits keep the output readable. Verification digests are
shown as `sha256:...` followed by twelve characters, and timings are
not shown at all. Long lines, such as the assumption caveat, are left
whole even when they run past the edge of the page.

## Versions {.unnumbered}

| Piece | Version |
|---|---|
| cargo-anneal | 0.2.0-alpha.16 (crates.io, 2026-12-04) |
| Pinned Lean toolchain | the archive `cargo anneal setup` installs for that release |
| Rust | whatever `rustc` capture uses; examples target `x86_64-unknown-linux-gnu`, edition 2024 for the standalone crate and 2021 for the Cargo package |
| Operating system | Ubuntu Linux, x86-64, glibc |

All examples ran on this setup. The unsafe example in chapter 10 uses
Anneal's experimental Profile v2; every other example uses Profile v1.
No example went untested.
