# Did the server hear me?

```{.lean .hide}
-- 02. Did the server hear me?
```

Your phone buzzes for the eighth time during dinner. You tap
the bell to mute the thread. A little wheel spins. Somewhere
between the phone and the server a reply goes missing.

The phone has a choice. It can send the request again or leave
you staring at the wheel. From the phone's point of view two
stories fit the evidence equally well. The first request may
have fallen into a hole. Or the server may have done exactly
what you asked and lost the reply on the way back.

We can make the second request safe by thinking carefully about
the verb in the first one.

## A button and a message

Let `true` mean the conversation is muted. The button on the
screen flips the setting. It would be natural to make the server
do the same thing.

```lean
def toggle (muted : Bool) := !muted

#eval toggle false
#eval toggle (toggle false)
```

The exclamation mark flips a Boolean. If the server hears the
request twice, the phone has just asked it to undo the user's
choice. Every test that sends a single request can pass.

We can put the safety question directly to the proof assistant.
Here is our first deliberate failure. The build checks that it
fails and prints the reason.

```{.lean .error}
example : toggle (toggle false) = toggle false := by
  rfl
```

The line beginning with `⊢` is the goal. Everything on the right
of that sign is something we still have to establish. The lines
above it explain where the tactic gave up.

A failed tactic tells us only that this attempt didn't work.
Sometimes a different tactic will finish the proof. We have
stronger evidence here. The two evaluations give us different
Booleans on a particular input. That's a **counterexample**. One
such input settles the question for a claim meant to hold for
every input.

We can even ask for a checked proof of the inequality. The symbol
`≠` means “is different from”. The tactic `decide` uses a procedure
that can decide the truth of a proposition, here equality of
two concrete Booleans and its negation.

```lean
example : toggle (toggle false) ≠ toggle false := by
  decide
```

## Send the desired state

The phone already knows what the user wants. Have it ask the
server to mute the thread. The server can do the same thing
regardless of the current value. An underscore in place of an
argument name means we have no use for that input.

```lean
def mute (_ : Bool) := true

#eval mute (mute false)
```

Now ask the general question. For every initial state, does
performing the operation twice give the same final state as
performing it once? An operation with this property is called
**idempotent**.

We could write a theorem just for `mute` as we did for `undo`.
This time let's give the property itself a name, so we can ask
the same question of other operations.

```lean
def repeatable (f : Bool → Bool) : Prop :=
  ∀ b, f (f b) = f b
```

Here `f` is a function that takes one Boolean and returns another.
Functions can be inputs too. The result of `repeatable` is a
proposition, written `Prop`. Read `∀ b` as “for every b”. The
uses of `f` tell the type checker that `b` must be a Boolean.

A proposition is something we can offer evidence for. Compare
that with the setting itself. The phone can store a `Bool`. An
engineer reviewing the retry code wants a proof of the proposition
`repeatable mute`. The proof can cover every state even if the
engineer has no idea what the setting is right now.

```lean
theorem mute_ok : repeatable mute := by
  intro b
  rfl
```

The tactic `intro` takes the “for every” off the front of the
goal and gives the arbitrary input a local name. We now owe an
equality with `b` in it. Both sides reduce to `true`. There is
no need to look at `b`, just as there was no need to inspect
the contents of the stack in chapter 1.

## A second timeout

Suppose the phone is particularly unlucky. It sends the request,
waits, retries, waits, and finally sends a third copy. Our
promise mentions two copies. Can we use it for three?

Let's make this a little harder. The engineer writing the
retry code is on a different team. All they know about the
operation is that someone has supplied evidence of `repeatable f`.
They can't open up its definition.

```lean
theorem three (f : Bool → Bool) (safe : repeatable f)
    (b : Bool) : f (f (f b)) = f b := by
  rw [safe b]
  trace_state
  exact safe b
```

The output comes from `trace_state`. It's a snapshot taken
*between* the two steps of a successful proof. Above the goal
are our local ingredients. There is a function `f`, evidence
called `safe` and the starting state `b`.

The new tactic is `rw`, short for rewrite. Think of one
equality as a license to substitute. The proof `safe b` says
that `f (f b)` equals `f b`. Look for that exact double call
inside the triple call. It's the inner two. Replace them by a
single call. The outer call stays put.

That leaves the goal in the snapshot. It's the very equality
we just used. So `exact safe b` finishes the job. You can use
a proof as many times as you like.

If you read code by following values, try reading this proof
by following parentheses. Start at `b` and work outward. Two
sets of parentheses collapse to one, then the same thing
happens again. We could do it for four calls. Chapter 5 will
give us a way to deal with an arbitrary number of repetitions.

## Paying for a stronger interface

The two teams can now meet. One hands over the operation and
its evidence. The other hands back a guarantee for three
deliveries, for any initial state.

```lean
example (b : Bool) : mute (mute (mute b)) = mute b := by
  exact three mute mute_ok b
```

There's a small experiment you can do with this interface.
Imagine handing the retry team a new operation that permanently
turns notifications back on. You owe them a new two-call
proof. Who has to revisit the three-call proof? Nobody. Its
only contact with the operation was through `safe`.

Now imagine handing over `toggle` instead. The first thing
the team needs is evidence that `toggle` is repeatable.
Applying that evidence to `false` would give exactly the
equality we refuted at the start. We can say why the handoff
can't happen before looking at a single line of the retry
loop.

It may seem extravagant to write a reusable theorem for a bit.
Try changing the job of the server just slightly. Every time
it handles a request it also increments a counter for the
support team. After two deliveries the bit agrees with the
one-delivery result. The counter differs by one.

Did the proof break? Look at the type of `f`. The only observable
state in this model is one Boolean. To ask about billing, audit
logs or counters we'd need to include those observations in
the question. We might choose to compare only the settings and
deliberately allow two audit entries. Spell out which comparison
you intend before approving a retry.

There is a subtler problem even if we stick to a bit. On the way
home you unmute the thread on your laptop. Then a delayed copy
of the phone's old mute request arrives. The thread goes silent
again. In our formula the two occurrences of `f` sit right next
to one another. A different request slipped between them.

So we have a useful guarantee with a precise shape. We know what
happens to consecutive copies of the same operation. To move
one request past a different request we'll need a second law.
We'll meet it in chapter 4.

## Summary

- An operation is idempotent when applying it twice has the same effect as applying it once.
- A hypothesis can supply a law about a function whose body we can't see.
- Rewriting substitutes equals inside a larger expression.
- A retry guarantee depends on which state we observe and what can happen between deliveries.

## Exercises

1. Starting with a muted thread, does `toggle` satisfy the two-call law for that one input?
2. Is a function that leaves its input untouched idempotent? Would it make a useful mute request?
3. If we rewrote the outer pair of calls first, which argument would we give `safe`?
4. Give a sequence of three requests that defeats a delayed retry.
