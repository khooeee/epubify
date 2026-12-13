# Appendix B: Answers {.unnumbered}

## Chapter 1 {.unnumbered}

1. Because a proof assistant gives a precise, machine-checkable
   semantics for "what the program does". English and comments are
   for humans; only a formal spec can be proven against code.
2. `unsafe` code: the compiler's guarantees stop at the `unsafe`
   boundary, so a bad pointer or violated invariant compiles without
   complaint.
3. What was proven correct, what is assumed (the TCB and stated
   assumptions), and what was not checked or is not correct.
4. No. The kernel only checks that the proof establishes the stated
   theorem. The MIR capture, the semantics, the compilation flags,
   and whether the spec matches intent all sit outside the kernel.

## Chapter 2 {.unnumbered}

1. The pinned toolchain is part of what was tested; a different Lean
   build could change elaboration or kernel behavior, so `setup`
   installs the exact archive the release expects.
2. `setup` and `verify` share a per-user cache under `XDG_CACHE_HOME`
   or `~/.cache`; another user has a different cache home and cannot
   see the installed toolchain.
3. `--locked` builds with the exact dependency versions in the
   published `Cargo.lock`, so the verifier you install is the one
   that was released, not a fresh resolution.

## Chapter 3 {.unnumbered}

1. `[SCOPED]` means only the named functions were verified;
   `[OK]` means an untainted whole-crate run with nothing unverified.
2. Because it is alpha software: the label is a standing warning that
   the result is evidence, not a guarantee.
3. An operational or argument error — bad flags, missing files,
   toolchain trouble — before or outside verification proper.
4. It would not be a valid request: `selected_unit` scope needs at
   least one root (or explicit instantiations); the verifier refuses
   to guess what to prove.

## Chapter 4 {.unnumbered}

1. The directory containing `request.json` — `source_root: "."` is
   relative to the request file.
2. How to compile the Rust (`compilation`), which functions to
   verify (`scope`), and where the specification and proof modules
   live (`proof.sources`).
3. They are held to different rules: specifications must stay
   declarative so they cannot smuggle in proof tricks, while proofs
   may use tactics and libraries.
4. The card would still say `VERIFIED` but report `1/2 required crate
   bodies; 1 required items UNVERIFIED` — `one` is captured but not
   proven.

## Chapter 5 {.unnumbered}

1. Postcondition alone says nothing about calls that never return;
   `¬ Diverges` rules out divergence, and `Behavior` ties the spec to
   the actual operational semantics.
2. Width and signedness are separate fields: `.i64` is 64 bits and
   `signed := false` makes it the unsigned interpretation — together
   they encode `u64`.
3. `False` as a caller precondition admits zero callers, so the
   property holds vacuously — a proof that means nothing.
4. `True` is satisfied by every program, so the "proof" would verify
   nothing. Write the actual property callers rely on — the exact
   return value, bounds, termination — and real preconditions in the
   safety half.

## Chapter 6 {.unnumbered}

1. `zero()` is a single assignment the semantics evaluates in one
   step, so the outcome is definitionally equal to the expected
   value. A loop needs induction or a loop-invariant argument, which
   `rfl` cannot supply.
2. `specification` modules state what must hold and are restricted to
   declarative syntax; `proof` modules argue it and may import
   `Anneal.*` libraries. Mixing them would let untrusted proof code
   reshape the statement being proven.
3. It would be rejected: `sorry` is counted and flagged, `sorry`
   declarations are recorded, and verification does not pass cleanly
   — at minimum the run is tainted or fails audit.
4. The function identities the request selected. The `zero` branch
   ties the identity to its captured body and discharges the claim;
   `succ` proves no further function was selected.

## Chapter 7 {.unnumbered}

1. The proof/spec side: the program now returns `1` while
   `expectedReturn` says `0`, so `rfl` fails. The spec was not at
   fault — it still stated the intent.
2. `unsupported` (request/construct refused), `compiler_failed`
   (`rustc` rejected the source), `tool_failed` (Anneal broke),
   `proof_failed` (Lean rejected the proof). `compiler_failed` points
   at the Rust; `proof_failed` at the spec/proof/program relation.
3. Because elaboration still ran inside the OS sandbox even though
 the proof failed — containment is a property of the run, not the
   verdict.
4. No. Exit `2` means the run failed operationally — bad arguments,
   missing files, toolchain trouble — before verification; there is
   no proof verdict to debug.

## Chapter 8 {.unnumbered}

1. Because an approximate float model could prove properties of a
   semantics that is not the shipped one — NaN, rounding, and signed
   zero make "close enough" unsound. Fail-closed keeps the guarantee
   honest.
2. "Required" bodies are the ones capture decided must be proven for
   this scope — here, `zero` plus whatever the crate scope rules
   require; `one` was captured but lay outside the selected roots.
3. The scope becomes `crate`: the theorem changes from
   `UnitTheorem`/`UnitTheoremV2` to `CrateTheorem`/`CrateTheoremV2`,
   every captured body needs a proof, and a clean whole-crate pass
   prints `[OK]` instead of `[SCOPED]`.
4. Refactor to the supported subset (integers instead of floats, or
   fixed-point arithmetic), or verify under Profile v2 if the
   construct is one v2 admits — though `f64` specifically is refused
   by both today.

## Chapter 9 {.unnumbered}

1. `--manifest-path` mode has no `request.json`; `--select` names the
   function roots that `scope.roots` names in the standalone request.
2. The Lean modules describe the function's behavior, not the build
   system; capture produces the same `Program` shape either way, so
   the proof obligations are identical.
3. Examples: `[profile.*]` or `[patch.*]` tables (they change
   compilation in ways the verifier cannot fully account for),
   `.cargo/config.toml` tables outside the allowlist, `rust-toolchain`
   files, or `build.rs`/proc-macro dependencies. A verifier must know
   exactly how the code was built to vouch for it.
4. `UnitTheorem` proves selected functions; `CrateTheorem` proves the
   whole crate. `selected_unit` scope yields the former, `crate`
   scope the latter.

## Chapter 10 {.unnumbered}

1. `ValidEntryArgsV2` checks the argument-level validity Anneal
   assumes for every call (shape, memory, disjointness); `loadU32Safety`
   adds the function-specific dereference contract — live, in bounds,
   aligned, initialized. The first is generic, the second is the spec.
2. It rules out reading uninitialized or padding bytes — the classic
   bug where a struct's padding or a partially written buffer leaks
   indeterminate values into a `u32`.
3. Nothing directly: the spec only covers callers that satisfy
   `loadU32Safety`. A caller passing a dangling pointer is outside the
   verified contract — which is exactly what the `safety` clause is
   for humans to review.
4. Because v2 models caller memory, provenance, allocation, and
   disjointness that v1 never touched, each with explicit assumptions
   rather than proofs. A longer caveat is the tool being honest about
   a younger semantics.

## Chapter 11 {.unnumbered}

1. The TCB audit-log code must be correct, its assumptions must be
   valid, and Anneal must emit no errors.
2. Because the kernel checks the final proof term; tactics and
   libraries only construct the term. A buggy tactic yields a term
   the kernel rejects — failure, never a false pass.
3. Each flag appends a named entry to `taint_reasons` and changes the
   verdict to a `tainted_*` status.
4. The bundled correspondence proofs certify Profile v1 semantics for
   arbitrary captures; for v2 only finite canary domains are replayed,
   so the result rests more heavily on the stated assumptions.

## Chapter 12 {.unnumbered}

1. Only for the subset each profile covers — v1 scalars, v2
   references/pointers/slices/`Vec`/`Box`/structs/enums — and always
   within the receipt's assumptions; floats, most of the standard
   library, and whole real crates are outside today's scope.
2. Because intent is not in the code: reading the implementation
   first anchors the spec to what the code happens to do, including
   its bugs. Sources like docs, tests, and callers capture what the
   code was meant to do.
3. That the semantics' correspondence to real Rust is proven for the
   constructs used, the TCB audit log has been reviewed, the
   assumptions are acceptable, and the spec has been checked against
   intent — plus the tool maturing past alpha.
4. Because alpha status is information the user needs at the moment
   of decision; hiding it would let a green card be over-trusted. It
   is the opposite of security theater.
