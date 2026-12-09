# The repetition code

Time to fight back. This chapter builds the simplest error-correcting
code there is: store the bit several times, and let the copies vote.
We start with the classical version, then make it quantum.

## Three copies and a vote

Store one bit as three copies. If noise flips one copy, the other two
outvote it. The vote only goes wrong if two or more copies flip.

Let's measure it. Three qubits each suffer a 10% bit flip, then we
count the shots where at least two flipped:

```python
copies = stim.Circuit("""
    X_ERROR(0.1) 0 1 2
    M 0 1 2
""")
bits = copies.compile_sampler(seed=1).sample(100_000)
wrong = bits.sum(axis=1) >= 2
print(f"{wrong.mean():.1%}")
```

One bit alone fails 10% of the time. Three copies with a vote fail
under 3% of the time. Redundancy works.

The exact chance is three ways to pick two flipped copies, plus the
chance all three flip. With a 10% error rate, that is about 2.8%.
Make the error rate smaller and the gain grows: at 1%, a vote fails
about 0.03% of the time, thirty times better than one bit.

## The quantum problems

We can't do this with qubits directly, for two reasons from earlier
chapters.

First, we can't copy a qubit. A rule called the **no-cloning
theorem** forbids it. What we can do is spread a qubit's Z value onto
fresh qubits with CNOTs, the way chapter 4 made a Bell pair. If the
original was 0, we get 000. If it was 1, we get 111. If it was in
superposition, we get a superposition of 000 and 111. That isn't
three copies. It is one qubit, spread out:

```python
sample(stim.Circuit("""
    H 0
    CNOT 0 2 0 4
    M 0 2 4
"""))
```

We used qubits 0, 2 and 4, and you will see why in a moment. Each
shot reads 000 or 111. The three always agree.

Second, we can't measure the qubits to take a vote. That would
collapse the superposition. Instead we measure parities, as in
chapter 4. Does qubit 0 agree with qubit 2? Does qubit 2 agree with
qubit 4? Those answers never reveal the stored value, so they never
disturb it.

## Two checks find any single flip

The odd-numbered qubits, 1 and 3, are the helpers. Helper 1 sits
between data qubits 0 and 2 and checks their parity. Helper 3 sits
between 2 and 4. Laid out in a line, data and helpers alternate:

```text
data   helper   data   helper   data
 q0 ---- q1 ---- q2 ---- q3 ---- q4
```

Now break each data qubit in turn and see what the checks say:

```python
checks = stim.Circuit("""
    CX 0 1 2 1
    CX 2 3 4 3
    M 1 3
""")
for q in [0, 2, 4]:
    sample(stim.Circuit(f"X {q}") + checks, shots=4)
```

Each flipped qubit gives its own pattern:

- A flip on qubit 0 trips only the left check: `10`.
- A flip on qubit 2 trips both: `11`.
- A flip on qubit 4 trips only the right check: `01`.
- No flip trips nothing: `00`.

This pattern of check results is called the **syndrome**, like a
doctor's list of symptoms. Each single flip has a different syndrome,
so we know exactly which qubit to flip back. We have corrected an
error without ever learning the stored value.

## When the code fails

If two qubits flip, the syndrome lies. Flip qubits 0 and 2, and only
the right check trips, `01`, the same as a single flip on qubit 4.
Following the syndrome, we "fix" qubit 4, and now all three are
wrong. The code has failed, and it doesn't know it.

That is the same failure as the classical vote. The code fixes any
one error, and is fooled by two.

## More copies, more protection

Nothing stops us using more data qubits. Five data qubits, with four
helpers between them, can fix any two flips. Seven can fix three. The
number of data qubits is the code's **distance**, usually written
`d`. A code of distance `d` fixes any `(d - 1) / 2` errors, and it
takes `d` flips, all in a row, to change the stored value without
tripping any check.

Bigger distance means more qubits, but much rarer failures, as long
as each error is rare enough. Chapter 11 measures exactly how much
rarer.

## What the repetition code can't do

Our checks compare qubits in the Z view. They catch bit flips. But a
phase flip, a `Z` error, on any data qubit passes every check
unnoticed, and it damages the stored superposition. The repetition
code is blind to half of all errors.

So why study it? Because it has all the moving parts of a real code,
in a form small enough to see: data qubits, helpers, checks,
syndromes, and distance. The surface code in chapter 12 is, roughly,
two repetition codes woven together, one watching each view.

## Summary

- Classical redundancy: store copies and take a vote.
- Qubits can't be copied, but CNOTs can spread one qubit across
  several, giving a superposition of 000 and 111.
- Helper qubits measure the parities of neighbouring data qubits.
  The pattern of results, the syndrome, points to the flipped qubit.
- A code of distance `d` fixes any `(d - 1) / 2` errors.
- The repetition code catches bit flips but not phase flips.

## Exercises

1. What syndrome does a flip on qubit 2 give? What about flips on
   qubits 0 and 4 together?
2. Flips on qubits 2 and 4 happen together. What does the syndrome
   say, and what does the "fix" do?
3. How many errors can a distance-9 repetition code fix?
4. Why can't we just measure the three data qubits and take a vote,
   as the classical code does?
