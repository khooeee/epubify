# The Request

The example works, but four files appeared at once. This chapter and
the next two take them apart, one at a time, starting with the two
that are not Lean: the Rust source and the request that tells Anneal
what to do with it.

Here is the whole Rust program. It is the entire crate.

```{.rust file="lib.rs"}
pub fn zero() -> u64 {
    0
}
```

One public function, no imports, no dependencies. `pub` matters:
Anneal verifies callable bodies, and `verify` finds them through the
crate's public interface. The function returns `u64`, one of the
scalar integer types Profile v1 understands.

## request.json

The request file is the cover sheet for the whole verification. It
has three jobs: say how to compile the Rust, say which functions to
verify, and say where the Lean files live.

```{.json file="request.json"}
{
```

```{.json .append file="request.json"}
  "schema_version": 1,
  "compilation": {
    "source_root": ".",
    "crate_root": "lib.rs",
    "crate_name": "scalar",
```

```{.json .append file="request.json"}
    "source_files": ["lib.rs"]
  },
  "scope": { "kind": "selected_unit", "roots": ["zero"] },
  "proof": {
    "source_root": ".",
```

```{.json .append file="request.json"}
    "sources": [
      { "module": "Spec", "path": "Spec.lean",
        "role": "specification" },
      { "module": "Proof", "path": "Proof.lean",
        "role": "proof" }
    ]
  }
}
```

Read it top to bottom. `schema_version` pins the request format;
bump it and older toolchains refuse the file rather than guessing.
Under `compilation`, `source_root` is the directory the paths resolve
against — `.` means the folder holding `request.json` — and
`source_files` lists every Rust file the crate needs, with
`crate_root` naming the entry point. `crate_name` is the name the
compiler sees; it becomes part of how functions are identified.

`scope` is the part to read twice. `"kind": "selected_unit"` with
`"roots": ["zero"]` means: verify the function named `zero`, and only
it — every other function in the crate may stay unproven without
failing the run. Chapter 8 shows what the card says when the crate
holds more functions than the roots cover.

Under `proof`, `source_root` locates the Lean files and `sources`
names each one with a module name and a role — the path is resolved
against that root, not the crate's. The roles matter:
`specification` modules state what must hold and are held to a strict
syntax allowlist; `proof` modules do the proving and may use Anneal's
proof libraries. The build fails closed if a proof module tries to
smuggle a weakened statement past the check, which is the point of
the whole design.

## Confirm the files still verify

The scaffolder's versions of these files carried license headers;
the ones above are the same minus the headers. Run the verifier once
more to confirm they pass.

```console
cargo anneal verify --request request.json
```

## Where requests come from

You can write `request.json` by hand, as here, but you rarely need
to. Inside a Cargo package, `cargo anneal init` and
`cargo anneal verify --manifest-path` build the request for you —
chapter 9 shows that path. The hand-written form stays useful for
scripts and build systems that already know their inputs, and for
`cargo anneal verify rustc`, a lower-level entry point that takes the
files directly: a crate root, the spec and proof modules by name, and
the flags a build system would otherwise encode.

One habit is worth forming early: treat `request.json` as part of the
specification surface. It decides what is verified — the crate name,
the edition, the cfg flags, the selected roots — so a receipt is only
meaningful together with the request that produced it. Chapter 11's
digests exist precisely so you can tell when the request changed.

## Summary

- `lib.rs` is the whole program: one public `zero() -> u64`.
- `request.json` says how to compile the crate, which functions to
  verify (`scope`), and where the specification and proof modules
  live (`proof.sources` with roles).
- `selected_unit` scope names exact functions; crate scope is the
  alternative for whole crates.
- `specification` and `proof` roles are enforced differently on
  purpose.

## Exercises

1. What does `source_root: "."` resolve against?
2. Name the three jobs `request.json` does.
3. Why does the request distinguish `specification` modules from
   `proof` modules?
4. If `lib.rs` gained a second public function and `roots` stayed
   `["zero"]`, what would the verdict card report?
