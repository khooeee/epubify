# A queue with two stacks

```{.lean .hide}
-- 06. A queue with two stacks
```

Three print jobs arrive overnight. At breakfast the printer
wakes up and prints the last one first.

The bug is easy to imagine. Each new job went onto the front
of a list. The printer took the front job. Both operations
were cheap. Between them they built the undo stack from
chapter 1.

We could add jobs to the far end instead. But chapter 5 gave
us a reason to be wary of walking to the end of a growing list
on every call. Today we'll let the implementation keep two
stacks, each with its cheap end facing us. Our proof will let
the printer pretend there's just one orderly line.

## The line we promise

First write down what a perfect, possibly slow, queue would
do. Represent the jobs by a list of numbers, oldest first.
A new job belongs at the far end. Taking a job from a nonempty
line should return a pair containing the first job and the
remaining line. An empty line should report that there's
nothing to print.

```lean
def uncons : List Nat → Option (Nat × List Nat)
  | [] => none
  | x :: xs => some (x, xs)
```

That function is a **reference implementation**. It's so small
that we can read it as a specification. When we check the faster
queue, we'll compare its answers to this one.

Our actual queue has a front stack for taking jobs and a back
stack for receiving them. A `structure` bundles named fields.
The last line asks for a way to print the structure when we
run examples.

```lean
structure Queue where
  front : List Nat
  back : List Nat
  deriving Repr
```

The front stack holds the oldest jobs, in order. The back
stack holds the newer ones, newest first. Suppose the front
holds jobs one and two and the back holds four and three.
What line do these four pieces of paper represent?

```lean
def view (q : Queue) := q.front ++ q.back.reverse

def morning : Queue := ⟨[1, 2], [4, 3]⟩
#eval view morning
#eval view ⟨[], [4, 3, 2, 1]⟩
```

The angle brackets assemble a structure from its fields, in
declaration order. The function `view` uses the standard list
reversal and joins the two halves. It's our definition of what
the queue means. The two examples have very different insides,
yet a customer looking at the line should see exactly the same
thing.

This is called an **abstraction function**. It lets us make
claims about the logical line without committing to how many
jobs belong on each stack. It can afford to do more work than
a real printer would want to do on every request. We'll use it
in the specification and in our experiments.

## A new arrival

Put a new job on top of the back stack. The front stays just
where it was. We can ask to see both the new representation
and its meaning.

```lean
def push (q : Queue) (x : Nat) : Queue :=
  ⟨q.front, x :: q.back⟩

#eval push morning 5
#eval view (push morning 5)
```

The promise we want about this operation is an equation. Take
the view after a push, or take the view first and join a
singleton at the end. We should land on the same list.

```lean
theorem pushed (q : Queue) (x : Nat) :
    view (push q x) = view q ++ [x] := by
  simp [view, push]
```

Three little facts do the work here. Opening the definitions
reveals the new back stack. Reversing a list with a new head
puts that head at the end, as we saw in chapter 5. And the
parentheses around two appends can move, just as they could
for configuration layers in chapter 3. The simplifier knows
the library facts about reversal and append.

Notice that the worker running `push` didn't reverse anything.
The reversal happened in our description of what the result
means. Separating those two jobs is the reason for introducing
`view`.

## The moment the front runs out

A printer with a job at the front can take it immediately.
Only when the front is empty do we turn the back stack over.
That gives us a fresh front and leaves the back empty. Either
way, a small helper can take the first job from the chosen
stack and package up the rest.

```lean
def serve : List Nat → List Nat → Option (Nat × Queue)
  | [], _ => none
  | x :: xs, bs => some (x, ⟨xs, bs⟩)
```

The helper trusts its caller. If handed an empty first stack
it reports no work, whatever is on the other stack. That would
be an alarming public queue operation. Let's look closely at
who calls it.

```lean
def pop (q : Queue) :=
  match q.front with
  | [] => serve q.back.reverse []
  | x :: xs => serve (x :: xs) q.back
```

The first branch hands `serve` a freshly reversed list and an
empty back. The only way that fresh list can be empty is if
there weren't any waiting jobs. In the second branch we already
know the front has a head.

Here's the precarious moment, just after jobs one and two
have been printed. A glance at the front might suggest that
the printer is done for the night.

```lean
#eval pop ⟨[], [4, 3]⟩
#eval pop ⟨[], []⟩
```

## Comparing like with like

There's a type mismatch waiting for us. The reference function
returns the rest of the line as a list. The real function
returns the rest as a queue. We need to look through the pair
and the optional answer to apply `view` in the right place.

```lean
def observe : Option (Nat × Queue) →
    Option (Nat × List Nat)
  | none => none
  | some (x, q) => some (x, view q)
```

We deliberately keep the job number in this comparison. A
printer that sent the wrong page to the tray and quietly
removed the right one from the queue would pass a check on
the remaining line alone.

First settle the refill case. Once we turn over the back,
we have some list `xs` ready to serve and an empty second
stack. Serving that list must agree with taking its head in
the reference implementation.

```lean
theorem refill (xs : List Nat) :
    observe (serve xs []) = uncons xs := by
  cases xs <;> simp [observe, serve, view, uncons]
```

The proof considers an empty list and a nonempty list. In
the nonempty case the view of the remaining queue joins the
tail to the reversal of an empty list. Simplification removes
that last empty list. We didn't even need to remember where
`xs` came from.

Now open the queue. Every value of a structure is built by
one constructor, called `mk` by default. The first `cases`
just gives names to the two fields. The second asks whether
the front has any work ready.

```lean
theorem popped (q : Queue) :
    observe (pop q) = uncons (view q) := by
  cases q with
  | mk fs bs =>
    cases fs with
    | nil => exact refill bs.reverse
    | cons x xs => rfl
```

With an empty front, we hand the entire problem to `refill`,
using the reverse of the back as its input. With a nonempty
front, both answers give the first number and the view of the
remaining queue by computation alone.

## How far can the line grow?

Start with two empty stacks. Their view is the empty line.
Suppose after some requests the two-stack queue represents
the same line as our reference. If the next request adds a
job, `pushed` preserves the agreement. If it takes one,
`popped` preserves the answer and, on success, the agreement
of the remaining lines. After an empty result we keep the
queue unchanged.

That agreement is the **invariant** we'd carry through an
induction on a sequence of requests. We've machine-checked
the two steps. The argument about a whole sequence here is
in words. It explains why getting the remainder right was
so important. It's the starting point for the next request.

One last point about speed. A single unlucky request can
still pay to reverse the entire waiting room. In a single
line of successive queue states, each job goes onto the back
once, moves to the front at most once, and leaves once. That
spreads the cost over the requests. Keep an old queue value
around and repeatedly pop from that same value, and you
might pay for the same reversal again and again. None of
the equations we proved counts that work.

## Summary

- A view gives different representations a common meaning.
- The push law puts a new job at the logical end of the line.
- The pop law checks both the returned job and the line left behind.
- The helper's caller must handle the empty front correctly.

## Exercises

1. What line does a front of `[6]` and a back of `[2, 9]` represent?
2. How many ways can you split the line `[1, 2, 3]` between the two stacks?
3. A broken refill forgets to reverse the back. What's the smallest state that exposes it?
4. Which part of `popped` would let you catch a printer that gives the right job to the customer twice?
