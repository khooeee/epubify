# Noise

So far every gate has worked perfectly. Real hardware is not so kind.
This chapter adds noise to our circuits: random errors, sprinkled in
at a chosen rate. It is the enemy the rest of the book fights.

## Errors as random Paulis

Stim models noise as random Pauli errors. You met the three kinds in
chapter 3: an `X` flips the Z view, a `Z` flips the X view, and a `Y`
does both. A **noise channel** applies one of them with some
probability.

The simplest is `X_ERROR(p)`. With probability `p`, it flips the
qubit. Otherwise it does nothing. To see how often that happens, we
need lots of shots and a count. This helper runs a circuit 100,000
times and prints how often the last measurement gave 1:

```python
def flip_rate(circuit, shots=100_000):
    """Print how often the last measurement gives 1."""
    bits = circuit.compile_sampler(seed=1).sample(shots)
    print(f"{bits[:, -1].mean():.1%}")

flip_rate(stim.Circuit("X_ERROR(0.1) 0\nM 0"))
```

The `\n` starts a new line inside the string, so this is a two-line
circuit. A 10% chance of a flip gives close to 10% ones, as it
should. Each run of the book gives the same number, thanks to the
seed.

## Phase flips hide

`Z_ERROR(p)` applies a `Z` with probability `p`. Measured in the Z
view, it is invisible:

```python
flip_rate(stim.Circuit("Z_ERROR(0.1) 0\nM 0"))
```

Not a single flip. But prepare the qubit in the X view and measure it
there, and the errors show up:

```python
flip_rate(stim.Circuit("""
    H 0
    Z_ERROR(0.1) 0
    MX 0
"""))
```

This is why phase flips are dangerous. A check that only looks in one
view will miss them entirely.

## Depolarizing noise

Real errors don't politely pick one type. The most common model is
**depolarizing noise**: with probability `p`, a random one of `X`,
`Y` or `Z` strikes, each a third of the time. Stim writes it
`DEPOLARIZE1(p)`, the 1 meaning it acts on one qubit.

In the Z view, only `X` and `Y` flip the result, so we expect about
two thirds of `p`:

```python
flip_rate(stim.Circuit("DEPOLARIZE1(0.1) 0\nM 0"))
```

There is a two-qubit version, `DEPOLARIZE2(p)`, used after two-qubit
gates. It picks one of the fifteen non-trivial pairs of Paulis, such
as `XZ` or `YY`, each equally likely.

## Noisy measurements

Measurements fail too. A measurement can report the wrong answer even
when the qubit was fine. Stim writes a noisy measurement with the
error rate in brackets, so `M(0.05)` reports the wrong result 5% of
the time:

```python
flip_rate(stim.Circuit("M(0.05) 0"))
```

The qubit itself was never touched. Only the report was wrong. Codes
must handle this too, and chapter 8 shows how.

## A memory that forgets

Now leave a qubit alone for a while. Each moment, it has a small
chance of being flipped. Stim's `REPEAT` block runs its contents many
times without writing them out:

```python
flip_rate(stim.Circuit("""
    REPEAT 100 {
        X_ERROR(0.01) 0
    }
    M 0
"""))
```

After 100 steps at 1% each, the bit reads wrong almost half the time.
An even number of flips cancels out, so it never quite reaches 50%,
but it gets close. The qubit has nearly forgotten what it stored.

This is the running example of the book: **one qubit of memory**,
left alone, decays. Every chapter from here on makes it last longer.

## Why random Paulis are a fair model

Real errors are messier than random flips. A qubit might rotate a
little too far, leak energy, or drift slowly. These are continuous
changes, not neat on-or-off flips.

Error correction has a lucky property here. Once we measure parity
checks, the measurement forces any small error to "decide": either
nothing happened, or a full Pauli error happened. This is called the
**digitization** of errors. So if a code can fix `X` and `Z` errors,
it can fix any small error on a qubit.

Random Pauli noise is still a simplification. Real chips have
correlated errors, qubits that leak out of the 0-and-1 states, and
rare bursts from cosmic rays. Researchers check those effects
separately. For learning and for most design work, random Paulis are
the standard model.

## Noise everywhere

In a real circuit, everything is noisy: every gate, every reset,
every measurement, and every idle moment. A common research model
puts a `DEPOLARIZE1(p)` after every single-qubit gate, a
`DEPOLARIZE2(p)` after every two-qubit gate, and flips each
measurement and reset with probability `p`. One number, `p`, sets the
noise level for the whole circuit.

That single number makes comparisons easy. You can ask: at what `p`
does this code start working? Chapter 13 answers that.

## Summary

- Stim models noise as random Pauli errors applied with a set
  probability.
- `X_ERROR` flips bits, `Z_ERROR` flips phases, and `DEPOLARIZE1`
  picks `X`, `Y` or `Z` at random.
- `M(p)` is a measurement that reports the wrong result with
  probability `p`.
- A qubit left alone collects errors until it forgets its value.
- Checking parities turns messy real errors into Pauli errors, so
  fixing Paulis is enough.

## Exercises

1. What would `flip_rate` print for `Z_ERROR(0.1) 0` followed by
   `MX 0`, with no `H`?
2. Under `DEPOLARIZE1(0.3)`, how often does a Z-view measurement
   read wrong?
3. Why does the forgetful qubit approach 50% wrong but never pass
   it?
4. A measurement says a qubit is 1, but the qubit is really 0. Which
   kind of noise caused this?
