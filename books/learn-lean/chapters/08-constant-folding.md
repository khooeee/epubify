# A cheaper fare calculation

```{.lean .hide}
-- 08. A cheaper fare calculation
```

A town runs a night bus. The ticket machine knows the fare
for the trip when you tap your card. It also knows a peculiar
promotion. Riders get a credit of nine tokens, less a booking
fee of four. The machine knocks the resulting credit off the
fare. Nobody receives change if the credit exceeds the fare.

A machine at the depot sends out the rule each evening. A
thousand riders will make a thousand trips. How many times
should the fleet have to work out nine minus four?

We can do that part once at the depot. The interesting question
is whether we can write a program to do this for every rule
the depot might send, without changing what any rider pays.

## A language of three things

A rule can name a fixed amount, ask for the current fare, or
subtract one amount from another. Each of the two amounts in
a subtraction can be a rule in its own right. That last detail
lets us put a calculation inside a larger calculation.

```lean
inductive Price where
  | lit (n : Nat)
  | fare
  | less (left right : Price)
  deriving Repr
```

The word `inductive` introduces a type by listing the ways
to make a value of that type. Each line gives a constructor.
A literal carries a number. The fare needs no extra information.
A subtraction carries two smaller expressions. Think of them
as the left and right children of a tree.

Lists had one recursive position, the tail. A tree can have
two. This will change both the program we write and the evidence
we get to use when we prove something about it.

Here's the evening promotion in our language. The leading dots
are a convenience. The expected type tells the system to look
for `Price.less`, `Price.fare` and `Price.lit`.

```lean
def offer : Price := .less .fare (.less (.lit 9) (.lit 4))
```

Start at the outermost subtraction. Its left child asks for the
trip fare. Its right child is another subtraction, with nine
on the left and four on the right. The parentheses preserve
that grouping. Moving them would change the deal.

## A meaning for every rule

So far we have a way to write programs down. What does it
cost to ride the bus? Let's write the interpreter. It receives
the current fare `n` and walks the tree, turning each node into
a natural number.

```lean
def cost (n : Nat) : Price → Nat
  | .lit k => k
  | .fare => n
  | .less a b => cost n a - cost n b

#eval cost 11 offer
#eval cost 3 offer
```

Subtraction on natural numbers stops at zero. For the short
trip, the credit exceeds the fare. Our choice of arithmetic
expresses the rule about change. If the town starts carrying
unused credit forward, we'll have to revisit this choice.

We now have something separate to judge a new program by.
Give both versions the same fare. Run the same interpreter on
both. Compare the two numbers. The trees themselves can look
quite different.

## One small optimization

A compiler writer calls the trick we're about to use **constant
folding**. When both sides of a subtraction have known values,
replace the whole subtraction by a single literal. Otherwise,
rebuild it with both children intact.

```lean
def joinPrice : Price → Price → Price
  | .lit a, .lit b => .lit (a - b)
  | a, b => .less a b

#eval joinPrice (.lit 9) (.lit 4)
#eval joinPrice .fare (.lit 5)
```

The first matching pattern wins. This ordering matters because
the second pattern can match absolutely any pair. The name
`joinPrice` is a reminder that we're building a new expression
out of two pieces. We are still at the depot. The actual fare
for tonight's first passenger is unknown.

We want to catch constant expressions buried several levels
deep. First simplify the left child and the right child. Then
use the helper to put them back together.

```lean
def foldPrice : Price → Price
  | .lit k => .lit k
  | .fare => .fare
  | .less a b => joinPrice (foldPrice a) (foldPrice b)

#eval foldPrice offer
```

This walk is called a postorder traversal. By the time we reach
a subtraction, each child has already had its chance to turn
into a literal. A whole hillside of fixed arithmetic can shrink
to a single number.

Try a credit of nine less four, with another two deducted from
the credit. Look at the outermost operation before doing any
work. Only its right child is a literal. A single check at
the top would walk right past an opportunity.

```lean
def credit : Price :=
  .less (.less (.lit 9) (.lit 4)) (.lit 2)

#eval foldPrice credit
```

## The local promise

Our helper has two possible behaviors. It might precompute a
subtraction or leave that subtraction for later. Either way,
interpreting the result must give the difference between the
two original values.

```lean
theorem joinCost (n : Nat) (a b : Price) :
    cost n (joinPrice a b) = cost n a - cost n b := by
  cases a <;> cases b <;> rfl
```

Imagine a grid. The rows record the three possible shapes of
the first expression. The columns record the shapes of the
second. The double case analysis creates one goal for each
square.

In the literal-literal square, both sides compute the same
subtraction at different times. In each of the other eight
squares, the helper produces a subtraction node. The interpreter
immediately takes it apart again. In every square `rfl` can see
the two sides agree.

That's the only place in the proof where we'll need to know
how the helper chooses an optimization. Tomorrow we could
teach it that subtracting zero leaves a value unchanged. We'd
have to check that new branch here. The promise to callers
could stay exactly as it is.

## Covering every tree

Pick an arbitrary fare and an arbitrary rule. We want to
compare the cost of the folded rule with the cost of the
original. For a literal or a fare lookup, folding leaves
the expression untouched.

For a subtraction we have two smaller trees. Imagine someone
has already guaranteed that folding either one preserves its
value. What remains?

```lean
theorem foldCost (n : Nat) (e : Price) :
    cost n (foldPrice e) = cost n e := by
  induction e with
  | lit k => rfl
  | fare => rfl
  | less a b leftIH rightIH =>
    simp only [foldPrice, joinCost, cost, leftIH, rightIH]
```

The line for `less` names four things. First come the two
expressions `a` and `b`. Then come `leftIH` and `rightIH`,
the two induction hypotheses. Each concerns one child at the
very same fare `n`.

Here's the path through that last line. Open `foldPrice` at
the parent. What used to be a subtraction is now a call to
`joinPrice` on two folded children. Use `joinCost` to turn the
cost of that call into a difference of costs. Each induction
hypothesis lets us remove a fold from one of those costs.
The right side of the goal opens by the definition of `cost`
and delivers precisely that difference.

This is **structural induction** again. Every recursive field
in the constructor gave us a smaller theorem. The nine squares
are gone. We settled them locally so the argument about trees
could concentrate on how the pieces fit together.

## The empty optimization

Would you accept an optimizer that always returned its input
unchanged? It would satisfy our theorem on every rule. The
tickets would come out right. The thousand machines would
still each subtract four from nine.

One way to ask for more is to count the subtraction nodes in
each tree. Require that the count never increase, and that it
fall whenever there's a subtraction of two literals. Even that
would be a claim about the amount of arithmetic written down.
What the hardware actually spends depends on the instructions
we send it.

Our next job is to translate these trees to instructions a
much simpler machine can run. We already have an advantage.
When a question about the price of a ticket comes up, we can
always go back to the single little function `cost`. It will
serve as the specification for the machine too.

## Summary

- An interpreter assigns a meaning to every expression in a small language.
- Constant folding evaluates known subexpressions before the trip.
- A local preservation lemma keeps the induction over trees short.
- Preserving a price and reducing the work needed to compute it are different claims.

## Exercises

1. What does `offer` charge for a trip with a fare of four? Which choice of type makes this happen?
2. Why visit the children before trying to fold their parent?
3. If a new constructor added three smaller prices together, how many induction hypotheses would its branch get?
4. Would replacing every occurrence of `fare` by a literal eleven pass a test of `offer` with fare eleven? Find a better test.
