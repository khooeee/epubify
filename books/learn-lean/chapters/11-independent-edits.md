# Which patch goes first?

```{.lean .hide}
-- 11. Which patch goes first?
```

Monday's site is sitting in the release directory. Your branch
contains the new timetable and the old fare. Mine contains the
old timetable and the new fare. The person on release duty has
two instructions on a sticky note. Apply the timetable patch.
Apply the fare patch.

The note fell off the monitor overnight. Nobody remembers
which instruction was on top.

We could read the two patches and make a decision for tonight.
Instead let's work out a rule the release tool can use whenever
the patches touch separate files.

## From a file to a tree

We'll use the trick from chapter 4. Model a snapshot as the
answer to every possible query. Give it a path, represented
by a string, and it returns a file state. We call this a tree
because paths can name files in nested directories, although
we won't need a node for each directory.

```lean
abbrev Tree := String → File

def site : Tree
  | "time" => monday
  | "fare" => some "Full price"
  | _ => none
```

The last pattern covers every other path in the world. That's
how a finite little website can have a meaningful answer to
a query like `archive/old/night.html`.

A branch is another snapshot. For this incident each of us
changes one answer and refers every other question to the
original site.

```lean
def yours (p : String) : File :=
  if p = "time" then tuesday else site p

def mine (p : String) : File :=
  if p = "fare" then some "Save five" else site p
```

There's a subtle restriction in our use of strings. Two
different spellings always mean different keys. A real file
system might identify two paths because of case folding or a
symbolic link. A real tree also has to make sense of a path
that names a file on one branch and a directory on another.
Our functions give each path its own independent answer.
We'll need that independence in the proof.

## Delivering an edit

Take three snapshots. The **base** is the common starting point.
The **source** is the branch whose changes we want to bring
over. The **destination** is the branch where those changes
should land. At each path we compute a diff against the base
and apply it to the destination.

```lean
def sendEdit (base src dest : File) :=
  applyChange (diff base src) dest

def replay (base src dest : Tree) : Tree :=
  fun p => sendEdit (base p) (src p) (dest p)
```

The function `sendEdit` works on one file. The function
`replay` asks the same question of all three trees at a
single path and hands the answers to `sendEdit`. It returns
a function, so we can observe its result one lookup at a time.

Apply your patch on top of my work. At the timetable path
your change writes the new departure. At the fare path your
branch agrees with the base, so my price survives.

```lean
#eval replay site yours mine "time"
#eval replay site yours mine "fare"
#eval replay site yours mine "archive"
```

What if the destination is still Monday's site? Then we're
simply rebuilding your branch. The one-file round trip should
scale to every file without a loop in our proof.

```lean
theorem rebuild (base src : Tree) :
    replay base src base = src := by
  funext p
  exact roundTrip (base p) (src p)
```

The word `funext` invites a skeptic to choose the most awkward
path in the tree. The proof we already have works at that
path too. No need to count files, or even to know how we
would list them.

## Exactly what counts as separate?

We could require that each branch name a different directory.
That would rule out the perfectly safe pair of edits to `time`
and `fare`, which live side by side. We could check that the
results on the two branches are unequal at every path. That
would fail for the enormous number of paths where neither
branch did anything.

A better question is whether a path changed on *both* sides.
To express disjointness, ask for evidence at each path that
at least one branch still agrees with the base there.

```lean
def Apart (base l r : Tree) : Prop :=
  ∀ p, l p = base p ∨ r p = base p
```

The symbol `∨` means “or”, with room for both. The placement
of `∀ p` outside the choice matters. At the timetable path
we'll point to my unchanged copy. At the fare path we'll
point to yours. The proof can choose differently each time.

Let's certify the two branches we actually have. The tactics
`left` and `right` choose which half of an “or” to prove.

```lean
theorem separate : Apart site yours mine := by
  intro p
  by_cases ht : p = "time"
  · right
    simp [mine, ht]
  · left
    simp [yours, ht]
```

If the path is `time`, my branch leaves it alone. A string
equal to `time` can't also be `fare`. The simplifier checks
that concrete comparison. For every other path your branch
leaves it alone. This includes `fare` and every path where
both sides are quiet.

## Recovering the missing instruction

Applying your patch first to Monday gives us your branch,
by `rebuild`. Applying mine next means replaying my changes
onto yours. Reverse the order and we get the other expression
in our theorem.

```lean
theorem commute (base l r : Tree) (h : Apart base l r) :
    replay base l r = replay base r l := by
  funext p
  unfold replay sendEdit
  rcases h p with hl | hr
  · simp only [hl, untouched, roundTrip]
  · simp only [hr, untouched, roundTrip]
```

Take a single path. `rcases h p` opens the evidence of
separation at that path. In the first branch `hl` says the
left copy is unchanged. Sending its changes to the right
copy has no effect, by `untouched`. In the other direction
we send the right changes to what is still the base. That
reconstructs the right copy, by `roundTrip`. Both orders
deliver the right file.

In the second branch the same argument delivers the left
file. The two `simp only` lines are almost identical because
the same pair of lemmas solves both problems. The condition
`Apart` simply tells us which lemma to use on which side.

The release engineer can now put the sticky note back either
way round. This proof covers even the paths we didn't sample
with `#eval`.

```lean
example : replay site yours mine = replay site mine yours := by
  exact commute site yours mine separate
```

There's a useful economy in the way we divided up the work.
If the town adds a hundred pages to the site, `commute` needs
no extra cases. If the patches change too, only `separate`
might need to change. The person who understands the specific
files can work on that small proof. The person maintaining
the replay algorithm can spend time on the law that serves
every release.

## When order matters

Suppose I also changed the timetable. I believe the last bus
runs at midnight. You still have 23:40. Now both patches have
something to say.

```lean
def midnight := some "00:00"

#eval sendEdit monday tuesday midnight
#eval sendEdit monday midnight tuesday
```

The source wins each time. We can establish that as a general
law. Whenever the source differs from the base, the result is
the source, whatever the destination held.

```lean
theorem wins {b l : File} (r : File) (h : l ≠ b) :
    sendEdit b l r = l := by
  simp [sendEdit, diff, Ne.symm h, applyChange]
```

The test in `diff` compares the base with the source. The
hypothesis `h` gives their inequality in the other direction,
so `Ne.symm h` turns it around. Then simplification selects
the write.

We have a way to spot a genuine disagreement. Try both
delivery orders and compare their answers. On disjoint edits
we know the answers must agree. When both branches write
different times, the answers must differ.

There is one delightful case in between. Suppose we both
called the depot and heard the same departure time. Both
branches changed the same path. We have no proof of `Apart`,
yet both orders write the same answer. Our scheduling rule
was sufficient. It was stricter than it needed to be.

That little gap is where we'll put the merge algorithm.

## Summary

- A snapshot can be modeled as a function from paths to file states.
- Separation means that at every path at least one side stayed at the base.
- Reconstruction and preservation together prove that separate patches commute.
- The same edit on both sides can also produce agreement.

## Exercises

1. Why would choosing one unchanged branch before choosing the path make `Apart` too strict?
2. You delete a file that I leave alone. What do the two replay orders produce there?
3. Give two branches that violate `Apart` yet produce the same replay in both orders.
4. Would `commute` protect us if two different paths were aliases for the same physical file?
