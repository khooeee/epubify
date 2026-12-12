# Qubits and measurement

A classical bit is 0 or 1, and you can look at it whenever you like.
A qubit is stranger. When you **measure** it, you always get 0 or 1.
But before you measure, it can be in states that are neither, and
the act of measuring changes it.

This chapter meets the qubit through experiments. We write tiny
circuits, run each one many times, and look at the results. No
formulas, just behaviour.

## A circuit is a list of instructions

Stim describes a quantum program as a **circuit**: a list of
instructions, run top to bottom. Each line names an operation and the
qubits it acts on. Qubits are numbered from 0, and every qubit starts
out as 0.

The simplest circuit measures qubit 0:

```python
circuit = stim.Circuit("M 0")
circuit
```

Stim echoes the circuit back. `M` means "measure". Measuring a fresh
qubit gives 0, every time.

## Running a circuit many times

Quantum results can be random, so one run tells us little. We run a
circuit many times and look at all the results. Each run is called a
**shot**.

Stim makes this fast. It first **compiles** a circuit into a sampler,
then asks the sampler for shots. A **seed** fixes the random choices,
so a seeded sampler gives the same results every time the book is
built.

This small helper runs ten shots and prints each shot's measurements
as a group of bits. The book uses it often:

```python
def sample(circuit, shots=10):
    """Print each shot's measurements as a group of bits."""
    rows = circuit.compile_sampler(seed=1).sample(shots)
    bits = ["".join(str(int(b)) for b in row) for row in rows]
    print(" ".join(bits))

sample(circuit)
```

Ten shots, ten zeros. Nothing surprising yet.

## Flipping a qubit

The `X` instruction flips a qubit, like a NOT gate on a bit. Then the
measurement gives 1 every time:

```python
sample(stim.Circuit("""
    X 0
    M 0
"""))
```

So far a qubit acts like a bit. The next gate is where that ends.

## A fair coin that isn't a coin

The `H` instruction, named after the mathematician Hadamard, puts a
fresh qubit into an even mix of 0 and 1. Measure it and you get 0 or
1, each half the time, with no way to predict which:

```python
sample(stim.Circuit("""
    H 0
    M 0
"""))
```

You might guess that `H` simply flips a hidden coin, and the qubit is
secretly 0 or 1 until you look. Try applying `H` twice:

```python
sample(stim.Circuit("""
    H 0
    H 0
    M 0
"""))
```

Always 0. If the first `H` had flipped a coin, the second would flip
another, and the result would still be random. Instead the second `H`
undoes the first, perfectly.

So after one `H`, the qubit wasn't secretly 0 or 1. It was in a third
kind of state, called a **superposition**, that holds both
possibilities in a way that can be undone. A coin can't do that.

## Measuring changes the qubit

Now measure the qubit twice in a row, right after `H`:

```python
sample(stim.Circuit("""
    H 0
    M 0
    M 0
"""))
```

Each shot gives `00` or `11`. The first measurement is random. The
second always agrees with it. Measuring forced the qubit to pick a
side, and it stays there.

This is called **collapse**. Before the measurement, the qubit was in
a superposition. After it, the qubit is plainly 0 or 1. The
superposition is gone, and with it the ability to undo the `H`.

Watch what happens if we measure between the two `H` gates:

```python
sample(stim.Circuit("""
    H 0
    M 0
    H 0
    M 0
"""))
```

The second result is random again. The middle measurement destroyed
the superposition, so the second `H` had nothing to undo. It just
made a fresh even mix.

## Why this matters for error correction

These experiments hold the first big problem of error correction. To
protect a qubit, we need to check it for damage. But checking means
measuring, and measuring destroys exactly the delicate state we
wanted to protect.

The way out, as you will see in chapter 4, is to never ask a qubit
for its value. Instead, we ask questions about groups of qubits, such
as "do these two agree?", whose answers don't disturb what they
store.

## Reading Stim results

Stim gives back measurements as a table of true and false values, one
row per shot and one column per measurement. Our `sample` helper
turns each row into a string of 0s and 1s.

Results are listed in the order measurements happen, across all
qubits. Stim calls this list the **measurement record**. Later
chapters point back into it, and it matters that it is ordered by
time, not by qubit.

## Summary

- Every qubit starts as 0. `M` measures it, giving 0 or 1.
- `X` flips a qubit. `H` makes an even superposition of 0 and 1.
- A superposition is not a hidden coin flip: a second `H` undoes the
  first.
- Measuring collapses a superposition. Afterwards the qubit holds
  the result it gave.
- A shot is one run of a circuit. Seeds make random results
  repeatable.

## Exercises

1. What does the circuit `X 0`, `X 0`, `M 0` print, and why?
2. What would `X 0`, `H 0`, `H 0`, `M 0` print?
3. A friend claims `H` just flips a fair coin. Which experiment in
   this chapter proves them wrong?
4. Why can't we protect a qubit by measuring it every so often to
   check it is still right?
