# The Edge of the Subset

Every verifier has a frontier, and in alpha software the frontier is
close. Anneal does not attempt all of Rust; capture compiles your
crate and then checks every construct against a supported profile,
refusing anything it cannot model exactly rather than guessing. This
chapter pushes against that edge twice: once with a type it refuses,
and once with a scope it only partly covers.

## A type it refuses

Try a function over floats, and point the request's `roots` at it:

```console
sed -i 's/"zero"/"half"/' request.json
```

```{.rust file="lib.rs"}
pub fn half(x: f64) -> f64 {
    x / 2.0
}
```

```{.console .error}
cargo anneal verify --request request.json
```

`unsupported` in the `capture` phase, exit `1`. The diagnostic is
specific: `` `half`: unsupported type: f64 ``. The hint spells out
what Profile v2 does admit — scalars, fieldless local enums, tuples,
fixed arrays, admitted crate-local structs, `Range` types, `&str`,
and single-level references and raw pointers to a few pointee kinds —
and notes that floats are not among them. Chapter 10 meets the profile
that does handle pointers.

The refusal is the design working. A verifier that approximated `f64`
semantics — NaN, signed zero, rounding — could prove things about a
program that is not the one you shipped. Fail-closed means: either it
is modeled exactly, or it is refused.

When you hit a refusal, the diagnostic is the starting point, not
the verdict. It names the construct and the profile; the profile
card in the toolchain docs says which constructs each profile models
and which it leaves out. Refactoring the function to fit the subset
is often the right move anyway — simpler code verifies more easily —
but the refusal itself is information: it marks exactly where the
proof's guarantees would have to come from somewhere else.

## A scope it only partly covers

Put `zero()` back, point the request at it again, and add a second
function beside it:

```console
sed -i 's/"half"/"zero"/' request.json
```

```{.rust file="lib.rs"}
pub fn zero() -> u64 {
    0
}

pub fn one() -> u64 {
    1
}
```

```console
cargo anneal verify --request request.json
```

The card still says `VERIFIED`, but read the first line closely:
`1/2 required crate bodies; 1 required items UNVERIFIED`. The proof
covered `zero`; `one` was captured but not proven. Selected-unit
scope is a scalpel, not a net: it verifies exactly the roots you
name, and the card tells you how much of the crate that was.

To cover `one` too, the spec and proof would need to grow a second
case — the `cases id` walk in `Proof.lean` already shows where. Whole
crates use `"kind": "crate"` scope instead, which changes the theorem
from `UnitTheorem` to `CrateTheorem` and demands proofs for every
captured body; chapter 9 returns to scope in the Cargo setting.

## Restore the example

```{.rust file="lib.rs"}
pub fn zero() -> u64 {
    0
}
```

```console
cargo anneal verify --request request.json
```

## What "supported" means

The alpha guide keeps two tables, one per MIR profile, listing
supported and refused constructs in detail. The short version for
Profile v1: plain integers, `bool`, `char`, unit, simple fieldless
enums, basic arithmetic and comparisons, and calls between
crate-local functions. No references, pointers, floats, structs with
fields, or panicking paths. Profile v2, the subject of chapter 10,
widens this to references, raw pointers, slices, `Vec`,
`Box`, structs, and enums with payloads — still a subset, still
fail-closed.

When capture refuses, the diagnostic names the construct. That is
deliberate: the frontier is meant to be legible.

## Summary

- Capture refuses what it cannot model exactly — `f64` fails with
  `unsupported type: f64`, exit `1`.
- Fail-closed is a feature: approximate semantics would prove things
  about a program you did not ship.
- `selected_unit` scope verifies only the named roots; the card
  reports `1/2 required crate bodies` when the rest is unverified.
- Profile v1 covers a small scalar subset; Profile v2 widens it to
  references, pointers, slices, `Vec`, `Box`, and data enums.

## Exercises

1. Why does Anneal refuse `f64` rather than approximate floating-point
   semantics?
2. The card said `1/2 required crate bodies; 1 required items
   UNVERIFIED`. What does "required" mean here — which bodies had to
   be verified for the run to pass?
3. What would `"kind": "crate"` change about the theorem name and the
   proof obligation?
4. A capture diagnostic says `` unsupported type: f64 ``. Name two
   ways to make the function verifiable today.
