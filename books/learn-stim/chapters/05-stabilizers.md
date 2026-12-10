# Stabilizers

Chapter 1 promised a shortcut: a way to track quantum states with a
small table instead of an impossibly long list of numbers. This
chapter delivers it. The shortcut is called the **stabilizer**
description, and it is also the language error correction is written
in.

## Describe a state by its certain answers

In chapter 3, a fresh qubit gave 0 to the Z question every time. In
chapter 4, a Bell pair always agreed in the Z view and in the X view.
Those certainties are the whole story.

The trick is to describe a state by listing the questions whose
answers are certain. Each question is written as a **Pauli string**:
one letter per qubit, saying which view to measure it in.

- `Z` means measure this qubit in the Z view.
- `X` means measure it in the X view.
- `_` means leave it out.

The question's answer is the parity of the chosen measurements. A
`+` sign in front means the answer is certainly 0, even parity. A `-`
sign means it is certainly 1.

So a fresh qubit is `+Z`. A flipped qubit is `-Z`. After `H`, it is
`+X`. And a Bell pair is described by two strings: `+ZZ` and `+XX`.
These strings are the state's **stabilizers**.

## Watching the stabilizers

Stim has a second simulator, the `TableauSimulator`, that runs gates
one at a time and lets you peek at the state between them. Only a
simulator can do this. On real hardware, looking means measuring:

```python
sim = stim.TableauSimulator()
sim.h(0)
sim.cnot(0, 1)
sim.canonical_stabilizers()
```

There is the Bell pair: `+XX` and `+ZZ`. Two qubits, two
stabilizers. A state of any number of qubits made by these gates
needs exactly one stabilizer per qubit.

## Errors flip signs

Now strike qubit 0 with an `X` error and look again:

```python
sim.x(0)
sim.canonical_stabilizers()
```

`+ZZ` became `-ZZ`: in the Z view, the qubits now differ. `+XX`
didn't change. This is the helper qubit's result from chapter 4, read
straight from the table.

There is a simple rule for which signs flip. Two Pauli strings
**clash** at a qubit when both have a letter there and the letters
differ. An error flips the sign of every stabilizer it clashes with
at an odd number of qubits.

`X_` against `ZZ`: one clash, at qubit 0. Odd, so the sign flips.
`X_` against `XX`: no clash. The sign stays. Stim can check this for
you. Strings that don't clash an odd number of times are said to
**commute**:

```python
error = stim.PauliString("X_")
[error.commutes(stim.PauliString(s)) for s in ["ZZ", "XX"]]
```

This rule is the engine of error correction. Every check in a code is
a stabilizer measurement. Every error is a Pauli string. The checks
that flip are exactly the stabilizers the error clashes with.

## Gates move Pauli strings

Gates change the stabilizers in simple ways. `H` swaps `X` and `Z`.
`CNOT` spreads letters: an `X` on the control spreads to the target,
and a `Z` on the target spreads back to the control.

Stim can show where a Pauli string ends up after a circuit:

```python
spread = stim.Circuit("CNOT 0 1")
x_on_control = stim.PauliString("X_")
x_on_control.after(spread)
```

That spreading matters for errors too. An `X` error on a CNOT's
control before the gate becomes an `X` on both qubits after it. One
fault can turn into two errors. Codes must be designed so that this
doesn't do too much damage.

## Why this is fast

Here is the shortcut from chapter 1. To track a general state of 50
qubits, you need about a quadrillion numbers. To track a stabilizer
state of 50 qubits, you need 50 Pauli strings of 50 letters each.
That is a few thousand letters.

Each gate updates the table with a few simple letter swaps. Each
measurement either reads a certain answer from the table or flips a
coin and updates it. A thousand qubits fit in under a megabyte.

This is the **Gottesman–Knill theorem**, named after Daniel Gottesman
and Emanuel Knill. Stim's table, called a **tableau**, is a carefully
packed version of the stabilizer list, built so a computer can update
64 or more letters with one instruction.

## The catch

The shortcut only works for Clifford gates: the ones that turn Pauli
strings into Pauli strings. `H`, `CNOT`, `X`, `Y`, `Z`, and a gate
called `S` all qualify. A gate that rotates a qubit by an eighth of a
turn, the `T` gate, does not. It turns a Pauli string into a blend of
several, and the table can't hold that.

Useful quantum algorithms need `T` gates, so Stim can't run them. But
error-correction circuits, the checks that guard the data, are built
entirely from Clifford gates. Stim can simulate those at full size,
which is exactly what designers need.

## Summary

- A stabilizer is a question with a certain answer, written as a
  Pauli string such as `+ZZ`. The sign gives the answer.
- n qubits made by Clifford gates are fully described by n
  stabilizers.
- An error flips the sign of every stabilizer it clashes with at an
  odd number of qubits.
- Gates move Pauli strings. A CNOT can spread one error onto two
  qubits.
- Tracking stabilizers needs a small table, not a huge list. That is
  why Stim is fast, and why it supports only Clifford gates.

## Exercises

1. What are the stabilizers of two fresh qubits?
2. A Bell pair suffers a `Z` error on qubit 1. Which of `+XX` and
   `+ZZ` changes sign?
3. Does `XX` commute with `ZZ`? Count the clashes.
4. A `Y` error is an `X` and a `Z` together. What does a `Y` on qubit
   0 do to the Bell pair's stabilizers?
5. Why can't Stim simulate Shor's factoring algorithm?
