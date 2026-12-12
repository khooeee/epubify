# Appendix B: Answers {.unnumbered}

## Chapter 1 {.unnumbered}

1. About ten thousand: ten million times one in a thousand.
2. Physical error rates are set by physics and materials. Getting
   from one in a thousand to one in a billion by engineering alone is
   far out of reach. Error correction gets there by adding qubits.
3. Any two of: you can't look at a qubit without changing it, you
   can't copy one, and qubits suffer phase flips as well as bit
   flips.
4. A general simulator's memory doubles with every qubit. Stim's
   shortcut needs a table that grows only with the square of the
   number of qubits.

## Chapter 2 {.unnumbered}

1. Always 0. The two flips cancel.
2. Always 1. The two `H` gates cancel, leaving just the `X`.
3. Two `H` gates in a row always give 0. Two coin flips would still
   be random.
4. Measuring collapses superpositions, destroying the very
   information we wanted to protect.

## Chapter 3 {.unnumbered}

1. Always 1. The first `H` moves the qubit to the X view, `Z` flips
   it there, and the second `H` brings that flip back into the Z
   view. `H`, `Z`, `H` together act like `X`.
2. `M` doesn't notice: a `Z` leaves the Z view alone. `MX` doesn't
   help either here. A fresh qubit's X view is already random, and
   flipping a coin toss leaves a coin toss. A phase flip only shows
   when the X view was certain beforehand.
3. `10`. Qubit 0 is 1, so the CNOT flips qubit 1 from 1 back to 0.
4. Classical bits have only one view. There is nothing for a phase
   flip to flip.

## Chapter 4 {.unnumbered}

1. 1. The pair always agrees.
2. The helper reads 1, the same as for an error on qubit 0.
3. The helper reads 0: the pair agrees again. In fact, flipping both
   qubits of a Bell pair swaps 00 and 11, which leaves the pair
   exactly as it was.
4. A parity check tells you the pair disagrees. That looks the same
   whichever qubit flipped.

## Chapter 5 {.unnumbered}

1. `+Z_` and `+_Z`.
2. `+XX` becomes `-XX`. The `Z` on qubit 1 clashes with the `X`
   there. `+ZZ` doesn't change.
3. Yes. They clash at both qubits, an even number.
4. Both signs flip: `-XX` and `-ZZ`. A `Y` clashes with both `X`
   and `Z`.
5. It needs `T` gates, which are not Clifford gates. Stim's table
   can't represent the states they make.

## Chapter 6 {.unnumbered}

1. About 50%. Without `H`, the qubit's X view is random, and a phase
   flip can't make a coin toss more or less random.
2. Two thirds of 30%, which is 20%.
3. An even number of flips, including none, is always a little more
   likely than an odd number, as long as each flip is less likely than
   not. So the wrong answer never quite reaches half.
4. A noisy measurement, written `M(p)` in Stim.

## Chapter 7 {.unnumbered}

1. A flip on qubit 2 gives `11`. Flips on qubits 0 and 4 also give
   `11`, so the code "fixes" qubit 2 and all three end up flipped.
2. The left check sees qubit 2, and the right check sees both flips
   and cancels. The syndrome is `10`, which blames qubit 0. Fixing
   qubit 0 leaves all three flipped: the code has failed.
3. Four.
4. Measuring the data qubits collapses the superposition of 000 and
   111, which is the very thing the code protects.

## Chapter 8 {.unnumbered}

1. An old error would keep tripping the alarm every round. Comparing
   with the previous round fires only when something changes, so
   each fault makes a small, local set of events.
2. Helper 3's detectors in rounds three and four.
3. Helper 3's detector fires once, in round two. Qubit 4 is the
   observable, so without correction the memory fails.
4. They check the data readout against the last round of checks. A
   helper that lies in the last round would otherwise light only one
   detector, and the readout that decides the observable would go
   unchecked.

## Chapter 9 {.unnumbered}

1. Helper 3 lied in round two. D3 is its detector in round two and
   D5 in round three.
2. The observable is qubit 4's final value. A flip on qubit 4 changes
   it. A flip on qubit 0 doesn't touch it.
3. Only the two outer ends. The detector the lines share is flipped
   twice and stays quiet.
4. A bug might skip a check or let one fault spread to several
   qubits. Either way, fewer errors can cross the code unseen.

## Chapter 10 {.unnumbered}

1. One data error on the qubit both helpers watch.
2. The decoder minimizes total weight. For that to mean "most
   likely", rare errors must cost more than common ones.
3. The event must connect to a boundary, and both are equally far
   away. One route flips the observable and the other doesn't, so the
   decoder is reduced to a guess.
4. All that matters is whether the final answer is right. If the
   decoder predicts a flip, we flip the answer.

## Chapter 11 {.unnumbered}

1. About 0.002%. Each step of two divides by about five, and
   distance 11 is three steps beyond distance 5.
2. So that chains of measurement errors in time must be as long as
   chains of data errors in space. Both kinds are tested fairly.
3. Barely. Just below threshold, Λ is close to 1, so each step in
   distance helps very little and the code would need to be huge.
4. More qubits and more rounds mean more errors. Above threshold,
   errors are so common that failing chains form faster than extra
   distance can stop them.

## Chapter 12 {.unnumbered}

1. 241: 121 data qubits and 120 helpers.
2. Two Z checks. A middle data qubit touches four squares, two of
   each kind, and a bit flip only clashes with the Z ones.
3. So that they commute. Otherwise measuring one would scramble the
   other's result.
4. A `Y` is an `X` and a `Z` together. The `X` part trips Z checks
   and the `Z` part trips X checks.
5. To change the stored value, a chain must cross from one edge to
   the opposite one. A cluster in a corner doesn't, and the decoder
   pairs up its events locally.

## Chapter 13 {.unnumbered}

1. To pin down a rate you need a fixed number of failures, about
   a thousand. The rarer the failures, the more shots that takes.
2. At 0.9% and 1.1%, where distance 3 fails less often.
3. It checks both kinds of error, with four-CNOT checks on noisy
   helpers. More operations mean more ways to fail, so the noise must
   be lower.
4. About 0.5%: five rounds at 0.1% each.

## Chapter 14 {.unnumbered}

1. Bigger. Each step helps less, so it takes more steps to reach the
   target.
2. If decoding falls behind, unprocessed rounds pile up without end.
   And some operations, such as using a magic state, must wait for
   the decoder's answer.
3. Λ grows, roughly doubling, because the hardware is further below
   threshold. Far fewer steps are needed, so the code, and its qubit
   count, shrinks a lot.
4. Perform `T` gates, which Clifford gates can't. With them, the
   machine can run any quantum algorithm.
