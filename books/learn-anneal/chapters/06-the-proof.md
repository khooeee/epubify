# The Proof

The last file is `Proof.lean`, and it is the one that does the work.
Where `Spec.lean` says what must be true, this file argues that it is.
The whole proof for `zero()` fits in one screen, which is the point of
the example: the machinery looks intimidating, the actual argument is
tiny.

```{.lean file="Proof.lean"}
module
prelude
public import Expected
import Anneal.MirWp

namespace Proof

open Trusted.MirAst Trusted.MirSemantics Anneal.MirWp
```

The header mirrors the spec's, with one telling difference:
`public import Expected` instead of `Trusted.MirSemantics`. `Expected`
is a module Anneal generates for each run; it packages the captured
program, the specs, and the exact theorem shape `verify` must prove.
`Anneal.MirWp` is a bundled proof library — weakest-precondition
machinery for MIR — that proofs may import but specifications may
not.

```{.lean .append file="Proof.lean"}

theorem execution :
    execProg (entryProgForBody Captured.program 0) 2
      { args := [] }
      (fun outcome => outcome = Spec.expectedReturn) := rfl

theorem totalCorrectness :
    Spec.returnsZero Captured.program := by
```

`execution` is the computational heart. `execProg` runs the captured
program in the semantics for up to two steps, starting at body zero
with no arguments, and the claim is that the outcome satisfies
`Spec.expectedReturn`. The proof is `rfl` — definitional equality —
because the program really is that small: the semantics evaluates
`0` and the expected value *is* `0`, so the equation holds by
computation alone. For bigger functions this step becomes real work;
chapter 10's proof is hundreds of lines for one pointer load.

```{.lean .append file="Proof.lean"}
  have ⟨post, terminates, out, returned, result⟩ :=
    wellFormed_and_spec_of_wp
      (entryProgForBody Captured.program 0)
      { args := [] } 2
      (fun outcome => outcome = Spec.expectedReturn)
      (wpProg_of_execProg execution)
  exact ⟨post, terminates, result ▸ returned⟩

```

`totalCorrectness` lifts the raw execution fact into the spec's
`Prop`. `wellFormed_and_spec_of_wp` is the bridge from weakest
precondition to spec: given the execution and the wp fact derived
from it, it hands back the components of `returnsZero` — the post,
the termination proof, and the behavior witness — which `exact`
reassembles.

```{.lean .append file="Proof.lean"}
public theorem verify : Expected.claim := by
  refine ⟨rfl, rfl, rfl, rfl, rfl, rfl, ?_, totalCorrectness⟩
  intro id body found
  cases id with
  | zero =>
      have same : Captured.program.bodies[0] = body :=
        Option.some.inj found
      subst body
```

The `verify` theorem enumerates the function identities the request
selected. For `zero` it recovers the captured body, then checks the
call shape: with no arguments, only the `nil` case survives, and
`totalCorrectness` closes it. The `succ` branch proves no other
function was selected.

```{.lean .append file="Proof.lean"}
      refine ⟨found, rfl, ?_⟩
      intro args valid _
      cases args with
      | nil => exact totalCorrectness.1.1
      | cons _ _ => cases valid
  | succ id => cases found

end Proof
```

`verify` is the theorem the verifier actually asks for:
`Expected.claim`, a structure packing everything the run must
establish. Most fields are `rfl`; the interesting hole is discharged
by `totalCorrectness`. The `cases id` walk enumerates the function
identities the request selected — `zero` here, and the `succ` branch
proves there are no others — and ties each to its captured body. For
a call with no arguments, `cases args` leaves only the `nil` case,
which `totalCorrectness` closes.

## What the kernel saw

None of this is taken on faith. `verify` elaborates the proof and
then replays it through Lean's kernel — the small trusted checker —
along with independent kernel replays where the toolchain provides
them, and checks the proof module's imports against the allowlist
while it is at it. The card's `Axioms` line is the receipt for that: `[propext]`
and `0 sorry` means the proof rests on Lean's standard propext axiom
and contains no admitted holes. `sorry` would let a proof "succeed"
with a gap; the auditor rejects it in proof modules and counts any
that slip through.

## Check it still passes

```console
cargo anneal verify --request request.json
```

## Summary

- `Proof.lean` argues that the captured program satisfies
  `Spec.specs`; `verify : Expected.claim` is the entry theorem.
- `execution` computes the run in the MIR semantics; `rfl` suffices
  for `zero()`.
- `totalCorrectness` packages the execution into the spec's `Prop`;
  `verify` enumerates the selected functions and discharges the claim.
- The kernel, not the tactics, decides correctness; `0 sorry` on the
  card means no gaps.

## Exercises

1. Why can `execution` be proved by `rfl` for `zero()` but not for a
   function with a loop?
2. What is the difference between the `specification` role and the
   `proof` role, and why may only one import `Anneal.*` libraries?
3. What would `sorry` in `Proof.lean` do to the `Axioms`/`sorry`
   count on the verdict card — and would `verify` still exit zero?
4. The `verify` theorem ends with `cases id`. What is it enumerating,
   and what does the `succ` branch prove?
