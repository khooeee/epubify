# Two writes in flight

```{.lean .hide}
-- 04. Two writes in flight
```

The settings service has a new feature. A phone can save changes
to several threads in one request. A worker takes the batch
apart and runs each write separately. Sometimes the second write
finishes first.

Suppose you muted the lunch thread and switched the cycling
thread back on. Would you wait for both writes to finish in the
order you made them? Probably not. Suppose instead you muted
the lunch thread, changed your mind, and switched it back on.
Now the order is the whole point.

Let's give the worker a precise rule for when it can exchange
two writes.

## A store you can ask questions of

Our interface has one query. Hand it a key, get back a value
or an indication that the key is missing. That's enough to
describe a store as a function.

```lean
abbrev Store := String → Option Bool

def emptyStore : Store := fun _ => none
```

An `abbrev` gives a type or expression a convenient short name.
The word `fun` introduces a function with no name of its own.
Here every possible query to the empty store gets the same
answer. In particular there is no need to enumerate all strings
or allocate space for them.

A write constructs another function. It remembers the old
store and the key and value we handed it. When a reader asks
a question, it checks whether the question concerns the new
write. If so, answer directly. Otherwise ask the old store.

```lean
def put (s : Store) (key : String) (v : Bool) : Store :=
  fun q => if q = key then some v else s q
```

The condition `q = key` is a proposition. Comparing strings
is decidable, so an `if` can use it. A function that returns
another function takes a little getting used to. Count the
arguments in this next call. The first three build a store.
The fourth queries it.

```lean
#eval put emptyStore "lunch" false "lunch"
#eval put emptyStore "lunch" false "cycling"
```

You could implement this particular store with a chain of
wrappers around a function. With a million writes, an unlucky
query would pay for a million comparisons. We'll care about
better representations in chapter 6. For now the point of
the model is that it says exactly what a reader can see.

## What changes?

Before tackling two writes, list the obligations of one. A
reader asking for the new key must see the new value. This is
often called a read-after-write law.

```lean
theorem readHere (s : Store) (k : String) (v : Bool) :
    put s k v k = some v := by
  simp [put]
```

The tactic `simp` simplifies the goal using facts the system
has marked as useful simplifications. The brackets add our own
instructions. Here we ask it to expand `put`. The comparison
is now a key against itself. Simplification can settle that
comparison and choose the first branch.

Imagine a particularly cheap store that forgets every old key
when a new one arrives. It passes that theorem. We need to say
what happens to all the *other* keys too.

```lean
theorem readAway (s : Store) (k q : String) (v : Bool)
    (different : q ≠ k) :
    put s k v q = s q := by
  simp [put, different]
```

Here `different` is a **hypothesis**. A caller who wants to use
this theorem must supply evidence that the two keys differ.
Inside the proof we're free to use that evidence. In particular
`simp` can settle the comparison even though neither string is
known.

A well-chosen hypothesis often marks the difference between
a useful guarantee and a false one. An impossible hypothesis
can also make any guarantee look good. Keep a concrete example
of inputs that satisfy each hypothesis in mind. The two thread
names will do nicely.

## Comparing two functions

The worker wants an equality between whole stores. How do you
compare two functions? They may have been built in different
orders. They may even run at different speeds. At this interface
we can ask whether they give the same answer to every question.

**Function extensionality** lets us prove an equality of
functions that way. The tactic `funext q` changes our task.
It gives us an arbitrary query `q` and asks us to prove that
the answers agree.

Let's use it first on something smaller. Writing a key twice
should give the same store as keeping just the last write.

```lean
theorem lastWins (s : Store) (k : String) (a b : Bool) :
    put (put s k a) k b = put s k b := by
  funext q
  by_cases hit : q = k
  · simp [put, hit]
  · simp [put, hit]
```

The tactic `by_cases` asks a yes-or-no question about a
proposition. In the first branch `hit` says the query equals
the key. In the second it says the query differs. Each raised
dot starts the proof of one goal. In either branch, the new
fact is just what the simplifier needs.

If the query hits the key, both versions deliver `b`. If it
misses, both versions pass the query all the way through to
`s`. We never needed to know the answer `s` would give.

## The worker's rule

Now choose two distinct keys, `p` and `q`. The left store
writes `p` first. The right store writes `q` first. We'll use
`k` for the arbitrary key a reader asks about.

```lean
theorem exchange (s : Store) (p q : String)
    (a b : Bool) (apart : p ≠ q) :
    put (put s p a) q b = put (put s q b) p a := by
  funext k
  by_cases hit : k = p
  · simp [put, hit, apart]
  · simp [put, hit]
```

Pause at the last line. Did we forget to check whether `k`
equals `q`?

In the first branch the query is about `p`. The hypothesis
`apart` tells us that the write to `q` leaves that answer alone.
Both return `some a`.

In the second branch we can ignore the write to `p` on both
sides. What remains is the same question about the same write
to `q`. Whether it hits or misses, the two answers already
agree. We can stop one question earlier than we might have
expected.

What would go wrong without `apart`? Put both writes at the
same key and choose opposite values. Ask the resulting stores
just one question.

```lean
def atLunch (a b : Bool) :=
  put (put emptyStore "lunch" a) "lunch" b "lunch"

#eval atLunch true false
#eval atLunch false true
```

One observation can refute a proposed equality of functions.
Proving that equality requires an argument for every observation.
The two directions have very different costs.

The direction of `exchange` matters when you read it as an
instruction for a worker. The expression furthest inside the
parentheses runs first. In `put (put s p a) q b` that's the
write to `p`. In the other expression the same write has moved
to the outside. All the arguments belonging to that write
travel together. Swapping just the two key names would put the
values on the wrong threads. The theorem would have very
different consequences if we misplaced even one letter.

## A scheduling decision

Our worker can use `exchange` to justify a swap of consecutive
writes to different keys. Repeated swaps can bring a run of
writes to one key together. Then `lastWins` can justify keeping
only the last one. That's the beginning of a batch optimizer.

There is a catch in the word “consecutive”. Imagine a read
that happens after the first write but before the second. It
can see a different intermediate state when we exchange them.
A client waiting for a notification after each write might
care about that difference too.

Our theorem compares the stores after both writes have taken
effect. It also assumes each write acts on the result of the
previous one. Two threads that read an old map, build separate
new maps and race to install them can still lose an update.
The server needs a way to realize one of the sequential orders
we just proved equivalent.

Later we'll use the same question about order for two branches
of a project. There, one branch can edit thousands of keys. The
trick will still be to pick one key and ask what it sees.

## Summary

- Read-after-write and preservation of other keys are separate obligations.
- `funext` turns equality of functions into equality at an arbitrary input.
- Distinct writes commute when we compare the final stores of two sequential runs.

## Exercises

1. Give two writes to the same key that can safely trade places.
2. What single query distinguishes a store that forgot an earlier key from one that kept it?
3. Why is `apart` unnecessary in the last branch of `exchange`?
4. Could a reader between two distinct writes tell the orders apart? Pick a starting store and a query.
