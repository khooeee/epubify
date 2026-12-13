# When It Fails

A verifier you cannot make fail is worthless, so the most important
chapter is the one where the proof does not go through. Break the
program on purpose and watch what Anneal says.

Change `lib.rs` so `zero()` returns `1` instead of `0`:

```{.rust file="lib.rs"}
pub fn zero() -> u64 {
    1
}
```

```{.console .error}
cargo anneal verify --request request.json
```

The command exits `1`, and the card reads `[FAIL] VERIFICATION
FAILED`. The `proof_failed` phase and the Lean diagnostics below it
are the interesting part:

- The first diagnostic is a type mismatch at the `rfl` in
  `Proof.lean`: `execProg ... = Spec.expectedReturn` no longer holds
  by computation, because the program now returns `1` while
  `expectedReturn` still says `0`.
- The second shows the definitional inequality directly: the actual
  returned value `... bits := ... 1` is "not definitionally equal to"
  `Spec.expectedReturn`.
- The `Hint` line is the tool being helpful: check that the Rust body
  satisfies `Spec` and that indices and types in `Proof.lean` match
  `Captured.program`.

Two things are worth noticing. First, the failure is in the *proof*,
not the specification: the spec still says "return zero", the program
no longer does, and the proof cannot bridge the gap. Second, the
error is a Lean type error, which means the kernel refused the proof —
the guarantee held. A verifier that said "verified" here would be the
real bug.

## The other direction

The mirror image is worth a moment. If the *spec* is wrong — say it
expects `1` while the program honestly returns `0` — the same
`proof_failed` appears, because the proof can no longer derive the
stated property. And if the spec is weakened toward `True`, whatever
proof still goes through is proving less and less: the receipt would
say "verified" about a program it learned little about. That is why
chapter 5 warned about vacuous specs.

The lesson generalizes: `proof_failed` almost always means one of
three things — the program is wrong, the spec is wrong, or the proof
script needs more work. The diagnostics tell you which by showing
where Lean got stuck. When in doubt, `cargo anneal skill` prints the
guides; `proof-scaling` is the one for proofs that stall.

## Restore and confirm

```{.rust file="lib.rs"}
pub fn zero() -> u64 {
    0
}
```

```console
cargo anneal verify --request request.json
```

Green again. The card is identical to chapter 3's — same digests,
same axiom set — because nothing about the verified claim changed.

## Reading a failure quickly

The phases, from the `verify` docs and observed runs:

- `unsupported`: the request itself was malformed, or capture refused
  a construct outside the supported subset. Fix the request or the
  Rust.
- `compiler_failed`: `rustc` rejected the source. Fix the Rust first;
  nothing downstream ran.
- `tool_failed`: setup, capture, sandbox, or artifact handling broke.
  This is about Anneal, not your code.
- `proof_failed`: elaboration or kernel replay rejected the proof.
  This is the everyday failure — your spec, proof, or program needs
  attention.

Exit code `1` covers all four; the phase name in the card is what
disambiguates. Exit `2` is operational — bad flags, missing files —
and produces no receipt at all.

## Summary

- Changing `0` to `1` turns the card `[FAIL]` with a Lean type
  mismatch; exit code `1`.
- `proof_failed` means the kernel rejected the proof — program, spec,
  or proof script is at fault.
- `unsupported`, `compiler_failed`, `tool_failed`, and `proof_failed`
  name the phase; exit `2` means the run never got that far.
- A verifier that cannot fail proves nothing; this one fails loudly
  and specifically.

## Exercises

1. In the broken run, was the specification or the proof at fault?
   How can you tell?
2. What are the four failure phases, and which one points at your
   Rust code versus your Lean files?
3. Why does the card still print `Containment: linux_bwrap` on a
   `[FAIL]` run?
4. Suppose `verify` exits `2`. Should you debug `Proof.lean`? Why or
   why not?
