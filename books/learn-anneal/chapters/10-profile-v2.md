# Profile v2: Pointers and Unsafe

Chapter 8 ended at the frontier: Profile v1 refuses anything with a
reference or a pointer. Profile v2 is the experimental expansion that
crosses it — borrowed references, raw pointers, slices, `Vec`, `Box`,
structs, and enums with payloads. It is explicitly experimental: the
receipt adds a long caveat, and the correspondence proofs that anchor
Profile v1 to a reference semantics do not yet cover it.

The example is the reason the profile exists: an `unsafe` function
that dereferences a raw pointer.

```{.rust file="lib.rs"}
pub unsafe fn load_u32(p: *const u32) -> u32 {
    unsafe { *p }
}
```

Reading `*p` is safe Rust's nightmare: if `p` is null, misaligned,
out of bounds, or points at uninitialized bytes, the behavior is
undefined. The whole point of a specification here is to state exactly
when the dereference is legal — and then prove the function does what
it says under those conditions.

## The request, again

Only two fields change from the `scalar` request: the crate name and
the selected root.

```console
sed -i 's/"scalar"/"profile_v2"/' request.json
sed -i 's/"zero"/"load_u32"/' request.json
```

## The safety spec

Profile v2 specifications have a new shape, `SpecsV2`: a `safety`
function giving caller preconditions per function, and a `property`
giving the postcondition. Here is the whole `Spec.lean`, in pieces.

```{.lean file="Spec.lean"}
module
prelude
public import Trusted.MirSemantics

@[expose] public section

namespace Spec

```

```{.lean .append file="Spec.lean"}
open Trusted.MirAst Trusted.MirSemantics

def loadU32Identity : String := "rust-path-v1::load_u32"

def loadU32Safety (q : Query) : Prop :=
  match q.args with
  | [.ptr pv] =>
    match pv.allocId with
```

`loadU32Safety` is the caller's contract, written in the semantics'
own vocabulary. The argument must be a pointer (`.ptr`) that names a
real allocation (`pv.allocId`), and that allocation must be live,
hold the pointer's offset in bounds for a four-byte read, be aligned
to the `u32`'s two-byte requirement, and have all four bytes
initialized. Each clause maps to one way a raw-pointer dereference
can go wrong.

```{.lean .append file="Spec.lean"}
    | none => False
    | some aid =>
      ∃ a : Allocation,
        findAllocation aid q.callerMem.allocations = some a ∧
        a.live = true ∧
        isInBounds a pv.offsetBytes.toNat 4 = true ∧
        isAligned a pv.offsetBytes.toNat 2 = true ∧
        isSliceAllInit
```

```{.lean .append file="Spec.lean"}
          ((a.bytes.drop pv.offsetBytes.toNat).take 4) = true
  | _ => False

def safetyPre (identity : String) (q : Query) : Prop :=
  if identity = loadU32Identity then loadU32Safety q else False

def loadU32Post (p : Program) : Prop :=
  match Trusted.MirSemantics.getElem? p.bodies 0 with
```

`safetyPre` dispatches on the function's identity string, the way a
match on names works for a one-function crate. `loadU32Post` is the
postcondition: for every query whose arguments are valid
(`ValidEntryArgsV2`) *and* satisfy the safety precondition, the
function must return — via `BehaviorV2` — exactly the value the
pointer's bytes decode to.

```{.lean .append file="Spec.lean"}
  | none => False
  | some body =>
    ∀ (q : Query),
      ValidEntryArgsV2 body q →
      loadU32Safety q →
      match q.args with
      | [.ptr pv] =>
        match pv.allocId with
```

```{.lean .append file="Spec.lean"}
        | none => False
        | some aid =>
          ∃ v : Val,
            loadIndirectV2 (entryMemoryWithCaller q.callerMem)
              (.int .i32 false)
              ⟨aid, pv.offsetBytes.toNat⟩ = .ok (some v) ∧
            BehaviorV2 (entryProgForBody p 0) q
              (TerminalOut.returned ⟨v, q.callerMem⟩)
```

Read the postcondition as a sentence: *if the caller hands us a
valid pointer that satisfies the safety contract, then the value we
return is the value a modeled memory load produces at that address,
and the program's behavior really is that return.* The memory model
— `entryMemoryWithCaller`, `loadIndirectV2` — is doing the work a C
programmer would do by hand.

```{.lean .append file="Spec.lean"}
      | _ => False

def specs : SpecsV2 := ⟨safetyPre, loadU32Post⟩

end Spec

end
```

## The proof

`Proof.lean` for this example is 226 lines, and almost all of it is
bookkeeping: unfolding the memory model, checking byte order and
alignment arithmetic, and replaying the two MIR steps — the load and
the return — through the Profile v2 semantics. The `verify` theorem
at the end has the same shape as the scalar one, but its correctness
argument is a private lemma, `loadU32_correct`, that discharges the
postcondition for every valid, safe query.

The proof file is written below without being shown — it is setup,
not argument. The spec above is the part worth reading, because the
spec is what a human reviews.

```{.lean .hide file="Proof.lean"}
module
prelude
import Init.Data.BitVec.Lemmas
import Init.Data.Nat.Lemmas
import Init.Data.List.Lemmas
import Spec
public import Expected
import Anneal.MirWp.V2ReturnMem
import Anneal.MirWp.V2StepShield

namespace Proof

open Trusted.MirAst Trusted.MirSemantics Anneal.MirWp

private theorem ite_bool_false {α : Type u} {b : Bool} {t f : α}
    (h : b = false) : (if b = true then t else f) = f := by
  rw [h]
  rfl

private theorem nat_max_zero (n : Nat) : Nat.max n 0 = n := by
  change (if n ≤ 0 then 0 else n) = n
  cases n with
  | zero => rfl
  | succ k =>
    have hGt : ¬ (k + 1 ≤ 0) := fun h => nomatch h
    change (if k + 1 ≤ 0 then 0 else k + 1) = k + 1
    exact if_neg hGt

private theorem loadU32_ok (cm : CallerMemory) (pv : PtrVal) (aid : AllocId)
    (a : Allocation)
    (hFind : findAllocation aid cm.allocations = some a)
    (hLive : a.live = true)
    (hBounds : isInBounds a pv.offsetBytes.toNat 4 = true)
    (hAlign : isAligned a pv.offsetBytes.toNat 2 = true)
    (hInit : isSliceAllInit ((a.bytes.drop pv.offsetBytes.toNat).take 4) = true) :
    ∃ sv : ScalarVal,
      loadIndirectV2 (entryMemoryWithCaller cm) (.int .i32 false)
        ⟨aid, pv.offsetBytes.toNat⟩ = .ok (some (.scalar sv)) ∧
      checkValV2 (.scalar sv) (.int .i32 false) = true := by
  unfold loadIndirectV2
  rw [show layoutOfTyV2 (.int .i32 false) = some ⟨4, 2⟩ from rfl]
  dsimp only
  have hRead : readBytes (entryMemoryWithCaller cm) ⟨aid, pv.offsetBytes.toNat⟩ 4 2 =
      .ok ((a.bytes.drop pv.offsetBytes.toNat).take 4) :=
    readBytes_ok_of_alloc (m := entryMemoryWithCaller cm) hFind hLive hBounds hAlign
  rw [hRead]
  have hLe : pv.offsetBytes.toNat + 4 ≤ a.bytes.length := by
    unfold isInBounds at hBounds
    exact Nat.le_of_ble_eq_true hBounds
  have hTakeLen := list_drop_take_four_len pv.offsetBytes.toNat a.bytes hLe
  match isSliceAllInit_take_four _ hTakeLen hInit with
  | ⟨b0, b1, b2, b3, p0, p1, p2, p3, hEq⟩ =>
    rw [hEq]
    have hTrunc := truncateBits_i32_of_lt (decodeUInt_little_four_lt b0 b1 b2 b3)
    have hBne :
        (truncateBits IntWidth.i32
            (BitVec.ofNat 128 (decodeUInt TargetEndian.little [b0, b1, b2, b3])) !=
          BitVec.ofNat 128 (decodeUInt TargetEndian.little [b0, b1, b2, b3])) = false := by
      rw [hTrunc]
      exact bne_self_eq_false _
    have hDec : decodeValV2 profileV2TargetEndian (.int .i32 false)
        [.init b0 p0, .init b1 p1, .init b2 p2, .init b3 p3] =
        .ok (some (.scalar ⟨.i32, false,
          truncateBits .i32
            (BitVec.ofNat 128 (decodeUInt TargetEndian.little [b0, b1, b2, b3]))⟩)) := by
      change (match (if (truncateBits .i32
            (BitVec.ofNat 128 (decodeUInt TargetEndian.little [b0, b1, b2, b3])) !=
            BitVec.ofNat 128 (decodeUInt TargetEndian.little [b0, b1, b2, b3])) then
            Except.error FaultKind.unsupported
          else
            Except.ok (Val.scalar ⟨.i32, false,
              truncateBits .i32
                (BitVec.ofNat 128 (decodeUInt TargetEndian.little [b0, b1, b2, b3]))⟩)) with
        | Except.ok v => Except.ok (some v)
        | Except.error k => Except.error k) = _
      rw [ite_bool_false hBne]
    refine ⟨_, hDec, ?_⟩
    unfold checkValV2 checkVal Val.ty?
    dsimp only
    rw [hTrunc]
    have hEq :
        (truncateBits .i32
            (BitVec.ofNat 128 (decodeUInt TargetEndian.little [b0, b1, b2, b3])) ==
          BitVec.ofNat 128 (decodeUInt TargetEndian.little [b0, b1, b2, b3])) = true := by
      rw [hTrunc]; exact beq_self_eq_true _
    change (match (if (truncateBits .i32
          (BitVec.ofNat 128 (decodeUInt TargetEndian.little [b0, b1, b2, b3])) ==
          BitVec.ofNat 128 (decodeUInt TargetEndian.little [b0, b1, b2, b3])) then
          some (MirTy.int .i32 false) else none) with
      | some vTy => MirTy.beq vTy (.int .i32 false)
      | none => false) = true
    rw [hEq]; rfl

private theorem loadU32_correct (q : Query)
    (hValid : ValidEntryArgsV2 Captured.body_0 q)
    (hSafe : Spec.loadU32Safety q) :
    WellFormedV2 (entryProgForBody Captured.program 0) q ∧
    match q.args with
    | [.ptr pv] =>
      match pv.allocId with
      | none => False
      | some aid =>
        ∃ v : Val,
          loadIndirectV2 (entryMemoryWithCaller q.callerMem) (.int .i32 false)
            ⟨aid, pv.offsetBytes.toNat⟩ = .ok (some v) ∧
          BehaviorV2 (entryProgForBody Captured.program 0) q
            (TerminalOut.returned ⟨v, q.callerMem⟩)
    | _ => False := by
  have hCallerValid := hValid.1
  have hArgsMatch := hValid.2.1
  have hRefs := hValid.2.2.1
  have hDisj := hValid.2.2.2
  cases q with
  | mk args cm =>
    dsimp only at hCallerValid hArgsMatch hRefs hDisj
    unfold Spec.loadU32Safety at hSafe
    dsimp only at hSafe
    cases args with
    | nil => exact False.elim hSafe
    | cons a0 rest =>
      cases rest with
      | cons _ _ => cases a0 <;> (change False at hSafe; exact False.elim hSafe)
      | nil =>
        cases a0 with
        | scalar _ | slicePtr _ _ | vec _ _ _ | boxPtr _ _ | rangeTo _
        | rangeFrom _ | range _ _
        | optionVal _ | bool _ | char _ | ordering _ | unit | enumVal _ _
        | tuple _ | array _ | bytes _ | adtVal _ _ => exact False.elim hSafe
        | ptr pv =>
          dsimp only at hSafe
          cases hAid : pv.allocId with
          | none => rw [hAid] at hSafe; exact False.elim hSafe
          | some aid =>
            rw [hAid] at hSafe
            dsimp only at hSafe
            match hSafe with
            | ⟨a, hFind, hLive, hBounds, hAlign, hInit⟩ =>
              match loadU32_ok cm pv aid a hFind hLive hBounds hAlign hInit with
              | ⟨sv, hLoad, hVWf⟩ =>
                have hEntryEq0 :
                    entryMemoryForArgsV2 cm
                      ((Captured.body_0.locals.drop 1).take Captured.body_0.argumentCount)
                      [.ptr pv] = entryMemoryWithCaller cm := by
                  apply entryMemoryForArgsV2_eq_entryMemoryWithCaller
                  dsimp only [maxValPtrAllocIdList, maxValPtrAllocId]
                  rw [hAid]
                  dsimp only [Option.getD]
                  have hMax0 : Nat.max aid 0 = aid := nat_max_zero aid
                  rw [hMax0]
                  exact entryMemoryWithCaller_nextAllocId_ge_succ hFind
                have hStep0 :
                    initStateV2 (entryProgForBody Captured.program 0) ⟨[.ptr pv], cm⟩ =
                      .ok (stateV2
                        (frameV2 0 0 0 [.immediate none, .immediate (some (.ptr pv))])
                        cm (entryMemoryWithCaller cm)) := by
                  rw [← hEntryEq0]
                  exact initStateV2_ok_of (p := entryProgForBody Captured.program 0)
                    (q := ⟨[.ptr pv], cm⟩) (body := Captured.body_0)
                    rfl rfl hCallerValid rfl rfl rfl rfl rfl rfl rfl rfl
                    hArgsMatch hRefs hDisj
                have hReadP : readPlaceV2 Captured.body_0.locals
                    [.immediate none, .immediate (some (.ptr pv))]
                    (entryMemoryWithCaller cm) false ⟨1, [.deref]⟩ =
                    .ok (.int .i32 false, some (.scalar sv),
                      [.immediate none, .immediate (some (.ptr pv))],
                      entryMemoryWithCaller cm) := by
                  unfold readPlaceV2
                  change (match pv.allocId with
                    | none => _
                    | some aid =>
                      match loadIndirectV2 (entryMemoryWithCaller cm)
                          (MirTy.int IntWidth.i32 false) ⟨aid, pv.offsetBytes.toNat⟩ with
                      | Except.error k => Except.error k
                      | Except.ok optVal =>
                        Except.ok (MirTy.int IntWidth.i32 false, optVal,
                          [LocalSlot.immediate none, LocalSlot.immediate (some (Val.ptr pv))],
                          entryMemoryWithCaller cm)) = _
                  rw [hAid]
                  dsimp only
                  rw [hLoad]
                have hStep1 : evalStepV2 (entryProgForBody Captured.program 0)
                    (stateV2
                      (frameV2 0 0 0 [.immediate none, .immediate (some (.ptr pv))])
                      cm (entryMemoryWithCaller cm)) =
                    .step (stateV2
                      (frameV2 0 0 1
                        [.immediate (some (Val.scalar sv)), .immediate (some (.ptr pv))])
                      cm (entryMemoryWithCaller cm)) := by
                  refine evalStepV2_assign_local rfl rfl rfl rfl ?_
                    (writePlaceDestV2_immediate_ok
                      (locals := [.immediate none, .immediate (some (.ptr pv))]) hVWf rfl rfl)
                  unfold evalRvalueV2 evalOperandToSlotV2
                  dsimp only
                  rw [hReadP]; rfl
                have hStep2 : evalStepV2 (entryProgForBody Captured.program 0)
                    (stateV2
                      (frameV2 0 0 1
                        [.immediate (some (Val.scalar sv)), .immediate (some (.ptr pv))])
                      cm (entryMemoryWithCaller cm)) =
                    .done (.returned ⟨.scalar sv, cm⟩) := by
                  change StepResult.done
                    (TerminalOut.returned
                      ⟨.scalar sv,
                        extractReturnMemoryV2 cm (entryMemoryWithCaller cm) _⟩) = _
                  rw [extractReturnMemoryV2_entry_eq _ hCallerValid]
                have hRes := wellFormed_and_behaviorV2_of_runsV2 hStep0
                  (runsV2_step hStep1 (runsV2_done hStep2 rfl))
                refine ⟨hRes.1, ?_⟩
                dsimp only
                rw [hAid]
                exact ⟨.scalar sv, hLoad, hRes.2⟩

public theorem verify : Expected.claim := by
  refine ⟨rfl, rfl, rfl, rfl, rfl, rfl, ?_, ?_⟩
  · intro defId body hFound
    cases defId with
    | zero =>
      have hEq : Captured.body_0 = body := Option.some.inj hFound
      subst hEq
      refine ⟨hFound, rfl, fun q hValid hSafe => ?_⟩
      exact (loadU32_correct q hValid (hSafe rfl)).1
    | succ _ => cases hFound
  · intro q hValid hSafe
    exact (loadU32_correct q hValid hSafe).2

end Proof
```

## Run it

```console
cargo anneal verify --request request.json
```

`[SCOPED] VERIFIED` again, now as `UnitTheoremV2`, with a much longer
caveat: caller memory is modeled, but there is no pointer aliasing
model, raw-pointer arguments are assumed to carry valid provenance,
`Vec`/`Box` allocation is assumed never to fail, and reference
arguments — including those of `unsafe` functions — are assumed
non-null, aligned, in bounds, initialized, and disjoint. The axioms
line grows to match: 3,568 replayed kernel declarations for this
proof versus 1,812 for `zero()`.

The caveat is the honest part. "Verified" here means: *if* the caller
upholds `loadU32Safety` and the listed assumptions hold, the function
returns the pointed-to value. It says nothing about callers that pass
a wild pointer — that obligation lives in `safety`, where a reviewer
can see it.

## Summary

- Profile v2 extends the subset to references, raw pointers, slices,
  `Vec`, `Box`, structs, and payload enums — still experimental.
- `unsafe fn load_u32(p: *const u32)` is verified under `SpecsV2`:
  `safety` states when the dereference is legal, `property` states
  what it returns.
- The spec's clauses — live, in bounds, aligned, initialized — map
  one-to-one onto the ways a raw-pointer read can be undefined.
- The receipt's caveat grows to spell out every assumption, including
  that raw-pointer provenance and allocation failure are assumed, not
  proven.

## Exercises

1. Why does the spec need both `ValidEntryArgsV2` and
   `loadU32Safety` in the postcondition — what does each exclude?
2. The safety spec requires the four bytes at the pointer to be
   initialized. What Rust-level bug does that clause rule out?
3. What does the receipt *not* tell you about a caller that passes a
   dangling pointer to `load_u32`?
4. Why is the Profile v2 caveat so much longer than Profile v1's, and
   what does that suggest about how much to trust it today?
