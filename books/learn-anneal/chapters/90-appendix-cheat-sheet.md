# Appendix A: Cheat Sheet {.unnumbered}

## Commands

| Command | What it does |
|---|---|
| `cargo install --locked cargo-anneal --version 0.2.0-alpha.16` | install the subcommand |
| `cargo anneal setup` | fetch the pinned Lean toolchain into `~/.cache/anneal` |
| `cargo anneal init --standalone` | scaffold the four-file `zero()` example |
| `cargo anneal verify --request request.json` | verify the request; exit `0` pass, `1` fail, `2` operational |
| `cargo anneal verify --manifest-path Cargo.toml --proof-dir proof --select f` | verify inside a Cargo package |
| `cargo anneal verify ... --receipt-out receipt.json` | also write the Receipt v3 JSON |
| `cargo anneal inspect receipt.json [-q] [--diff a b]` | summarize or compare receipts |
| `cargo anneal skill [name]` | print a bundled guide (`cargo-anneal`, `spec-authoring`, `proof-scaling`, `boundary-audit`) |
| `cargo anneal skill --example [--profile v2]` | print a complete runnable example |

## request.json fields

- `schema_version`: request format version.
- `compilation`: `source_root`, `crate_root`, `crate_name`,
  `source_files`, optional `edition`, `target`, `cfg`, `env`.
- `scope`: `{"kind": "selected_unit", "roots": [...]}` for named
  functions, or `{"kind": "crate"}` for everything.
- `proof`: `source_root` and `sources`, each a `module`, `path`, and
  `role` (`specification` or `proof`).

## Verdict cards

- `[OK]` — untainted whole-crate verification.
- `[SCOPED]` — selected functions only; check the unverified count.
- `[WARN]` — specification warnings present.
- `[TAINTED]` — an `--allow-*` relaxation was used.
- `[FAIL]` — verification failed; the phase says where.

## Failure phases

`unsupported` (request or construct refused), `compiler_failed`
(`rustc` rejected the source), `tool_failed` (Anneal itself broke),
`proof_failed` (Lean rejected the proof).

## The four files

- `lib.rs` — the Rust program.
- `request.json` — compilation, scope, and proof module locations.
- `Spec.lean` — the specification: `expectedReturn`-style values,
  per-function `Prop`s, packed into `specs` (`Specs` for v1,
  `SpecsV2` for v2).
- `Proof.lean` — `execution`, `totalCorrectness`, and
  `public theorem verify : Expected.claim`.

## Profiles

- **Profile v1** — pointer-free scalars: integers, `bool`, `char`,
  `()`, fieldless enums, basic arithmetic. Theorem: `UnitTheorem` /
  `CrateTheorem`.
- **Profile v2** (experimental) — adds references, raw pointers,
  slices, `Vec`, `Box`, structs, payload enums. Theorem:
  `UnitTheoremV2` / `CrateTheoremV2`; specs are `SpecsV2` with
  `safety` + `property`.
