# The Long View

You have seen the whole loop: program, request, spec, proof, verdict,
receipt. What remains is perspective — what Anneal is likely to become,
and what it is not yet.

## Where the project stands

Anneal is Stage 0 alpha. Its own guidebook says it is "a useful oracle
for program bugginess" but "not yet a trustworthy oracle for program
correctness". The supported subset grows every release — Profile v2
alone added references, raw pointers, slices, `Vec`, `Box`, structs,
and payload enums — and the correspondence proofs that tie the
semantics to a reference model are being extended to cover it. The
project tracks maturity in public issues, and the site promises field
reports as real programs get verified.

Treat today's green checks the way you would treat a very good linter
with a proof-backed core: strong evidence about the functions it
covers, silent about everything it refuses, and always worth reading
the caveat.

A fair comparison sharpens the picture. Mature verification tools —
Kani, Prusti, Verus, Cogent — each bet on a different point in the
space: bounded model checking, deductive verification with more Rust
surface, or refinement from a functional model. Anneal's bet is
narrower and stranger: capture real `rustc` MIR, lower it to a Lean
semantics, and let Lean's kernel be the only judge. That makes the
tool smaller and the trust argument cleaner, at the price of a
subset that will take years to widen.

## What to reach for first

If you take one thing from this book, take the workflow:

1. Write the spec before the proof, from intent — docs, tests,
   callers — not from the code's shape.
2. Keep specs non-vacuous: exact return values, real preconditions,
   termination.
3. Prove the smallest scope that answers your question, and read the
   card's unverified count.
4. Read the receipt's assumptions and caveats like you would read a
   dependency's license.
5. Re-verify on every change; the digests make silent drift visible.

None of this requires believing Anneal is finished. The subset is
small, the profiles are experimental, and the alpha label is honest.
What you can use today is the *discipline* the tool enforces: a spec
written down, a proof checked by a kernel, a receipt that names its
own assumptions. Those habits transfer even if the tool is replaced.

## Where it could go

The trajectory is plain to see. The subset widens release by release.
First-class specification syntax inside Rust is roadmap work, which
would spare authors the separate `Spec.lean` files. Sharding already
splits large crates along call-graph boundaries so proofs scale. And
the trust story — kernel-checked proofs, sandboxed elaboration,
external kernel replay — is the part most likely to matter first,
because it is the part that is already built.

The open question is the same one every verifier faces: specs encode
intent, and intent is the thing compilers cannot check. Anneal's bet
is that making the spec explicit, small, and reviewable moves the
human bottleneck to exactly where it belongs. The proof assistant
handles the part machines are good at; the spec is where people
remain irreplaceable.

## Summary

- Anneal is Stage 0 alpha: useful for bugginess, not yet a
  correctness oracle; the subset widens each release.
- The durable workflow is spec-first, non-vacuous, smallest scope,
  read the assumptions, re-verify always.
- Receipts and digests are the audit trail; treat caveats as part of
  the result.
- The long-term bet is explicit, reviewable specifications — the
  proof machinery is the easy half.

## Exercises

1. A manager asks "can we require Anneal verification for all merges?"
   Using only what this book covered, what would you say about
   Profile v1 and v2 coverage today?
2. Why is "spec-first" harder than "proof-first", and why is it still
   the right order?
3. What would have to be true before you would call a green Anneal
   receipt a correctness guarantee rather than strong evidence?
4. The card prints `STAGE 0 ALPHA` on every run. Why do you think the
   tool insists on saying so?
