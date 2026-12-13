# Install and Setup

Anneal ships as a Cargo subcommand, `cargo-anneal`, plus a pinned
toolchain it downloads on first use. The toolchain holds a specific
Lean 4 build and the trusted libraries the verifier checks proofs
against, so every run uses exactly the components the release was
tested with. Nothing about the verification is taken from your
system's Lean installation, because a proof checked by a different
kernel is a different claim.

You need a Rust toolchain with Cargo first. Any recent stable Rust
works for installing the subcommand; the verifier itself uses its own
pinned pieces, down to the `rustc` it captures MIR from. Linux on
x86-64 is the supported target for the alpha — the sandboxed Lean
elaboration relies on Linux facilities — and the examples in this
book were all run there.

## Install the subcommand

```bash
cargo install --locked cargo-anneal --version 0.2.0-alpha.16
```

`--locked` builds with the exact dependency versions the release was
published with, and `--version` picks the release this book uses. The
crate is a normal Rust binary, so the install takes a minute or two
of compiling. When it finishes, the `cargo-anneal` executable sits in
`~/.cargo/bin` next to `cargo`.

## Fetch the toolchain

```console
cargo anneal setup
```

This downloads the versioned toolchain archive into the per-user
cache, under `~/.cache/anneal/` by default, and unpacks it. Run it
once; later runs reuse the cached copy. `setup` and `verify` must run
as the same user with the same `XDG_CACHE_HOME`, or `verify` will not
find what `setup` installed.

If you are behind a proxy or want the archive somewhere else, the
command accepts `--local-archive <path>` to install a local copy
instead of the remote one. Builds compiled with `--no-default-features`
omit the downloader entirely and then require explicit `--capture`,
`--sysroot`, and `--lean` paths on every `verify` — an option for
distribution packagers, not for following along here.

## Check the install

```console
cargo anneal --version
cargo anneal setup
```

The first prints the version string. The second is safe to repeat: it
reports the cached toolchain again rather than downloading twice.

## The bundled skills

`cargo-anneal` ships four short guides inside the binary, written for
agents but readable by humans:

```console
cargo anneal skill list
```

`cargo-anneal` covers running the verifier — requests, flags, exit
codes, and how to read a receipt. `spec-authoring` is the discipline
this book keeps circling: gather intent from docs and callers before
reading the code, avoid vacuous and echoed specs, and classify every
spec change. `proof-scaling` is for the day `execProg` and `simp`
stall on a larger function. `boundary-audit` is the pre-ship review
of the edge between your proof and the crate you actually ship.

This book is a gentler on-ramp to the same ground; when you are ready
for detail, `cargo anneal skill <name>` prints the full text, and
`cargo anneal skill --example` prints a complete runnable example you
can adapt.

## A note on versions

Anneal is in fast motion. The crates.io page listed a new alpha every
few days while this book was written, and the supported Rust subset
grows with each one. Everything here was checked against
0.2.0-alpha.16. When a command in the book and your installed version
disagree, trust `cargo anneal <command> --help` and the alpha guide in
the repository over the book.

## Summary

- `cargo install --locked cargo-anneal --version 0.2.0-alpha.16`
  installs the subcommand.
- `cargo anneal setup` downloads the pinned Lean toolchain into the
  per-user cache; run it once.
- `cargo anneal skill list` shows the bundled guides.
- The book's examples target 0.2.0-alpha.16; check `--help` when your
  version differs.

## Exercises

1. Why does Anneal pin a toolchain instead of using whatever Lean 4
   you have installed?
2. `cargo anneal setup` succeeded, but `verify` in a different user
   account cannot find the toolchain. What is the most likely cause?
3. What does `--locked` do during `cargo install`, and why does it
   matter for a verifier?
