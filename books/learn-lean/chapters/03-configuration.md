# Who turned the bell back on?

```{.lean .hide}
-- 03. Who turned the bell back on?
```

A week after the retry fix, the bell is ringing again. The thread
is muted in the desktop app. Your phone, which ought to follow
the same setting, sings every time anyone posts a reply.

Support sends you three settings. Notifications are on by default.
You switched them off for this workspace. On the phone you left
the field blank.

The phone team recently moved some work to startup. They combine
two layers of settings into a single value and cache it. Did
moving the parentheses change the answer?

## A hole in the middle

Use `true` for notifications on and `false` for off. This time we
have three possibilities at each layer. We can request on, request
off, or leave the choice to a lower layer. The `Option` type
from chapter 1 fits beautifully.

The more specific setting goes on the left. If it's missing,
consult the one on the right. Otherwise keep the value, even if
it's an explicit request for silence.

```lean
def prefer : Option Bool → Option Bool → Option Bool
  | none, low => low
  | some b, _ => some b
```

A chain of arrows associates to the right. Supply one setting
and you have a function waiting for the other. Supply both and
you have a setting. In the patterns below the type, a comma
separates the two inputs. The underscore matches anything.

Let's replay the support ticket. The phone has no opinion, the
workspace is quiet, and the default is noisy.

```lean
def phone : Option Bool := none
def workspace := some false
def fallback := some true

#eval prefer phone (prefer workspace fallback)
#eval prefer (prefer phone workspace) fallback
```

In the first expression the phone can cache the workspace
decision together with the default. In the second it can cache
the local decision together with the workspace setting. Each
cache has a different set of reasons to go stale. Assume for
now that it has the current inputs.

Both groupings get the ticket right. What about a different
set of settings? There are three choices at each of three
layers. We could lay out a table with twenty-seven rows. Let's
see how far we can get by leaning on the program's shape.

## When computation waits

The property that lets us move parentheses without changing
a result is **associativity**. We keep the order of the three
inputs fixed throughout. Here's a first attempt to prove it.

```{.lean .error}
example (a b c : Option Bool) :
    prefer (prefer a b) c = prefer a (prefer b c) := by
  rfl
```

The two expressions look very much alike. Why couldn't the
checker just work out the result as it did for our stack?

In chapter 1 the input to `undo` came from `save`. That gave
us a list with a known first element. Here the outer call on
the right wants to know which shape `a` has. On the left we
must work out `prefer a b` first. That call also wants to
know the shape of `a`. The two computations are waiting for
the same piece of news.

This kind of failure is a clue. Look for the input that would
let a blocked computation take one step. Ask the proof assistant
to consider each possible shape of that input separately.

```lean
theorem regroup (a b c : Option Bool) :
    prefer (prefer a b) c = prefer a (prefer b c) := by
  cases a with
  | none => rfl
  | some flag => rfl
```

The tactic `cases` creates one goal for each way the value
could have been made. Each bar introduces a branch. Inside the
second branch `flag` names an arbitrary Boolean. Nobody has
told us whether it is true.

Walk the branches yourself. If `a` is missing, the left inner
call passes `b` through and the left side becomes `prefer b c`.
The right outer call passes its second argument through. That
second argument is already `prefer b c`. They meet.

If `a` holds a flag, the left inner call picks it up, and the
outer call keeps it. The right outer call picks it up straight
away. Nothing depends on the flag's value. We don't need a
second `cases` for `flag`, or any cases for `b` and `c`.

We just replaced twenty-seven rows with two short arguments.
There's a reason this saving will grow. We could put a whole
file of settings inside `some`. As long as the rule chooses a
whole file without inspecting it, the same reasoning works.

## The missing neighbor

One small law comes free. Putting a missing setting on the left
always gives us the original value. Putting it on the right
ought to do the same. The proofs have different shapes.

```lean
theorem skipLeft (a : Option Bool) :
    prefer none a = a := by
  rfl

theorem skipRight (a : Option Bool) :
    prefer a none = a := by
  cases a <;> rfl
```

The punctuation `<;>` applies the tactic on its right to every
goal created by the tactic on its left. This is the compact
form of two identical branches. It will save us some space
when several small cases have the same ending.

The difference between the proofs tells us which argument
the function inspects first. The first proof starts with all
the information it needs. The second needs to be told where
to look. A law can be true in both directions even when the
computation has a distinct preference for one.

## Moving a cache

The desktop client now has a fourth layer. A temporary choice
for a single window takes priority over the regular local
setting. The team wants to cache the top two choices together
and the bottom two together. The existing calculation starts
at the very bottom, pairing each choice with the answer below
it.

We already have the theorem we need. A whole pair of settings,
once combined, is itself a setting. Use that pair as the third
argument of our law.

```lean
theorem twoCaches (a b c d : Option Bool) :
    prefer (prefer a b) (prefer c d) =
    prefer a (prefer b (prefer c d)) := by
  exact regroup a b (prefer c d)
```

It's easy to miss that last move when you read a theorem
as a claim about three boxes on a screen. The argument
`c` in `regroup` could have come from anywhere. It can stand
for a company default or the result of a long chain of
decisions made on the server. All that matters to this
proof is that the result has the right type.

A table of cases for the original three layers would have
been a perfectly respectable way to check the law. Here
we get to treat the proof itself as a piece of reusable code.

## Order still matters

Back to the ticket. The new code caches two settings and gives
the cached value a name. A reviewer reads the call as “start
with defaults, then apply overrides”. See what happens if that
reader puts the default first.

```lean
#eval prefer fallback (prefer phone workspace)
```

There it is. The cache can be perfectly fresh and still produce
a noisy phone. Changing the order is a different operation
from moving parentheses. The law allowing an exchange of two
arguments is called **commutativity**. This operation doesn't
have it. Two opposing explicit settings already supply a
counterexample.

```lean
example : prefer (some true) (some false) ≠
    prefer (some false) (some true) := by
  decide
```

There's one more trap for the cache. Suppose a user leaves two
upper layers blank. What should go in the cache? Store `none`
and the default remains free to change. Store today's resolved
default as an explicit choice and the next change to company
policy may never reach this phone.

To prove a cache correct over time we would need to describe
the events that refresh it. For a code review today, we can
approve the regrouping, check the order and ask exactly what
gets stored when both inputs are blank. Those are three
separate questions. Only the first is settled by `regroup`.

## Summary

- An explicit false value can carry a decision that an absent value leaves open.
- Case analysis supplies the shape a computation needs to continue.
- Associativity permits regrouping while preserving the order of the inputs.

## Exercises

1. With three missing layers, what does each grouping return?
2. In the second branch of `regroup`, why can `flag` stay unknown?
3. Does preferring the first explicit setting satisfy `prefer a a = a`? How many cases would you try?
4. Suppose a fourth, lowest layer changes. Which grouping of the first three layers could you still reuse?
