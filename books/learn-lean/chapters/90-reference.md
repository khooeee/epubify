# Appendix A: Reading a proof {.unnumbered}

```{.lean .hide}
-- Appendix A: Reading a proof
```

Start with the line above `by`. Pick a small input and try
to make the statement false. Then look for the step in the
proof that rules out your attempt.

## Reading the punctuation {.unnumbered}

- `x : T` gives `x` the type `T`. If `T` is a proposition,
  `x` is evidence for it.
- `:=` introduces a definition or the proof of a claim.
  A single `=` makes an equality claim.
- `f x y` applies `f` to `x` and then to `y`. Parentheses
  in `f (g x)` make the whole result of `g x` one argument.
- `A → B` describes a function from `A` to `B`. Between
  propositions it means that evidence of `A` suffices to
  establish `B`.
- `∀ x, P x` means that `P` holds for every `x`.
- `P ∧ Q` needs evidence of both. `P ∨ Q` needs evidence
  of at least one. `P ↔ Q` needs a proof in each direction.
- `h.1` and `h.2` take the two parts of a pair or conjunction.
  For an equivalence, `h.mp` goes forward and `h.mpr` goes back.
- `¬ P` means that `P` would lead to a contradiction. `a ≠ b`
  says that about the equality `a = b`.
- `x ∈ xs` means that `x` occurs somewhere in `xs`.
- `[]` is the empty list. `x :: xs` adds a head. `xs ++ ys`
  appends two lists. `⟨x, y⟩` builds a value such as a structure
  or a proof of a conjunction.
- `.name` asks the expected type to help resolve a name.
  `.lit` in chapter 8 stands for `Price.lit`.
- `{x : T}` makes an argument implicit. A caller can usually
  leave it out. An underscore in an expression asks the system
  to infer a missing piece. In a pattern it matches anything.
- `⊢` points to the current goal. The names above it are in
  scope. After a `case` heading, read them afresh.

## Following the tactics {.unnumbered}

**When the answer is already there.** Try `rfl` if both sides
compute to the same thing. Use `exact h` to supply evidence
`h` for the whole goal. `assumption` looks for such evidence
among the hypotheses. `decide` can settle a closed question
when a decision procedure is available.

**When a name is in the way.** `unfold f` opens a definition.
`rw [h]` rewrites using an equality. `rw [← h]` uses it in
reverse. Add `at h2` to work inside `h2`. `simp [f, h]`
adds a definition and a local fact to the usual simplifications.
`simp only [f, h]` narrows the rules. `simp_all` also simplifies
the hypotheses with one another.

**When a goal has parts.** `intro x` names an arbitrary input
or a premise. `constructor` can split a conjunction. `left`
and `right` choose a side of a disjunction. `refine` lets
you give part of the answer and mark a remaining goal with
`?_`. `have` names an intermediate result.

**When the answer depends on a choice.** `cases x` follows
the possible constructors of `x`. `rcases` can unpack nested
evidence and name the pieces. `by_cases h : P` considers
both `P` and its negation. `split` can follow an `if`.
`contradiction` closes a goal when the assumptions are
incompatible. `omega` can solve many linear arithmetic goals
about integers and natural numbers.

**When the input grows.** `induction xs` adds a hypothesis
for each recursive part. `generalizing s` lets the smaller
proof work for different values of `s`. `funext x` reduces
equality of functions to a question at an arbitrary input.

**When there are several goals.** A raised dot starts a block
for one goal. `<;>` passes the next tactic to all the goals
the previous tactic produced. `trace_state` prints the
current situation without changing it.

## Checking the proof itself {.unnumbered}

`#eval` runs a program on particular inputs. `#check` asks
for a type. `#print axioms` asks which unproved starting
points a result depends on, including those used by earlier
lemmas. Compare the answer for `undo_save` in chapter 1
with this one from chapter 12.

```lean
#print axioms cleanTree
```

`propext` lets logically equivalent propositions be treated
as equal. `Quot.sound` concerns equality of values identified
by a relation in a quotient type. Ordinary library results,
including function extensionality, can bring in such foundations.

The compiler proof in chapter 9 gives another example.

```lean
#print axioms optimized
```

`Classical.choice` allows a proof to select an element of a
type given evidence that the type is inhabited. The dependency
report covers the whole chain of reasoning. It doesn't mean
the ticket machine makes an arbitrary choice of fare.

A result mentioning `sorryAx` would be a different matter.
It would signal an admitted gap. No proof in this book
relies on that shortcut.

For more on the language, the
[reference manual](https://lean-lang.org/doc/reference/latest/)
has sections on proof states, tactics and the simplifier. It
tracks the current release, which may differ from this edition.

## At a computer {.unnumbered}

The companion listing `Book.lean` contains the accepted examples
in reading order. It includes the evaluations and theorems.
The deliberate failures belong to the book alone. With the
toolchain in the preface selected, running `lean Book.lean`
checks the listing. To explore a proof in a language-aware
editor, put the cursor after a tactic and compare the remaining
goal with the one you expected.
