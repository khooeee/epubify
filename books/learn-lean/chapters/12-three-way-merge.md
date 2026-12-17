# A merge that knows when to stop

```{.lean .hide}
-- 12. A merge that knows when to stop
```

We have two timetables in front of us. Yours says 23:40.
Mine says midnight. Someone has to make a decision before a
rider ends up standing alone at the bus stop.

One more copy of the file might solve the mystery. If Monday
said midnight, then I left the timetable alone and you changed
it. If Monday said 23:40, then you left it alone and I changed
it. If Monday said 23:10, we have two independent edits and
a real disagreement.

That's the idea behind a **three-way merge**. Keep the common
starting point within reach. It can turn what looks like an
argument between two people into a routine delivery of one
person's work.

## What silence would cost

Let's start with the promise we'd like to make to a contributor.
If you changed a file and the merge reports success, your change
will be in the result. Both contributors deserve the same
promise. A deletion counts as a change.

We need to distinguish a successful deletion from a request
for human help. Give the result a type of its own.

```lean
inductive Merge where
  | clean (file : File)
  | conflict
  deriving Repr
```

Here's the most cautious release tool in the world. It meets
the promise we just made. We can even prove it.

```lean
def nervous (_ _ _ : File) := Merge.conflict

example (b l r out : File)
    (h : nervous b l r = .clean out) :
    (l ≠ b → out = l) ∧ (r ≠ b → out = r) := by
  cases h
```

The hypothesis `h` would have to equate two different
constructors. Case analysis on such evidence has zero cases.
There is no successful run on which to break the promise.

Remember the empty list in chapter 7? We asked for order and
got a sorter that threw everything away. Now we've asked for
safety and got a release tool that sends every single path,
including the unchanged ones, to a human being.

We need a second promise. The tool must report a conflict
**exactly when** both sides changed the file and the changes
disagree. It must do the safe work on its own.

## Two ways to finish

Chapter 11 gave us a practical test for agreement. Deliver the
left edit to the right file. Then start over and deliver the
right edit to the left file. If the two proposals match, there
is a value we can publish at this path. Otherwise, stop.

```lean
def merge (b l r : File) : Merge :=
  if sendEdit b l r = sendEdit b r l then
    .clean (sendEdit b l r)
  else .conflict
```

Hold the two branches fixed and vary the base. It's worth
reading these three answers together. They differ solely
because of what was on disk on Monday.

```lean
#eval merge midnight tuesday midnight
#eval merge tuesday tuesday midnight
#eval merge monday tuesday midnight
```

Now try three cases involving deletion. You delete a file I
left alone. We both delete it. You delete a file I edited.

```lean
#eval merge monday none monday
#eval merge monday none none
#eval merge monday none midnight
```

The first two cases produce a clean absence. The last one
needs a conversation. Using the same `none` for both outcomes
would have made it impossible to tell the release engineer
which files still needed attention.

## No unnecessary conflicts

Our specification describes what happened on each branch.
The program compares the results of two replays. We need
a bridge between those two ways of looking at the world.

```lean
theorem refuses (b l r : File) :
    merge b l r = .conflict ↔ l ≠ b ∧ r ≠ b ∧ l ≠ r := by
  by_cases hl : l = b
  · simp [merge, hl, sendEdit, untouched, roundTrip]
  by_cases hr : r = b
  · simp [merge, hr, sendEdit, roundTrip, untouched]
  simp [merge, wins r hl, wins l hr, hl, hr]
```

Look first at the statement, especially the three inequalities
on the right. The left file differs from the base. The right
file differs from the base. The files differ from each other.
All three are required. The arrow goes both ways, so signaling
too many conflicts is just as much a violation as missing one.

The proof sorts all possible histories into three groups.

If the left branch stayed at the base, replaying it does nothing
to the right. Replaying the right onto the left reconstructs
the right. Both proposals agree, and the first inequality is
false. Both sides of the equivalence are false together.

If the right branch stayed at the base, the same two lemmas
deliver the left version. This time the second inequality
fails. Again, no conflict.

In the remaining group both branches changed. Each replay
proposes its own source, by `wins`. Now the test in the program
is just a comparison of the two new files. The only unsettled
part of the specification is exactly that comparison too.

The `by_cases` lines use a small convenience. We finish the
positive branch under the dot and carry on with the negative
one. By the last line `hl` and `hr` are both proofs of
inequality. Try the case where both branches deleted the file.
It's that last line which keeps the tool quiet.

## No quiet loss

We also owe our original promise. First unpack what success
means for the two proposals. If a merge returned a clean value,
then both replays gave that very value.

```lean
theorem both {b l r out : File}
    (h : merge b l r = .clean out) :
    sendEdit b l r = out ∧ sendEdit b r l = out := by
  unfold merge at h
  split at h
  · simp_all
  · contradiction
```

This time `unfold` and `split` work inside a hypothesis. In
the first branch we know the two proposals agree, and `h`
identifies the first with the output inside `clean`. The
tactic `simp_all` simplifies the assumptions and the goal
using one another. In the other branch a conflict would have
to equal a clean result. `contradiction` closes that impossible
case.

Now take the left contributor's point of view. Suppose I
changed the file. My proposal must equal my version, by
`wins`. By `both` the output equals my proposal. Put those
equalities end to end. The other contributor gets precisely
the same argument.

```lean
theorem noLoss {b l r out : File}
    (h : merge b l r = .clean out) :
    (l ≠ b → out = l) ∧ (r ≠ b → out = r) := by
  have pair := both h
  constructor
  · intro hl; exact pair.1.symm.trans (wins r hl)
  · intro hr; exact pair.2.symm.trans (wins l hr)
```

The `constructor` tactic opens the two halves of the
conjunction as separate goals. The first half of `pair`
says the left proposal equals the output. We need the
opposite direction to begin the chain, so `.symm` turns
it round. Then `.trans` joins it to the proof from `wins`.

There's a small hole even in the English version of that
promise. If neither contributor changed a file, neither
has a new version to protect. Could a clean merge invent a
file out of nowhere? We can settle the quiet case directly.

```lean
theorem quiet (b : File) : merge b b b = .clean b := by
  simp [merge, sendEdit, untouched]
```

Now we know when the tool stops, what it preserves when it
continues, and what happens on a path nobody touched.

## The whole site

A merge report is a function that gives a result at each
path. It can show a clean fare and a contested timetable
at the same time. We can even ask about a page the town
has never created.

```lean
def combine (b l r : Tree) (p : String) :=
  merge (b p) (l p) (r p)

#eval combine site yours mine "time"
#eval combine site yours mine "fare"
#eval combine site yours mine "news"
```

Let's bring back the sticky note. If the two branches touch
disjoint paths, the whole report should be clean, and every
answer should match the result of replaying the left edits
onto the right branch.

```lean
theorem cleanTree (b l r : Tree) (h : Apart b l r)
    (p : String) :
    combine b l r p = .clean (replay b l r p) := by
  have agree := congrFun (commute b l r h) p
  unfold replay at agree
  simp [combine, merge, agree, replay]
```

In chapter 4 we used `funext` to go from agreement at every
input to equality of functions. Here `congrFun` runs the
other way. The theorem `commute` gives equality of two entire
trees. We take that equality to a single path `p`. Now we
have precisely the agreement the conditional in `merge`
needs. The last line puts that agreement to work.

## What goes out tonight

Our proof covers this whole-file policy for arbitrary strings
and absent files. Git can do considerably more, including
merging independent text changes within a file. We supplied
the base ourselves. We didn't prove how to find it in a
history of commits, how to recognize a moved file or how
to put a result on disk safely. No statement here verifies
the Git implementation.

And a clean report can still put a rider at the wrong stop.
Imagine you change the timetable to remove the late bus.
I change the fares page to offer a discount on that very
trip. The edits commute. Both changes survive. The two pages
now make a promise the town can't keep.

To catch that one, we'd have to say what a trip is, how a
discount refers to a trip and what it means for the two
pages to agree. Then we'd ask whether merging two valid sites
always gives another valid site. We already have a good
candidate for a counterexample.

That's where I'd start the next proof. Find the person who
has to live with the result. Ask what they expect to find
when they get there. Give that expectation a name. And
before doing any clever work to prove it, think of the
worst program that could keep the promise.

## Summary

- The base distinguishes a one-sided edit from two competing edits.
- An exact conflict rule rules out both needless refusals and silent disagreements.
- A clean merge preserves each changed file, including a deletion.
- Separate files can still make inconsistent promises to a reader.

## Exercises

1. Both branches add a previously missing file with identical contents. Which branch of `refuses` handles it?
2. Which direction of the conflict equivalence does `nervous` violate?
3. Can `noLoss` alone rule out changing a file that nobody touched?
4. Two editors change different lines of the same file. What will our model report if the resulting files differ?
5. What extra information would a checker need to catch the discount for a canceled trip?
