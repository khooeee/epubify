# Detector error models

A detection event is a clue. To act on clues, you need to know which
errors cause which clues, and how likely each error is. For our
little memory you could work that out by hand. For a real code, with
thousands of qubits and millions of possible faults, you can't.

Stim can. Give it a noisy circuit and it builds a **detector error
model**: a list of every independent error that can happen, how
likely it is, and exactly which detectors and observables it flips.
This list is the bridge between a circuit and a decoder.

## Asking Stim for the model

```python
dem = memory.detector_error_model()
print(dem)
```

The output is long, so the book shows the first lines. Each line is
one kind of error. Read `error(0.02) D0 D1` as: "with probability
0.02, an error happens that flips detectors D0 and D1." Detectors are
numbered in the order the circuit declares them, so D0 and D1 are the
two from round one.

Match each line to a fault from chapter 8:

- `D0` alone: qubit 0 flipped. Only helper 1 watches it.
- `D0 D1`: qubit 2 flipped. Both helpers watch it.
- `D0 D2`: helper 1 lied in round one. Its detector fires in rounds
  one and two. D2 is helper 1's detector in round two.
- `D1 D3`: helper 3 lied in round one.
- `D1 L0`: qubit 4 flipped. Helper 3 sees it, and so does the
  observable, which is qubit 4's final value. `L0` means "flips
  logical observable 0".

Then comes a `repeat` block. Stim noticed the middle rounds all look
alike and kept them folded, just as the circuit was. Inside,
`shift_detectors 2` moves the numbering on by one round each time.

## What Stim did

Stim found these lines on its own. For each place noise can strike,
it pushed the error forward through the circuit, using the rules from
chapter 5, and recorded which detectors and observables it flips.
Errors with identical effects get merged into one line, with their
probabilities combined.

That is a lot of work done for you. It also catches mistakes you'd
make by hand, such as forgetting that a CNOT spreads an error onto a
second qubit.

## Errors as a graph

Notice that every error in our model flips at most two detectors.
That lets us draw the model as a **graph**: each detector is a dot,
and each error is a line joining the two detectors it flips.

An error that flips only one detector, such as a flip on qubit 0,
joins its detector to a special dot called the **boundary**. Here is
the graph for our memory, with time running down:

```text
round 1:   B --- D0 --- D1 --- B*
                 |      |
round 2:   B --- D2 --- D3 --- B*
                 |      |
  ...           ...    ...
                 |      |
end:             D10    D11
```

Sideways lines are data errors. Up-and-down lines are measurement
errors. The starred lines on the right also flip the observable. The
last row has no sideways lines, because in our circuit no noise
strikes between the final check and the readout.

In a shot, each error lights up the two ends of its line, except that
two errors sharing a dot cancel each other there. So detection events
always appear at the ends of chains of errors. To guess what
happened, find a set of lines whose ends match the events. That
puzzle is called **matching**, and it is the subject of chapter 10.

## The code's real distance

Chapter 7 said a code's distance is the fewest errors that change the
stored value without tripping any alarm. In the graph, that is the
shortest path from the left boundary to the right one: it lights no
detectors, because every dot along the way is touched twice, and it
crosses a starred line once.

Stim finds that path for you:

```python
len(memory.shortest_graphlike_error())
```

Three errors: flip qubits 0, 2 and 4 in the same round. That matches
the distance we expected for three data qubits.

This check is more useful than it looks. A small mistake in a circuit,
such as a CNOT in the wrong order, can quietly lower a code's
distance. Researchers run this check on every new circuit.

## Why "independent errors" matters

The model treats every line as an independent coin flip. Each error
happens or doesn't, regardless of the others. That is what makes the
model small and fast to use.

Real noise has some correlations, and depolarizing noise has a twist:
a `Y` error is an `X` and a `Z` at once, so it can flip detectors from
two different kinds of checks. Stim handles this by splitting such
errors into graph-like pieces when you ask it to. You will see that
option, `decompose_errors=True`, when we decode.

## Summary

- A detector error model lists every independent error in a circuit,
  with its probability and the detectors and observables it flips.
- Stim builds it automatically by tracing each possible fault through
  the circuit.
- When each error flips at most two detectors, the model is a graph.
  Single-detector errors connect to a boundary.
- Detection events sit at the ends of chains of errors.
- The shortest undetectable path that flips an observable gives the
  code's true distance.

## Exercises

1. What does the line `error(0.02) D3 D5` mean in our memory?
2. Why is the line for a flip on qubit 4 marked with `L0`, but the
   line for a flip on qubit 0 is not?
3. Two neighbouring sideways lines both happen in round one. Which
   detectors light up?
4. Why would a circuit with a bug have a shorter undetectable path
   than intended?
