# Inside a Cargo Package

The standalone request file is honest but low-level. Real Rust lives
in Cargo packages, and `cargo anneal` has a package mode that builds
the request for you: it reads `Cargo.toml`, compiles the crate the
way Cargo would, and verifies the functions you select.

Make a tiny package next to the example files:

```console
mkdir -p pkg/src pkg/proof
```

```{.toml file="pkg/Cargo.toml"}
[package]
name = "demo"
version = "0.1.0"
edition = "2021"

[lib]
path = "src/lib.rs"
```

```{.rust file="pkg/src/lib.rs"}
pub fn zero() -> u64 {
    0
}
```

The specification and proof from chapters 5 and 6 are not tied to the
standalone request — they describe the function, not the build. Copy
them into the package's `proof/` directory and they work unchanged:

```console
cp Spec.lean Proof.lean pkg/proof/
cargo anneal verify --manifest-path pkg/Cargo.toml \
  --proof-dir pkg/proof --select zero
```

`--manifest-path` points at the package, `--proof-dir` at the Lean
files, and `--select zero` names the function to verify — the
package-mode spelling of `roots`. The card is the familiar
`[SCOPED] VERIFIED`, now over crate `demo` at edition 2021.

Notice what did *not* happen: there is no `request.json` anywhere in
`pkg/`, and none was needed. Package mode derives everything the
standalone request spells out by hand — the crate name, the edition,
the library path, the selected roots — from `Cargo.toml` and the
flags you pass. The standalone request remains the right tool when
the build is not a Cargo build at all: a bare `rustc` invocation, a
generated crate, a test harness.

## What package mode adds

With `--manifest-path`, Anneal asks Cargo for the crate's shape and
constructs the compilation itself. It understands Cargo
features — `--features`, `--all-features`, `--no-default-features` —
panic strategy via `--panic`, and overflow checks via
`--overflow-checks`. Overflow checks matter more than they look:
`a + b` verifies differently when the build wraps on overflow than
when it panics, so the flag is part of what is being proved, not a
detail of the build.

It also fails closed on configuration that could
change how the crate compiles: `[profile.*]`, `[patch.*]`,
`.cargo/config.toml` tables outside a small allowlist, and
`rust-toolchain` files in the ancestry are all refused, because a
verifier that cannot see exactly how the code was built cannot vouch
for it.

`cargo anneal init --manifest-path Cargo.toml --proof-dir proof`
scaffolds starter `Spec.lean` and `Proof.lean` inside a package. Be
warned: the package starter is only a skeleton — its spec is vacuous
and its proof has `exact ?_` holes you must fill before `verify`
exits `0`. The `--standalone` init you met in chapter 3 is the one
that passes immediately. If you run the package init anyway, copy
the `Spec.lean` and `Proof.lean` you already understand over the
scaffolding; the shape is the same either way.

## Where this leaves the running example

Everything so far was one function in a hand-written request. The
package mode is the shape real adoption takes: point Anneal at a
crate, select the functions worth proving, keep the Lean files next
to the code they describe. Chapter 10 then widens what a selected
function may contain, at the cost of an experimental profile and a
much longer caveat.

## Scope, again

`--select` can be repeated for several functions, and omitting it
verifies the whole crate — the `CrateTheorem` scope, which demands a
proof for every captured body and prints `[OK]` rather than
`[SCOPED]` when nothing is left unverified. Real crates are far past
what one proof session covers; the skill's `proof-scaling` guide
covers sharding large crates along their call graph so proofs can be
built and cached piece by piece.

## Summary

- `cargo anneal verify --manifest-path <Cargo.toml> --proof-dir
  <dir> --select <fn>` verifies functions inside a Cargo package; the
  request file is generated for you.
- Spec and proof modules describe the function, so the same files
  work in standalone and package modes.
- Package mode supports features and panic/overflow flags, and
  refuses Cargo configuration it cannot account for.
- `init` inside a package scaffolds skeleton files with holes;
  `--standalone` scaffolds a passing example.

## Exercises

1. Why can the same `Spec.lean` and `Proof.lean` serve both the
   standalone request and the package?
2. What does `--select` correspond to in `request.json`?
3. Name two kinds of Cargo configuration package mode refuses, and
   say why a verifier would refuse them.
4. What is the difference between the theorem names `UnitTheorem` and
   `CrateTheorem`, and which scope produces each?
