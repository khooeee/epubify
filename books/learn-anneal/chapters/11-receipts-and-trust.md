# Receipts and Trust

Everything so far printed a card. Underneath the card is a receipt:
a JSON document, Receipt Schema v3, that records the run in full —
the exact compilation, the digests of every input, the scope, the
sandbox, the axioms, the assumptions, and the timing. This chapter
writes one and reads it, then asks the harder question: why should
you believe any of it?

## Write a receipt

```console
cargo anneal verify --request request.json \
  --receipt-out receipt.json
```

`--receipt-out` writes the canonical JSON atomically beside the human
card. The request currently describes the `unsafe` `load_u32`
example, so this receipt carries the Profile v2 caveats — a good,
demanding specimen.

## Inspect it

```console
cargo anneal inspect receipt.json -q
```

`-q` trims the inspector to the verdict essentials: the status
(`selected_unit_verified`), the `QUALIFIED` assurance note, the crate
and theorem it binds, the specification module, and the
correspondence provenance. Drop `-q` and the same command adds a
six-line assurance profile — taint, scope, containment, replay,
axioms, artifacts — then content digests and per-phase timing.
`cargo anneal inspect` also diffs two receipts (`--diff old.json
new.json`), which is how you check that a spec or proof change did
what you meant and nothing else.

The raw JSON has more: `assumptions`, `audit`, `configuration`,
`correspondence_provenance`, `deferred`, `elaboration_sandbox`,
`sources`, `spec_warnings`, `taint_reasons`, and the sha256 digests
binding request, capture, model, and specification together. If two
runs disagree about what was verified, the digests say which input
changed.

## The promise, precisely

Anneal's guarantee is conditional, and the condition is the whole
point. In the project's own words: *if* the code in the TCB audit log
is correct, its assumptions are valid, and Anneal emits no errors,
*then* your code is sound and satisfies its stated specifications.

Three links make that chain:

1. **Capture** translates `rustc`'s MIR into Lean data without
   semantic interpretation, and records the flags, target, and scope
   so the receipt binds proof to the exact compilation.
2. **Boundary auditing** keeps untrusted Lean honest: proof modules
   may use tactics and libraries freely, but `sorry`, custom axioms,
   `native_decide`, and compiler overrides are rejected, and
   specification modules are held to a declarative syntax allowlist.
3. **The kernel** decides. Every obligation is a Lean theorem; the
   small trusted kernel checks the proof term, and independent kernel
   replays cross-check where the toolchain offers them.

What is *not* proven is just as important. The semantics themselves
— Anneal's model of what MIR *means* — are part of the TCB. They are
grounded against Miri and a pinned `lean-miri` model for Profile v1,
with differential testing against real `rustc`, but Profile v2's
correspondence is still being built. The spec matching human intent
is, famously, a human problem: the tool can prove your function
returns what you wrote, not that you wrote the right thing.

## Reading the audit surface

The receipt's `assumptions` and `deferred` lists are the audit log:
the enumeration of what Anneal implicitly trusts, including itself.
Baseline Stage-0 assumptions cover the sandbox, the pinned
components, and the parts of Rust outside the modeled subset. Each
`--allow-*` relaxation flag — unsandboxed elaboration, `sorry` in
proofs, unpinned Lean, unmodeled unstable features — adds a named
`taint_reason` and switches the verdict to `tainted_*`. The honest
reading habit: before trusting a green card, read the caveat line,
the `Axioms` line, and the `Assumptions` count, and ask whether each
one is acceptable for your use.

## Summary

- `--receipt-out` writes Receipt Schema v3 JSON; `cargo anneal
  inspect` summarizes it and can diff two receipts.
- The guarantee is conditional: correct TCB + valid assumptions + no
  errors ⇒ soundness for the stated specs.
- Trust lives in capture fidelity, boundary auditing, and the Lean
  kernel; tactics and proof libraries need not be trusted.
- The audit log — assumptions, deferred checks, taint reasons — is
  what a human reviews; the caveat line on the card is its summary.

## Exercises

1. What three things must hold for Anneal's correctness promise to
   apply?
2. Why can proof tactics and libraries be wrong without making a
   verified result unsound?
3. What does an `--allow-*` flag do to `taint_reasons` and the
   verdict?
4. A receipt says `correspondence_provenance: inapplicable`. What
   does that mean for how much the Profile v2 result is grounded?
