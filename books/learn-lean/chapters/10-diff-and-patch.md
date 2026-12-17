# A patch that changes too much

```{.lean .hide}
-- 10. A patch that changes too much
```

The night bus has a tiny website. You look after the timetable.
I look after the fares. On Monday we each take a copy of the
site. On Tuesday you fix the last departure, and I announce
the new discount. I send you a patch. You apply it. The new
discount appears. Your timetable fix vanishes.

I tested that patch. I took Monday's site, applied my patch,
and compared every file with my Tuesday copy. They matched
exactly. I even have a proof that the test passes for every
pair of snapshots.

How could such a thorough check miss a lost edit?

## One path on Monday

For the next three chapters we'll build a small model inspired
by Git. Start with one path, say `timetable.txt`. At any moment
that path either holds the text of a file or is absent. The
file containing no characters is still a file.

```lean
abbrev File := Option String

inductive Change where
  | keep
  | write (contents : File)
  deriving Repr
```

A change has two forms. We can leave the destination alone, or
we can write a chosen file state there. Since a file state can
be absent, writing `none` is how we delete a file. This gives
us three actions to tell apart. Keep what's there. Replace the
contents, possibly by an empty string. Remove the file.

To apply a change, take the chosen action. The destination only
gets a say in the first case.

```lean
def applyChange : Change → File → File
  | .keep, old => old
  | .write v, _ => v

#eval applyChange .keep (some "23:10")
#eval applyChange (.write (some "")) (some "23:10")
#eval applyChange (.write none) (some "23:10")
```

We treat a file as one indivisible value. There's no attempt
to line up individual lines, detect a rename, or deal with
file permissions. In exchange for that small scope we can
reason about every text a file might hold, including the
case where the path is missing on Monday.

## My suspiciously good test

A **diff** takes an old file state and a new one and produces
a change. Here's my first implementation. Pay attention to
the first parameter.

```lean
def replaceAll (_old new : File) := Change.write new

example (old new : File) :
    applyChange (replaceAll old new) old = new := by
  rfl
```

The name `_old` begins with an underscore to say we expect
to leave it unused. The function always writes a full
replacement. Given the old file as a starting point, the
result is the new file. The proof is as easy as the one for
our undo stack.

Suppose Monday's timetable said 23:10. I didn't touch that
file. Both arguments I handed the diff were the same. You
changed the timetable to 23:40. Here is the arrival of my
patch at your desk.

```lean
def monday := some "23:10"
def tuesday := some "23:40"

#eval replaceAll monday monday
#eval applyChange (replaceAll monday monday) tuesday
```

That second evaluation is the lost half hour. The postcondition
I checked mentions just two values, old and new. It uses the
old one twice. In the actual incident the patch landed on a
**third** value, your copy. Nothing in the test gave your copy
a name.

## An operation that can stay silent

We still want to reconstruct a target snapshot. We also want
to leave any destination alone if the source didn't change.
The two actions in `Change` make it easy to express both
intentions.

```lean
def diff (old new : File) : Change :=
  if old = new then .keep else .write new

#eval diff monday monday
#eval diff monday tuesday
#eval applyChange (diff monday monday) tuesday
```

The old and new file states might both be absent. Since
they're equal, the diff leaves the destination alone. If you
just created a new file at that path, this choice saves your
work. Treating two absent states as a request for deletion
would take it straight back out.

Now check the original promise, often called a **round trip**.
Going from a pair of snapshots to a change and back should
recover the second snapshot when we start at the first.

```lean
theorem roundTrip (old new : File) :
    applyChange (diff old new) old = new := by
  unfold diff
  split
  · assumption
  · rfl
```

The tactic `unfold` exposes the definition of `diff`. The
tactic `split` follows the conditional, giving us two goals.
In the first branch the comparison succeeded. We chose `keep`,
so the answer reduces to `old`. Our goal is now the equality
that the comparison just supplied. The tactic `assumption`
looks through the local evidence for a proof of the goal.

In the second branch the change writes `new`. The application
reduces to `new` regardless of the contents of the old file.
Reflexivity finishes that case.

## An unexpected destination

Here comes the guarantee my first patch was missing. Whenever
the two inputs of the diff are identical, give the resulting
patch *any* destination. It must return that destination intact.

```lean
theorem untouched (old other : File) :
    applyChange (diff old old) other = other := by
  simp [diff, applyChange]
```

The name `other` does a great deal of work for a single word.
It covers your Tuesday copy, but it also covers a file you
deleted, a path neither of us has ever used, and a draft
you haven't saved yet. The simplifier sees the comparison
of a state with itself and takes the quiet branch.

Compare the last two theorems. In the first we let the source
change but fixed the destination to the old state. In the
second we fixed the source to be unchanged but let the
destination vary. We can already handle three of the four
corners of a useful little square.

- Neither side changed. Both laws agree with the old state.
- Only the source changed. Reconstruction gives us the new source.
- Only the destination changed. Preservation leaves it alone.
- Both changed. Neither law tells us which edit belongs there.

We'll give that last corner most of chapter 12.

An easy mistake in a patch format is to use the same marker
for “nothing here” and “nothing to do”. Look at those two
situations side by side. Imagine a reviewer who only sees the
patch and has no access to either snapshot.

```lean
#eval diff monday none
#eval diff none none
```

Both target files are absent. In the first case we must tell
the reviewer about a deletion. In the second there's no reason
to mention the path at all. A list of changes can safely omit
that second entry. A format that also dropped the first one
would leave the old timetable on the destination site.

Now picture the reverse mistake. A patch exporter lists every
path it has ever seen and writes a deletion for every missing
file. A retired page that you brought back on your branch
would disappear again. My Tuesday copy alone can't tell the
exporter which deletions are mine. It needs Monday's copy too.

## A question in both directions

We might also want to show a list of touched paths to the
person reviewing a patch. Can we rely on `keep` as the signal
to omit a path from that list?

```lean
theorem precise (old new : File) :
    diff old new = .keep ↔ old = new := by
  simp [diff]
```

Read the double arrow `↔` as “if and only if”. The forward
direction says that a quiet patch really came from equal
states. In the other direction, equal states always produce
a quiet patch. A reviewer needs both. The first prevents us
from hiding an edit. The second prevents a long list of
unnecessary replacements.

When simplifying the conditional, the proof assistant knows
that a `write` cannot equal `keep`. They're distinct constructors
of the same type. That's another small payoff from choosing
a type that makes each intention visible.

A round trip also comes up when you encode a message, compress
a log or save a document to disk. Each time, ask who gets to
choose the starting state for the trip home. Our first
implementation passed because it brought the entire destination
with it. That was fine for restoring my private copy and
disastrous for sharing work.

We now have a patch for a single file. Tomorrow morning the
whole website will be waiting in the inbox.

## Summary

- Keeping a file, writing an empty file and deleting a file have different meanings.
- A round trip checks a patch on its original base.
- An untouched path must survive even when the destination has changed.
- An equivalence checks both ways a change report can be wrong.

## Exercises

1. Both inputs to `diff` are `none`. What happens if the destination contains a new timetable?
2. What's the smallest counterexample to `untouched` for `replaceAll` using an absent file and an empty file?
3. Would a diff that always returned `keep` satisfy `untouched`? Which other law would catch it?
4. If `diff old new` is a write, what can you infer from `precise`?
