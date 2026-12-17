# A compiler for the night bus

```{.lean .hide}
-- 09. A compiler for the night bus
```

Under the plastic shell of the ticket machine is a much older
idea than the depot's expression trees. There's a stack of
numbers and a strip of instructions. The machine reads the strip
from left to right. Each instruction does a tiny job and hands
the stack on to the next one.

Our job is to turn any fare rule from chapter 8 into a strip
that leaves the right price on the stack. The first proof we'll
try has a surprising defect. We will ask for too little.

## The instruction set

Three instructions will do. Push a constant, push the current
fare, or take two numbers off the stack and push their
difference. Each instruction is a value of a new type.

```lean
inductive Op where
  | push (x : Nat)
  | readFare
  | sub
  deriving Repr
```

The machine keeps the top of the stack at the head of a list,
just like our editor. It can run out of numbers. A strip that
begins with subtraction and an empty stack is a perfectly good
list of instructions, but it doesn't describe a successful run.
We use `none` for that failure.

```lean
def runCode (n : Nat) :
    List Op → List Nat → Option (List Nat)
  | [], s => some s
  | .push x :: k, s => runCode n k (x :: s)
  | .readFare :: k, s => runCode n k (n :: s)
  | .sub :: k, b :: a :: s => runCode n k ((a - b) :: s)
  | .sub :: _, _ => none
```

The variable `k` stands for the instructions still to come.
Every recursive call consumes one instruction. If there are
none left, the machine succeeds with whatever stack it has.
Look at the order of the two names in the subtraction branch.
The right operand `b` arrives last, so it's on top. The machine
must reach below it to find the amount `a` to subtract from.

Imagine that we accidentally wrote `b - a`. Examples with
equal inputs would still look fine. Pick operands that differ,
and ask for the answer in both orders.

```lean
#eval runCode 0 [.push 9, .push 4, .sub] []
#eval runCode 0 [.push 4, .push 9, .sub] []
#eval runCode 0 [.push 9, .sub] []
```

Notice the difference between a successful zero and a failure.
A passenger can legitimately ride free. A broken instruction
strip is a different sort of event.

## Writing a strip from the end

To compile a subtraction, we want instructions for the left
expression, then instructions for the right, then a subtract.
We could concatenate three lists. In a deep tree we'd spend
a lot of time traversing lists we just made.

Instead give the compiler the part of the strip that should
come *after* the expression. Ask it to put the new instructions
in front of that part. To compile a complete program, pass
an empty tail.

```lean
def emit : Price → List Op → List Op
  | .lit x, k => .push x :: k
  | .fare, k => .readFare :: k
  | .less a b, k => emit a (emit b (.sub :: k))
```

Read the final line starting with `k`. Put a subtraction in
front of the remaining work. Ask `emit b` to put the right
child in front of that subtraction. Finally put the left child
in front of everything. The innermost constructor schedules
the last operation.

Let's see what gets sent to the bus before and after folding
our promotion.

```lean
#eval emit offer []
#eval emit (foldPrice offer) []
#eval runCode 11 (emit offer []) []
```

Follow the longer strip by hand. The machine pushes eleven,
then nine, then four. The first subtraction consumes four
and nine, leaving a five sitting on top of the eleven.
The second consumes both, leaving the price of the trip.
There was a moment when the discount calculation needed the
machine to keep the original fare safe underneath it.

Remember that moment. It's about to cause trouble.

## A promise that almost works

An empty strip after our program. An empty stack before it.
A stack containing just the right answer when it finishes.
This is the theorem a customer might want. Let's do induction
on the expression and open the compiler in the subtraction
case. We'll deliberately stop there to read the goal.

```{.lean .error}
example (n : Nat) (e : Price) :
    runCode n (emit e []) [] = some [cost n e] := by
  induction e with
  | lit x => rfl
  | fare => rfl
  | less a b ha hb =>
    rw [emit]
```

The proof state may print `a.less b` for `Price.less a b`.
In the last line, look inside the call to `emit a`. The
compiler has given it a nonempty tail. But our induction
hypothesis `ha` only knows about `emit a []`. No rewrite
can make those two match.

Suppose we fixed just that problem. After running the left
child, the right child would have the value of the left one
on its stack. The hypothesis `hb` expects an empty stack.
There's the eleven we had to keep safe.

Often a proof attempt fails exactly where a function is used
in a richer setting than its specification imagined. Here
the compiler uses itself inside a larger program. Let's write
the promise the recursive calls actually need.

## A stronger contract

Give the compiler *any* remaining strip `k`. Give the machine
*any* starting stack `s`. Running the compiled expression
followed by `k` should behave exactly as though we had worked
out the expression's value ourselves, pushed that one number
onto `s` and run `k` from there.

Take a moment to read the right side of this equality. It
makes no claim that the remaining instructions are safe.
It tells us what state they get to start from.

```lean
theorem emitMore (n : Nat) (e : Price) (k : List Op)
    (s : List Nat) :
    runCode n (emit e k) s = runCode n k (cost n e :: s) := by
  induction e generalizing k s with
  | lit x => rfl
  | fare => rfl
  | less a b ha hb =>
    rw [emit, ha, hb]; rfl
```

The word `generalizing` is doing important work. Without it,
the induction hypotheses would talk about the particular
`k` and `s` that happened to be in scope when we began.
With it, each hypothesis works for a fresh choice of the two
arguments. The fare `n` stays fixed throughout the trip.

Walk through the last line with the machine in mind.

1. Open `emit`. The left child gets the code for the right
   child, the subtraction and the rest of the strip as its tail.
2. Rewrite with `ha`. This removes the code for the left
   child and leaves its value on top of the old stack.
3. Rewrite with `hb`. Its starting stack now includes that
   value. Its tail starts with the subtraction. The right
   value lands on top of the left one.
4. The subtraction instruction can run by definition. The
   new top is exactly the interpreter's value for the parent.
   Both sides continue with `k` over the same stack.

Here's a smaller window into the same argument. Watch the
first value waiting on the stack between rewrites.

```lean
example (n : Nat) (a b : Price) :
    runCode n (emit (.less a b) []) [] =
      some [cost n (.less a b)] := by
  rw [emit, emitMore]
  trace_state
  rw [emitMore]; rfl
```

This time there's no gap between the hypothesis and the job
we need it to do. The stronger statement made a shorter proof.

## The ticket we can issue

Set both extra parameters to empty lists. On the right side
of our stronger theorem, the machine has no work left. It
immediately returns a successful stack holding just the
interpreted price.

```lean
theorem compiled (n : Nat) (e : Price) :
    runCode n (emit e []) [] = some [cost n e] := by
  rw [emitMore]; rfl
```

This equality also rules out stack underflow for the complete
compiled program in our machine. Underflow returns `none`,
which can't equal a successful answer. That conclusion comes
along with the choice to model failure explicitly.

Now add the depot optimization. We could inspect every
instruction again. Instead apply the last theorem to the
folded tree and reuse the price guarantee from chapter 8.

```lean
theorem optimized (n : Nat) (e : Price) :
    runCode n (emit (foldPrice e) []) [] = some [cost n e] := by
  rw [compiled, foldCost]
```

Two rewrites cover the entire journey from the original rule
to the answer a simulated ticket machine delivers. Changing
the folding algorithm tomorrow would leave this argument
alone as long as its promise survived.

The actual bus has finite memory. Our stack is a list with
no fixed size limit, and `Nat` places no upper bound on a
fare. We haven't translated the instructions into bytes or
checked the plastic box's firmware. We've proved a relationship
between two executable definitions. That relationship now
gives us a target for testing the machine we can hold in
our hands.

## Summary

- A compiler proof compares executing the generated code with interpreting the source.
- Arbitrary remaining code and an arbitrary starting stack let the induction hypotheses fit the recursive calls.
- The optimizer and compiler guarantees compose through their shared interpreter.

## Exercises

1. Why would addition make it hard to spot a swapped pair of operands?
2. After the first rewrite with `ha`, what's underneath the left child's value?
3. If the remaining strip underflows, can `emitMore` still hold?
4. Which step turns the compiler theorem into a guarantee that a complete compiled fare rule cannot underflow?
