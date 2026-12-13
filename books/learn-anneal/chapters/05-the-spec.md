# The Specification

The specification is where intent lives. The Rust code says what the
program does; `Spec.lean` says what it is supposed to do, in a form
the proof can be checked against. This chapter writes the whole file,
which is short enough to take in at once.

```{.lean file="Spec.lean"}
module
prelude
public import Trusted.MirSemantics

@[expose] public section

namespace Spec

```

The first lines are Lean 4 module syntax. `module` and `prelude`
put the file in Lean's modular mode with a minimal prelude;
`public import Trusted.MirSemantics` brings in Anneal's model of Rust
semantics — the vocabulary every specification is written in.
`@[expose] public section` makes the definitions visible to the proof
module. You do not need to understand the module system to write
specs; copy the header and change the namespace if you like.

```{.lean .append file="Spec.lean"}
open Trusted.MirAst Trusted.MirSemantics

def expectedReturn : TerminalOut :=
  .returned ⟨.scalar ⟨.i64, false, BitVec.ofNat 128 0⟩, ⟨[]⟩⟩

noncomputable def returnsZero (program : Program) : Prop :=
  let entry := entryProgForBody program 0
  let call : Query := { args := [] }
```

`expectedReturn` is the exact return value, spelled in Anneal's
semantic vocabulary. `.returned` is the outcome kind; inside it sits
a scalar of 64 bits, unsigned, holding the bit-vector zero. Note that
`u64` in Rust maps to `.i64` here: the model tracks width and
signedness separately, and unsigned 64-bit is `i64` with the sign
flag false. It looks odd the first time and then becomes routine.

`returnsZero` is the real contract, a `Prop` — a proposition the
proof must establish. `entryProgForBody program 0` picks the entry
point, body zero of the captured program, which capture orders
deterministically, and the `Query` says the call has no arguments.

```{.lean .append file="Spec.lean"}
  SatisfiesPost entry call
    (fun outcome => outcome = expectedReturn) ∧
    (¬ Diverges entry call) ∧ Behavior entry call expectedReturn

noncomputable def specs : Specs :=
  ⟨fun _ _ => True, returnsZero⟩

```

```{.lean .append file="Spec.lean"}
end Spec

end
```

Three pieces make up the contract, joined by `∧`. `SatisfiesPost`
says that when the function returns, the outcome equals
`expectedReturn`. `¬ Diverges` says the function does not loop
forever. `Behavior` ties the two together: the program actually
exhibits that behavior on the given call.

`specs` is the pair the verifier binds: a safety component and a
property component. Here the safety part is `fun _ _ => True` — no
caller obligations, which is right for a safe function that cannot
fail — and the property is `returnsZero`. The `⟨a, b⟩` notation just
packs the two fields of `Specs`. Keep the safety half honest too: a
precondition that is too weak makes the spec apply to calls that
cannot work, and a safety half of `False` makes the whole spec
vacuous — chapter 7's failure shows exactly that. For a function
with real inputs, the safety half stops being `True` and starts
saying what callers owe; chapter 10 shows one.

## The vacuity trap

A specification can be true and still say nothing. `property :=
fun _ => True` is satisfied by every program, including a broken one,
and the proof goes through happily. This is the spec author's version
of reward hacking, and the bundled `spec-authoring` skill devotes
itself to avoiding it. The habit to build: state the property you
actually want callers to rely on — exact return values, bounds,
termination — and make the safety half name the inputs callers must
supply. `False` in the safety half is the extreme case: it admits
zero callers, so the proof is vacuous.

## Check it still passes

```console
cargo anneal verify --request request.json
```

## Summary

- `Spec.lean` states intended behavior in Lean, over Anneal's MIR
  semantics vocabulary.
- `expectedReturn` spells the exact result; `returnsZero` joins
  postcondition, termination, and behavior; `specs` packs them for
  the verifier.
- The safety half of `specs` holds caller preconditions; `True` means
  none, `False` means vacuous.
- A spec that says `True` proves nothing; write the property callers
  rely on.

## Exercises

1. Why does `returnsZero` need all three conjuncts — postcondition,
   non-divergence, and behavior — rather than just the first?
2. `u64` is written `.i64` with `signed := false` in the spec. What
   does that pairing represent?
3. What goes wrong if `specs`' safety component is `False`?
4. A teammate proposes `property := fun _ => True` "to get a green
   build". What is wrong with that, and what should they write
   instead?
