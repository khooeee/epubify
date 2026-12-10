# Entanglement

Put `H` and `CNOT` together and something remarkable happens. Two
qubits become linked, so that each one alone is random but the pair
always agrees. This is **entanglement**.

It sounds like a party trick. It is actually the key to error
correction, because it lets us store information in how qubits
relate to each other rather than in any one of them.

## The Bell pair

Start with two fresh qubits. Put the first into superposition with
`H`, then use it as the control of a `CNOT` onto the second:

```python
bell = stim.Circuit("""
    H 0
    CNOT 0 1
""")
sample(bell + stim.Circuit("M 0 1"))
```

Adding two circuits with `+` joins them end to end. Each shot gives
`00` or `11`, at random, but never `01` or `10`. The qubits always
agree.

This pair is called a **Bell pair**, after the physicist John Bell.
It is the simplest entangled state.

## Agreement in both views

Two coins can be made to agree too. Flip one, then set the other to
match. So is a Bell pair just that?

Measure the pair in the X view instead:

```python
sample(bell + stim.Circuit("MX 0 1"))
```

They agree again. Each qubit alone is a coin toss in either view, but
the two always match, whichever question you ask, as long as you ask
both the same one.

Physicists spent decades asking whether hidden values, set in advance
like the matched coins, could explain this. John Bell found a test,
and experiments settled it: no hidden values, set in advance and
carried by each qubit, can explain everything entangled qubits do. That work won the 2022 Nobel Prize in Physics.

## Information in the relationship

Look at the Bell pair again. What does it store? Not the value of
qubit 0, which is random. Not the value of qubit 1, also random. It
stores two facts about the pair:

- In the Z view, the qubits are the **same**.
- In the X view, the qubits are the **same**.

These are **parities**. A parity says whether two values match. Even
parity means they match, odd means they differ.

This is the central idea of quantum error correction. Information
that lives in parities can be checked without measuring the
individual qubits, so the check doesn't destroy it.

## Checking a parity without looking

Here is how. Bring in a third qubit, a **helper**, starting at 0. Use
`CNOT` from each of the two qubits onto the helper. Each CNOT flips
the helper if its control is 1. So the helper ends up holding the
parity: 0 if the two agree, 1 if they differ.

Then measure only the helper:

```python
check = stim.Circuit("""
    CNOT 0 2 1 2
    M 2
""")
sample(bell + check + stim.Circuit("M 0 1"))
```

Each shot lists the helper first, then the pair. The helper always
reads 0: the pair agrees. And the pair still reads `00` or `11` at
random, so the check didn't collapse it to a fixed value. We learned
the parity, and only the parity.

## Catching an error

Now damage the pair. Flip qubit 0 with an `X` before the check, as if
an error struck it:

```python
oops = stim.Circuit("X 0")
sample(bell + oops + check + stim.Circuit("M 0 1"))
```

The helper reads 1 every time. The check noticed that the pair no
longer agrees, and it did so without telling us either qubit's value.

That is an **error detection**. We know something went wrong. We
don't yet know which qubit took the hit: an `X` on qubit 1 would look
the same. Chapter 7 adds more checks to answer that.

## Helper qubits in real codes

Real error-correcting codes use this exact pattern, over and over:

1. Reset a helper qubit to 0.
2. CNOT several data qubits onto it.
3. Measure the helper.
4. Reset it and do it again.

The helpers are often called **ancilla** or **measure** qubits. The
qubits holding the protected information are **data** qubits. On a
chip, they sit side by side in a grid, and the checks run in a steady
rhythm. On superconducting chips, that is about a million rounds a
second.

## Summary

- `H` then `CNOT` makes a Bell pair: two qubits that always agree,
  in both the Z view and the X view.
- Each qubit of a Bell pair is random on its own. The information is
  in the parities.
- A helper qubit can measure a parity: CNOT each qubit onto it, then
  measure only the helper.
- Parity checks reveal errors without revealing, or destroying, the
  data.

## Exercises

1. In the Bell pair, you measure qubit 0 with `M` and get 1. What
   will `M` on qubit 1 give?
2. If an `X` strikes qubit 1 instead of qubit 0, what does the
   helper read?
3. What would the helper read if an `X` struck both qubits?
4. Why does a single parity check tell you that an error happened,
   but not where?
