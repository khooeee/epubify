# The sorter that lost every job

```{.lean .hide}
-- 07. The sorter that lost every job
```

Three jobs are waiting for a worker. Each comes with a deadline,
measured in minutes from now. Two jobs have nine minutes left. A
third has only two. We want to see the urgent job first. When the
worker comes back for another job, we'd rather like both of the
others still to be there.

A colleague sends a sorter for review. There is even a proof.
Let's read the promise before we read the code.

## Reading a contract backwards

For any two positions in the output, the deadline at the earlier
position must be less than or equal to the one at the later
position. That sounds like a good definition of sorted. Here is
the whole submission.

```lean
def dropAll (xs : List Nat) := xs.take 0

theorem ordered (xs : List Nat) :
    (dropAll xs).Pairwise (· ≤ ·) := by
  simp [dropAll]
```

The holes in `(· ≤ ·)` mark the two numbers to compare. A list
satisfies `Pairwise` if the comparison holds for every earlier
and later pair. Compare the first element with all those to its
right, then do the same for the rest of the list.

Try to find a violating pair in the output.

```lean
#eval dropAll [9, 2, 9]
```

There isn't one. To refute the claim you would have to point to
two positions. You can't even point to one. This is called
*vacuous truth*. It comes up whenever a guarantee begins with
“for every item in the result”. Look for a way to shrink the
result until the guarantee costs nothing.

We could require the length to stay the same. A second colleague
takes a minute to meet that request.

```lean
def zeros (xs : List Nat) := List.replicate xs.length 0

#eval zeros [9, 2, 9]
```

Try a third repair. Insist that an item occurs in the output if
and only if it occurs in the input. Keep the length check too.
Would you ship it?

Consider `[2, 2, 9]`. Same length. The same two distinct deadlines.
Somebody just lost seven minutes. We need to count each copy.

## Two promises

A **permutation** is a rearrangement. Imagine each job printed on
its own slip of paper. You can swap neighboring slips as many
times as you please. You can't print a new one or throw one away.
The library's `List.Perm` relation gives us exactly this way of
reasoning about a list.

We'll prove that the output is ordered **and** that it is a
permutation of the input. The two conditions do separate jobs.
An identity function would pass the second test with ease. Our
first submission passed the first one.

Here is the little machine we'll use to establish both. To place
a job in a row that is already ordered, compare it with the first
job. If the new one is due sooner or at the same time, put it
right there. Otherwise leave the first slip where it is and try
the rest of the row.

```lean
def place (x : Nat) : List Nat → List Nat
  | [] => [x]
  | y :: ys =>
    if x ≤ y then x :: y :: ys
    else y :: place x ys
```

To sort a whole row, set its first job aside, sort the rest and
place that job back in the right spot.

```lean
def sort : List Nat → List Nat
  | [] => []
  | x :: xs => place x (sort xs)

#eval sort [9, 2, 9]
```

Read the calls from the inside out. The last nine lands in an
empty row. The two goes in front of it. The first nine passes
the two and stops at the other nine. The trace tells us where
to look for the proof. Everything interesting happens in `place`.

## Counting without a counter

Suppose we place a nine past a two. By induction, the rest of
the result is a rearrangement of a nine followed by the old tail.
Put the two back at the front of both sides of that rearrangement.
Then swap the two and the nine on the right. Now the right side
has the new job first, just as the theorem asks.

```lean
theorem keeps (x : Nat) (ys : List Nat) :
    (place x ys).Perm (x :: ys) := by
  induction ys with
  | nil => exact .refl _
  | cons y ys ih =>
    simp only [place]; split
    · exact .refl _
    · exact (ih.cons y).trans (.swap x y ys)
```

The empty row needs no swaps. Neither does the case where the
new job goes first. The dot in `.refl` asks the system to look
inside the relation in the goal for the constructor or theorem
of that name. Here the full name is `List.Perm.refl`. The blank
`_` asks it to work out which list.

The last line records the argument about the two. `ih.cons y`
puts the same job back on both sides. `.trans` chains two
rearrangements by matching the end of one to the start of the
next. `.swap` supplies that last exchange. The semicolon after
`simp only` just puts the next tactic on the same line.

Look back at the statement. It never asks whether the input is
sorted. We have quite a useful result about placing a job in a
complete mess.

## Keeping the first job first

Ordering takes more work. Give the long comparison a short name
and let the next little proofs share some arguments. Braces make
these arguments implicit. Their values will usually be clear
from the evidence we supply. A `section` limits these shared
names to the proofs before its matching `end`.

```lean
abbrev Ordered (xs : List Nat) := xs.Pairwise (· ≤ ·)
section
variable {x y : Nat} {ys : List Nat}
```

Suppose `x` goes in front of `y`. We know `x ≤ y`. How do we know
that `x` is also small enough for a job `z` near the far end?
The old row was ordered. So `y ≤ z`. Chain the comparisons.

```lean
theorem first (h : x ≤ y) (ok : Ordered (y :: ys)) :
    Ordered (x :: y :: ys) := by
  refine .cons ?_ ok
  intro z hz
  rcases List.mem_cons.mp hz with e | inside
  · exact e ▸ h
  · have bound := (List.pairwise_cons.mp ok).1 z inside
    exact Nat.le_trans h bound
```

An ordered nonempty list needs two pieces of evidence. Its head
belongs before every member of its tail, and the tail is ordered.
`refine .cons ?_ ok` gives the second piece immediately. The
question mark leaves a goal for the first one. `intro z hz` hands
us a job and evidence that it occurs in the row.

The library fact `List.mem_cons` says a member of a nonempty list
is either its head or a member of its tail. The suffix `.mp` uses
the forward direction of that equivalence. `rcases` names the
evidence in each case. In the first case `e` says that `z` is
`y`. The triangle in `e ▸ h` transports the bound along that
equality. In the second case we extract the first part, `.1`,
of the old ordering fact and use transitivity.

Now let `y` stay at the front. The tail has changed! We need
to know which jobs could possibly have ended up there. This
is where the proof about slips earns its keep.

```lean
theorem late (h : y ≤ x) (ok : Ordered (y :: ys))
    (ih : Ordered (place x ys)) :
    Ordered (y :: place x ys) := by
  refine .cons ?_ ih; intro z hz
  have mem := (keeps x ys).mem_iff.mp hz
  rcases List.mem_cons.mp mem with e | inside
  · exact e ▸ h
  · exact (List.pairwise_cons.mp ok).1 z inside
```

Read the line beginning `have` slowly. The job `z` occurs in the
new tail. By the permutation proof, it occurred in `x :: ys`.
So either it is `x`, which we know can wait behind `y`, or it
came from `ys`, where the old order already covered it. No need
to trace the job through the insertion code.

## Putting the cases together

Induct on the row we insert into. In the longer row the
comparison chooses one of our two arguments. The arithmetic
tactic `omega` turns the failed comparison into the bound we
need. If `x` is greater than `y`, certainly `y ≤ x`.

```lean
theorem inOrder (x : Nat) (ok : Ordered ys) :
    Ordered (place x ys) := by
  induction ys with
  | nil => simp [place, Ordered]
  | cons y ys ih =>
    simp only [place]; split
    · exact first (by assumption) ok
    · exact late (by omega) ok (ih (List.pairwise_cons.mp ok).2)
```

The `.2` at the end gives the induction hypothesis a proof that
the old tail is ordered. This is the other half of the evidence
we took apart earlier.

One last induction follows `sort`. This time we get both promises
for the sorted tail at once. The angle brackets package two
proofs into a proof of a conjunction, written `∧`.

```lean
theorem correct (xs : List Nat) :
    Ordered (sort xs) ∧ (sort xs).Perm xs := by
  induction xs with
  | nil => simp [sort, Ordered]
  | cons x xs ih =>
    exact ⟨inOrder x ih.1,
      (keeps x _).trans (ih.2.cons x)⟩
end
```

For order, insert into the sorted tail. For preservation, undo
the rearrangement made by insertion and then the rearrangement
made by sorting the tail. That accounts for every slip.

One detail still bothers me about those nines. Can we tell which
of the two identical deadlines came first? Try swapping their
places in the output. The list of numbers looks exactly the
same. To ask about fairness between equally urgent jobs we'd
need to keep each job's identity and compare only its deadline.
That next design decision starts in the type of the data.

## Summary

- A sorted output can be empty even when the input is full.
- A permutation accounts for each copy of a repeated value.
- The preservation proof also tells the ordering proof where a job came from.

## Exercises

1. Give an input for which the identity function passes both promises. Give one for which it fails.
2. Would checking the sum as well as the length and order catch every bad sorter? Try two jobs.
3. If `place` used a strict comparison, which of two tied slips would come first after sorting?
4. Why could we prove `keeps` without an ordering assumption?
