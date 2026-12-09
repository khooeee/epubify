# Gates

A **gate** is an operation that changes qubits without measuring
them. You have met two: `X` flips a qubit, and `H` makes a
superposition. This chapter adds two more, `Z` and `CNOT`, and with
them a second way of looking at a qubit.

These four gates are almost everything error correction needs.

## Two ways to look at a qubit

`M` measures a qubit in what is called the **Z basis**. Think of it
as asking "are you 0 or 1?". There is a second question you can ask,
measured with `MX`, in the **X basis**. It also answers 0 or 1, but
it is asking about a different property of the qubit.

The two questions are linked in a strange way. When one answer is
certain, the other is completely random. A fresh qubit is certain in
the Z basis, so asking it the X question gives a coin toss:

```python
sample(stim.Circuit("MX 0"))
```

The `H` gate swaps the two questions. After `H`, the X answer is
certain and the Z answer is random:

```python
sample(stim.Circuit("""
    H 0
    MX 0
"""))
```

Always 0. The qubit we called "an even mix" in chapter 2 is, seen
from the X side, perfectly definite. Superposition depends on which
question you ask.

We will call these the **Z view** and the **X view** of a qubit.

## The Z gate flips the other view

`X` flips the Z view: it turns 0 into 1. The `Z` gate does the same
job for the X view. Look at a qubit in the Z view, and `Z` seems to do
nothing at all:

```python
sample(stim.Circuit("""
    Z 0
    M 0
"""))
```

But look in the X view, after an `H`, and `Z` flips the answer every
time:

```python
sample(stim.Circuit("""
    H 0
    Z 0
    MX 0
"""))
```

This is a big deal for error correction. A qubit can suffer an `X`
error, which flips its Z view, or a `Z` error, which flips its X
view. A **bit flip** and a **phase flip**. Classical bits only ever
suffer the first kind. A quantum code must catch both.

There is also a `Y` gate. It flips both views at once. As far as
errors go, a `Y` is just an `X` and a `Z` happening together.

## CNOT: the two-qubit gate

`CNOT`, short for controlled-NOT, acts on two qubits: a **control**
and a **target**. If the control is 1, it flips the target. If the
control is 0, it does nothing.

Stim lists the control first, then the target. Here the control is
qubit 0, which we flip to 1 first:

```python
sample(stim.Circuit("""
    X 0
    CNOT 0 1
    M 0 1
"""))
```

Both qubits read 1. The control stayed 1, and it flipped the target.
Without the `X`, both would read 0.

In this view, `CNOT` copies the control's value onto a target that
starts at 0. That copying trick is how we will check qubits without
measuring them.

## Drawing circuits

Stim can draw a circuit as text. Time runs left to right. Each qubit
is a line. `@` marks a CNOT's control, and `X` its target:

```python
cnot = stim.Circuit("""
    X 0
    CNOT 0 1
    M 0 1
""")
print(cnot.diagram("timeline-text"))
```

`rec[0]` and `rec[1]` name the first and second entries in the
measurement record, from chapter 2.

## Many qubits at once

An instruction can act on several qubits. `H 0 1 2` applies `H` to
each of three qubits. Two-qubit gates take their targets in pairs, so
`CNOT 0 1 2 3` means "CNOT from 0 to 1, then CNOT from 2 to 3".

Stim also accepts `CX` as another name for `CNOT`. Generated circuits
use `CX`, so you will see both.

## Gates you won't need

Real quantum computers use more gates, including rotations by any
angle. Stim supports only a special family, the **Clifford gates**,
which includes `H`, `X`, `Y`, `Z`, `CNOT` and a few others. Chapter 5
explains why that limit is what makes Stim fast, and why error
correction can live within it.

## Summary

- `M` asks the Z question, "0 or 1?". `MX` asks the X question.
  When one is certain, the other is random.
- `H` swaps the Z view and the X view.
- `X` flips the Z view. `Z` flips the X view. `Y` flips both.
- Errors come as bit flips (`X`) and phase flips (`Z`). Quantum codes
  must catch both.
- `CNOT` flips its target when its control is 1. In the Z view, it
  copies the control onto a fresh target.

## Exercises

1. What does `H 0`, `Z 0`, `H 0`, `M 0` print? Think about what each
   `H` does to the views.
2. A qubit suffers a `Z` error, then is measured with `M`. Does the
   measurement notice? What if it is measured with `MX`?
3. What does `X 0`, `X 1`, `CNOT 0 1`, `M 0 1` print?
4. Why is a phase flip a new problem that classical error correction
   never had to solve?
