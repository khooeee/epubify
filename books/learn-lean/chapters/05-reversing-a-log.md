# Reading a log backwards

```{.lean .hide}
-- 05. Reading a log backwards
```

You open an incident report. The first line says the service
recovered. The next says somebody restarted it. Twenty lines
further down you find the alarm that started the whole business.

Newest first is wonderful when you're waiting for a fresh event.
It's a miserable way to reconstruct a story. The incident viewer
has a little arrow that flips the order of the log. Press it
again and you should be right back where you started.

In chapter 2 we wanted a repeated operation to have the same
effect as one call. Here we want two calls to have the effect
of **no calls at all**. A function with that property is called
an involution.

## An event at a time

We'll use small natural numbers as event identifiers. `Nat`
contains zero and the positive whole numbers. Nothing in our
algorithm will compare the numbers. Their order in the list
is the order in which we received them.

One way to reverse a log is to set aside the first event,
reverse everything that follows, then tack that first event
onto the end. The operator `++` appends two lists. To append
one event we put it in a list of its own.

```lean
def backwards : List Nat → List Nat
  | [] => []
  | x :: xs => backwards xs ++ [x]

#eval backwards [8, 3, 8, 1]
```

Notice that event eight appears twice. Perhaps the log collector
delivered one entry twice. Perhaps two machines used the same
identifier. We have no authority to tidy up what happened.

The definition calls itself. Follow the argument of each call
and you'll see that one element has gone missing from the front.
Eventually we reach the empty list, which has no need to call
anything. The definition is accepted by **structural recursion**.
Each recursive call works on a smaller piece of the value we
just took apart.

The proof will follow that same path.

## What the shorter log buys us

Imagine a colleague has already settled the question for a
log of a thousand events. You must settle it for a log with
one extra event at the front, say event seven.

On the first reversal, seven ends up at the back. On the
second reversal it ought to move to the front again. The
other thousand events have been reversed twice, so your
colleague can account for them.

Now replace “a thousand” with “any length”. If we can prove
the empty case, and we can always do that extra step using
the result for the shorter log, we're done. There's no first
length where the property could fail. This is **induction**.

Let's ask the proof assistant to show us what remains after
we do the easy part. The tactic `skip` takes no action. Here
we deliberately leave a goal open.

```{.lean .error}
example (xs : List Nat) : backwards (backwards xs) = xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [backwards]
    skip
```

The branch names `nil` and `cons` are the names of the two
list constructors. The second branch gives us a head `x`, a
tail `xs` and an extra gift called `ih`, short for induction
hypothesis. It's the exact promise we set out to prove,
specialized to the tail.

The rewrite opens the application of `backwards` that can
make progress. That leaves a reversal of a list ending in
`[x]`. We'd love to rewrite with `ih`. Can you spot two calls
of `backwards` directly nested around `xs`? The append is in
the way.

It's tempting to keep unfolding the definition. But it looks
at the front, and the one event we know anything about is at
the back. We've found a missing fact.

## The trip from the back to the front

Set aside the original theorem. Ask what happens when we
reverse *any* log with a single extra event on the end. We
expect the event to appear first, followed by the reversed
log. This little supporting theorem is called a **lemma**.

For an empty log the claim is about a singleton. For a longer
one, call its first event `y` and the rest `ys`. Remove `y`
for a moment. What remains is exactly the shorter problem
of moving `x` from the end of `ys` to the front. Then we
can stick `y` back at the end.

```lean
theorem fromEnd (xs : List Nat) (x : Nat) :
    backwards (xs ++ [x]) = x :: backwards xs := by
  induction xs with
  | nil => rfl
  | cons y ys ih =>
    simp only [List.cons_append, backwards]
    trace_state
    rw [ih]; rfl
```

This proof has its own induction hypothesis. Its subject is
the journey of the extra event. You can see the statement
in the trace just above the goal.

The phrase `simp only` narrows the collection of simplifications.
We want to see what follows from the definition and one fact
about append. The fact `List.cons_append` says that when the
first list begins with `y`, the joined list also begins with
`y`, followed by the join of the tail and the second list.

Read the goal in the trace from the outside in. On the left
we still have a final `[y]` to attach. Inside that append sits
the exact left side of `ih`. Rewrite it. Now both sides start
with `x`, followed by the reversal of `ys` and a final `y`.
The way append computes on a known head makes that last
equality reflexive.

A small choice here saved us a lot of work. We let the list
in the lemma be completely arbitrary. At the place where we
want to use it, it happens to be the reversal of another list.
The lemma has no reason to care how it got there.

## Back to the arrow

We can finish the original proof in three rewrites. First
reverse a nonempty log. Next pull its last event around to
the front with our lemma. Finally undo the double reversal
of the remaining events with the induction hypothesis.

```lean
theorem twice (xs : List Nat) :
    backwards (backwards xs) = xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [backwards, fromEnd, ih]
```

The square brackets here list rewrites in order. The matching
arguments are inferred from the goal. The final rewrite leaves
two identical lists, and `rw` finishes that easy equality itself.

If the two inductions blur together, imagine two different
colleagues. One can explain what happens to a marked event
at the end of a row of arbitrary length. The other can explain
what happens to an entire row when you reverse it twice. We
borrow the first colleague's result to make the second
colleague's argument go through.

## One more retry

We promised in chapter 2 to come back to a phone that kept
retrying a request. Count the *extra* deliveries. With zero
extras the server still hears the request once. Each extra
delivery applies the same function one more time.

```lean
def deliver (f : Bool → Bool) (b : Bool) : Nat → Bool
  | 0 => f b
  | n + 1 => f (deliver f b n)
```

Numbers have the same useful structure as lists. In place of
an empty list we have zero. In place of adding a head we
have the successor, written `n + 1`. An induction on a number
offers us a proof for the previous count.

```lean
theorem retries (f : Bool → Bool) (safe : repeatable f)
    (b : Bool) (n : Nat) : deliver f b n = f b := by
  induction n with
  | zero => rfl
  | succ n ih => rw [deliver, ih, safe b]
```

The last rewrite is the same two-call law we used at dinner.
We can now account for any finite number of consecutive
retries. Even this stronger result assumes at least one
delivery. A message that never gets through is another
problem entirely.

## What else would pass?

The identity function passes our two-click test. Every click
does nothing. We should demand at least one more property
before accepting an implementation. The lemma suggests one.
Require the empty result for an empty log and require a final
event to come back first, with the rest reversed by the same
operation. Those rules determine the result one event at a
time, starting from the far end.

And how long will the user watch the wheel spin? Appending
to the end of a linked list walks the list on the left of
`++`. On the way back out of our recursion we walk lists of
length zero, one, two and so on. Double the log and the total
work approaches four times as much. The proof of `twice`
offers no timing guarantee.

There is a pleasant way to avoid those walks. Read the input
from the front, putting each new item at the front of a
second list. When you're done, the second list holds the
reversal. In chapter 6 that second stack will let us keep
a queue of jobs in the right order.

## Summary

- Induction supplies the desired result for a smaller piece of the input.
- A stuck rewrite can point straight to a missing lemma.
- Reversing twice tests reversibility. It leaves the meaning of one click open.

## Exercises

1. What extra fact does induction on a list give you beyond ordinary case analysis?
2. For the input `[4, 7, 2]`, which event plays the part of `x` in the outermost use of `fromEnd` in `twice`?
3. Could a function that drops repeated events satisfy `twice` for every list? Find a short witness.
4. If each append walks its entire left input, how many list elements do the appends visit for a log of four events?
