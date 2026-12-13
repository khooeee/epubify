# What Anneal Proves

Rust's slogan is that if it compiles, it works. For safe Rust, the
compiler really does back most of that up: the borrow checker and the
type system rule out whole classes of memory bugs before the program
ever runs. But "works" is a bigger word than "does not corrupt
memory". A program can be perfectly memory-safe and still return the
wrong answer, loop forever, or panic on an input you did not expect.

And `unsafe` Rust is a different story again. Inside an `unsafe`
block, the compiler takes your word for it. A raw pointer can dangle,
be misaligned, or point at freed memory, and nothing in safe Rust's
guarantees covers it. Reviewers read `unsafe` blocks carefully for
this reason.

Anneal aims a proof assistant at both gaps. Its idea is simple to
state: write down what your program is supposed to do, write a proof
that it does that, and let a small, trusted kernel check the proof.

## Three ingredients

Every Anneal verification has three parts.

- **The program** is ordinary Rust source code.
- **The specification** is a description of the behavior the program
  must have, written in Lean 4.
- **The proof** is a Lean 4 argument that the program satisfies the
  specification, also written by you.

Anneal captures the program's mid-level intermediate representation
(MIR), the same internal form the Rust compiler optimizes from, turns
it into data a proof assistant can talk about, and checks your proof
against it. If everything lines up, you get a **receipt**: a report
that separates what was *proven*, what is being *assumed*, and what
*is not* correct or not checked.

## Why Lean 4

Lean 4 is a proof assistant. Its kernel is small enough to audit and
old enough to be trusted, and it checks every proof from first
principles. Anneal does not try to invent its own logic. It states
each verification obligation as a Lean theorem, lets ordinary Lean
tactics and libraries do the proving, and relies on the kernel to
decide whether the proof is real.

That split matters. The clever, fast-moving parts of a verifier,
tactics and automation, can be wrong without making the result
unsound: if they produce a bad proof, the kernel rejects it. What
must be right is a much smaller core, the part that captures Rust,
states the semantics, and emits the receipt. Anneal calls that core
its trusted computing base, or TCB, and the receipt's audit log is
how you see it. Chapter 11 returns to this.

## What a proof buys you

A test checks the inputs you thought of. A proof, when it goes
through, covers every input the specification admits. For the little
functions in this book the difference is invisible. For an `unsafe`
function that dereferences a pointer, the specification can say
"given a valid, aligned, in-bounds pointer, the function returns the
value it points to", and the proof covers every such pointer at once.

There is a catch, and the book is honest about it: Anneal is alpha.
Its own documentation warns that it is not yet a trustworthy oracle
for correctness, only a useful oracle for bugginess. Today it
understands a small subset of Rust, described in chapter 8, and its
semantics for the newer parts are still experimental. A green receipt
means "no error found within what was checked and assumed", which is
weaker than "correct", and much stronger than "untested".

## The shape of a run

You will spend most of this book around one command:

```{.console .norun}
cargo anneal verify --request request.json
```

It reads the request file, compiles the Rust source, generates the
Lean-side view of the program, checks the specification and proof,
and prints a short verdict card. Exit code zero means verified, one
means verification failed, and two means the tool itself hit an
operational error. Chapter 7 takes the failure apart.

## Summary

- Anneal verifies Rust programs against specifications written in
  Lean 4, and produces a receipt of what was proven and assumed.
- The three ingredients are the program, the specification, and the
  proof; the Lean kernel is what makes the proof trustworthy.
- A verified function is covered for every input its spec admits,
  which is stronger than any test suite.
- Anneal is alpha software with a small supported subset; a green
  check is evidence, not a guarantee.

## Exercises

1. Why does Anneal write specifications in Lean 4 instead of, say,
   English or Rust comments?
2. A colleague says "my code compiles, so it's memory safe". For
   which Rust code is that statement weakest, and why?
3. What are the three things a receipt tells you about a verified
   function?
4. If the Lean kernel accepted a proof, does that alone prove the
   Rust program correct? What else has to line up?
