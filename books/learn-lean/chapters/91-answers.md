# Appendix B: Answers {.unnumbered}

## Chapter 1 {.unnumbered}

1. An empty stack returns `none`. A saved blank paragraph
   returns `some` with an empty string and the previous stack.
   The wrapper carries the distinction.
2. Saving and undoing one paragraph on an empty stack. There's
   no older paragraph to lose. Start with at least one older
   entry to catch the bug.
3. `save` always builds a nonempty list, even if the old history
   is empty. An arbitrary `past` could match either pattern.
4. Save the selection's two endpoints along with the text.
   If the direction of selection affects the next keystroke,
   remember which endpoint was active too.

## Chapter 2 {.unnumbered}

1. No. One call unmutes the thread. Two calls mute it again.
2. Yes. Doing nothing twice leaves the same state as doing
   nothing once. A noisy thread would stay noisy, so we still
   need a law about the state after one request.
3. Give `safe` the argument `f b`. The outer two calls collapse
   around that input, leaving the same two-call question.
4. Mute, unmute, then a delayed duplicate of mute. The last
   request undoes a more recent choice. The two mute calls
   were separated by a different operation.

## Chapter 3 {.unnumbered}

1. Both return `none`. Without an explicit setting there's
   nothing for either grouping to choose.
2. Seeing `some` is enough to make the choice. The operation
   returns the entire setting without asking which Boolean
   it carries.
3. Yes. Try the two shapes `none` and `some b`. In the first
   case both inputs are absent. In the second the first copy
   wins immediately.
4. Either grouping of the first three can be reused as long
   as those inputs are current and a missing result remains
   missing. Apply that cached result to the new fourth layer
   as the higher-priority choice.

## Chapter 4 {.unnumbered}

1. Two writes of `false` to the lunch key. Either order has
   the same last value.
2. Ask for a previously present key different from the most
   recent write. The forgetful store returns `none` instead
   of the old value.
3. In that branch the query misses `p`, so removing the
   `p` write on each side leaves the identical query of
   the `q` write.
4. Yes. Start empty and ask for the lunch key after one
   write. If lunch was first, the result is present. If
   cycling was first, lunch is still absent.

## Chapter 5 {.unnumbered}

1. The induction hypothesis gives the desired result for the
   tail. Case analysis alone just gives the head and tail.
2. Event four. The first reversal puts it last. The lemma
   brings it back to the front on the second reversal.
3. No. Try `[7, 7]`. If the function always removes duplicates,
   even the result of the second call can't contain two sevens.
4. Six. On the way out of the calls the left list lengths
   are zero, one, two and three.

## Chapter 6 {.unnumbered}

1. `[6, 9, 2]`. Reverse the back, then attach it to the front.
2. Four. The front can hold zero, one, two or three jobs.
   The remaining jobs must appear in reverse order on the back.
3. An empty front with two distinct jobs on the back, say
   `[2, 1]`. The correct first answer is one. A singleton
   would look the same backwards.
4. The second component of a successful answer must represent
   the tail. Leaving the first job in the queue violates that
   requirement. A physical printer making two copies from
   one successful pop would be outside the model.

## Chapter 7 {.unnumbered}

1. `[2, 9]` already meets both conditions. On `[9, 2]` the
   identity function preserves the elements but fails order.
2. No. Replace `[1, 5]` by `[2, 4]`. Both have length two
   and sum six. The replacement is ordered and loses both
   original deadlines.
3. The later slip would come first. The tail is sorted first.
   With a strict comparison the earlier slip walks past its
   equal instead of stopping in front of it.
4. Either branch uses exactly one new slip and every old one.
   The branch condition determines the position. Counting
   the slips doesn't require that position to be correct.

## Chapter 8 {.unnumbered}

1. Zero. Natural number subtraction stops at zero when the
   five-token credit is larger than the four-token fare.
2. Each child might become a literal. A parent that looked
   impossible to fold can then have two known operands.
3. Three, one for each recursive field. An ordinary field
   such as a fixed number carries no smaller expression.
4. Yes. Try fare nine instead. The real rule charges four.
   The version fixed at eleven still charges six.

## Chapter 9 {.unnumbered}

1. Addition gives the same sum in either order. Subtraction
   of nine and four gives different answers in the two orders.
2. The whole initial stack `s` remains underneath it. That
   includes partial answers computed for an enclosing expression.
3. Yes. The two executions can both fail in the remaining code.
   The equality includes the failure result.
4. Choose an empty remaining strip and an empty starting
   stack. The right side must then succeed with one price.
   Equality rules out `none` on the left.

## Chapter 10 {.unnumbered}

1. Both missing inputs produce `keep`. The new timetable
   survives untouched.
2. Take the old and new source to be `none` and the destination
   to be `some ""`. Replacement deletes a file the other person
   just created.
3. Yes. A permanently quiet patch leaves any destination alone.
   Reconstruction fails whenever the target differs from the
   base. The forward direction of `precise` fails there too.
4. The two states differ. If they were equal, the reverse
   direction of the equivalence would force `keep`, which is
   a different constructor.

## Chapter 11 {.unnumbered}

1. It would require one branch to be unchanged everywhere.
   On the bus site the unchanged branch switches between
   the timetable and the fares page.
2. Both leave the path absent. One replays the deletion onto
   the old file. The other applies a quiet patch to a file
   that's already gone.
3. Start at 23:10 and give both branches the same new time
   of 23:40. Neither equals the base there, yet either replay
   yields 23:40.
4. No. The proof treats strings as independent keys. A model
   of aliases would need to resolve paths to a shared identity
   or require a guarantee that aliases cannot occur.

## Chapter 12 {.unnumbered}

1. Both states differ from the absent base. The final case
   compares them directly, finds them equal and gives a clean
   addition.
2. The forward direction. A conflict from `nervous` tells us
   nothing about the three inequalities. Try three identical
   file states.
3. No. Both implications start with a false premise on that
   path. The separate theorem `quiet` covers it.
4. A conflict. Both versions differ from the base and from
   one another. The model has no smaller unit of comparison
   than a file.
5. At a minimum, a list of trips that run and a way to
   identify the trip each discount refers to. Then check
   that every discounted trip is still present. If offers
   are dated, compare the dates as well.
