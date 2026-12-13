# Your First Proof

Time to verify something. The smallest honest example is a function
that does almost nothing: return zero. It is trivial enough that the
proof is short, and it is real enough to exercise every part of the
pipeline — capture, specification, proof, and receipt — before any
of the files get interesting.

`cargo anneal init --standalone` writes the whole example for you:
four files in the current directory.

```console
cargo anneal init --standalone
```

It is the same scaffolding the docs walk through, minus the license
headers — `lib.rs`, the Rust; `request.json`, the cover sheet;
`Spec.lean`, the contract; `Proof.lean`, the argument. Read them in
that order and the whole pipeline makes sense.

The `standalone` variant is self-contained: it does not need a Cargo
package, a workspace, or any dependencies. It exists so you can test
the tool before deciding how to fit it into a real project, and so
the book's running example stays four readable files.

## Run it

```console
cargo anneal verify --request request.json
```

The first run takes a little while: capture compiles the Rust source,
then Lean elaborates and checks the proof. Later runs on unchanged
files are faster because compiled pieces are cached. When it finishes
you get a verdict card:

- `[SCOPED]` means the run verified only the functions named in the
  request, not the whole crate. `[OK]` is reserved for an untainted,
  whole-crate success.
- `VERIFIED` is the verdict; `STAGE 0 ALPHA` is the maturity warning
  printed on every run today.
- `CAVEAT` names the assumptions the result rests on. For Profile v1
  the caveat is that the pointer-free scalar MIR semantics are
  experimental.
- `Subject` shows the crate, edition, and target that were compiled.
- `Selected` lists the bodies that were proven.
- `Spec Bound` is a digest of the specification module the proof was
  checked against.
- `Theorem` names the Lean theorem that was checked: here,
  `Proof.verify`, an instance of `UnitTheorem`.
- `Containment` records the sandbox Lean elaboration ran inside.
- `Axioms` lists the logical axioms the proof depends on; `propext`
  alone is the expected minimal set, with zero `sorry`s.
- `Assumptions` counts the baseline trusted-computing-base assumptions
  every Stage-0 run carries.

Exit code zero means the same thing as the card: verified within the
stated scope.

## What just happened, briefly

Under the hood, `verify` compiled `lib.rs` with a pinned `rustc`,
translated the function's MIR into Lean data, elaborated `Spec.lean`
and `Proof.lean`, and had Lean's kernel check that the proof establishes
the specification for every input the spec admits. The card is the
human-readable summary; chapter 11 shows the full JSON receipt, and
chapters 4 through 6 take the four files apart one at a time.

## Try breaking it

The starter proves that `zero()` returns `0`. Change the body in
`lib.rs` to return `1` and run the same command again. The card turns
into `[FAIL]`, the Lean proof no longer typechecks, and the exit code
becomes `1`. Chapter 7 dissects that failure line by line. For now,
put the `0` back.

## Summary

- `cargo anneal init --standalone` scaffolds a four-file example:
  `lib.rs`, `request.json`, `Spec.lean`, `Proof.lean`.
- `cargo anneal verify --request request.json` compiles the Rust,
  checks the Lean proof, and prints a verdict card.
- `[SCOPED] VERIFIED` means the named functions passed; exit code `0`
  agrees.
- The card's caveat, spec digest, theorem name, axioms, and assumption
  count are the parts to read carefully.

## Exercises

1. What is the difference between `[SCOPED]` and `[OK]` on a verdict
   card?
2. Why does the card print `STAGE 0 ALPHA` even on a pass?
3. If `verify` exits `2`, what kind of problem is it?
4. The starter example proves `zero()` returns `0`. What would the
   card's `Selected` line say if the request named no functions at
   all?
