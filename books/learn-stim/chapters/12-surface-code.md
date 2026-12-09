# The surface code

The repetition code has a blind spot: phase flips. A real quantum
memory must catch both bit flips and phase flips, and the most
popular way to do that is the **surface code**. It is the code
Google, and many others, run on their chips.

This chapter explains how it works, then builds and measures it with
the tools you already have.

## Two kinds of checks

The repetition code checks parities in the Z view, which catches
bit flips. To catch phase flips, we also need checks in the X view.
The trouble is that the two kinds of check must not disturb each
other.

Chapter 5 gave the rule. Two Pauli strings commute when they clash at
an even number of qubits. A Z check and an X check that share exactly
two data qubits clash twice, so they commute. Measuring one never
upsets the other.

The surface code arranges this on a grid. Data qubits sit at the
corners of squares. Each square holds a helper, which checks the four
data qubits at its corners. The squares alternate, like a
chessboard: Z checks and X checks. Neighbouring squares share an
edge, which is two data qubits, so every pair of checks commutes.

Here is the distance-3 version. Each `o` is a data qubit, and each
letter is a helper doing that kind of check:

```text
        X
    o-------o-------o
    |   Z   |   X   |  Z
    o-------o-------o
 Z  |   X   |   Z   |
    o-------o-------o
                X
```

Nine data qubits and eight helpers: four inside the squares and four
on the edges, which check just two data qubits each. That is 17
qubits in all. In general, a distance-`d` surface code uses `d × d`
data qubits and `d × d - 1` helpers.

## How it catches errors

A bit flip on a data qubit clashes with the Z checks around it. The
X checks don't notice. So the Z checks alone form a matching graph,
just like the repetition code's, but spread over a sheet instead of a
line.

A phase flip does the opposite. It clashes with the neighbouring X
checks, and the Z checks ignore it. So the X checks form a second,
separate matching graph.

A `Y` error is both, and lights up checks of both kinds. That is why
we asked Stim to decompose errors into graph-like pieces: it splits
each `Y` into its `X` part and its `Z` part, one for each graph.

## How the code fails

The stored value is spread over the whole grid. To change it without
tripping any check, errors must form a chain that crosses the grid
from one edge to the opposite one. Bit flips must cross one way,
phase flips the other. On a distance-`d` grid, either chain needs at
least `d` errors.

That is the surface code's secret. Its checks only ever involve
neighbours, so it fits on a flat chip where each qubit can only talk
to the qubits beside it. Yet fooling it takes a chain as long as the
grid is wide.

## Building one

Stim generates surface code circuits too. This helper uses the
standard research noise model from chapter 6: every gate, reset and
measurement is noisy at the same rate `p`, and data qubits also get a
dose of noise before each round:

```python
def surface(d, p):
    return stim.Circuit.generated(
        "surface_code:rotated_memory_z", distance=d, rounds=d,
        after_clifford_depolarization=p,
        after_reset_flip_probability=p,
        before_measure_flip_probability=p,
        before_round_data_depolarization=p)
```

"Rotated" names the layout drawn above, a compact version of the
original design. "Memory Z" means the experiment stores a value in
the Z view and checks it at the end. Both kinds of checks run either
way.

Let's confirm the shape:

```python
code = surface(3, 0.001)
qubits = len(code.get_final_qubit_coordinates())
print(qubits, code.num_detectors)
len(code.shortest_graphlike_error())
```

Seventeen qubits and 24 detectors. In the first round, only the four
Z checks have predictable results, because the data starts in the Z
view. Rounds two and three add eight detectors each, and the final
readout adds four more: 4 + 8 + 8 + 4. And the shortest undetectable
error has three parts, so the distance really is 3.

## Measuring it

Now the real experiment. A noise rate of 0.2% per operation is close
to today's best hardware. We measure three sizes and keep the results
for later chapters:

```python
rates = {}
for d in [3, 5, 7]:
    rates[d] = logical_error_rate(surface(d, 0.002))
    print(f"d={d}: {2*d*d - 1} qubits, {rates[d]:.3%}")
```

Bigger is better, and steadily so. Each step of two in distance
divides the failure rate by nearly three. The distance-7 code, 97
qubits, fails far less often than the 17-qubit one, even though it
has more than five times as many qubits for noise to strike, and
runs for more than twice as many rounds.

This is the result the field spent decades waiting for real hardware
to show. In late 2024, Google reported exactly this pattern on their
Willow chip, for distances 3, 5 and 7: each step cut the logical
error rate roughly in half. You have just simulated the same kind of
experiment.

## Summary

- The surface code uses Z checks to catch bit flips and X checks to
  catch phase flips, arranged like a chessboard.
- Neighbouring checks share two data qubits, so they commute and
  never disturb each other.
- A distance-`d` rotated surface code uses `2d² - 1` qubits.
- Fooling it takes a chain of at least `d` errors across the grid.
- It only needs neighbouring qubits to interact, so it suits flat
  chips.

## Exercises

1. How many qubits does a distance-11 rotated surface code need?
2. A bit flip strikes a data qubit in the middle of the grid. How
   many checks notice, and which kind?
3. Why must an X check and a Z check share an even number of data
   qubits?
4. Why does a `Y` error appear in both matching graphs?
5. Why can't errors fool the code by clustering in one corner?
