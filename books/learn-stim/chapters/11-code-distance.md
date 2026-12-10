# Code distance

A distance-3 code survives any single error and can be fooled by two.
A distance-5 code survives any two. A distance-7 code survives any
three. This chapter measures what that buys, and finds that it is
not always a good deal.

## Letting Stim write the circuit

Building a distance-9 memory by hand would be tedious and easy to get
wrong. Stim can generate standard circuits for you. You name a code,
a distance, a number of rounds, and where to put the noise:

```python
def repetition(d, p):
    return stim.Circuit.generated(
        "repetition_code:memory", distance=d, rounds=d,
        before_round_data_depolarization=p,
        before_measure_flip_probability=p)

print(repetition(3, 0.02))
```

This is our memory from chapter 8, written by Stim. A few things are
new:

- `R` resets qubits to 0 at the start, to be explicit.
- `TICK` marks the end of a time step. It doesn't change the
  physics, but it helps tools draw and analyse the circuit.
- `DEPOLARIZE1` hits each data qubit before every round, so some
  errors are `Z`s that our code can't see but doesn't need to.
- Noisy measurements are written as an `X_ERROR` just before `MR`.
  That has the same effect as `MR(p)`.
- Detectors carry coordinates, such as `DETECTOR(1, 0)`, giving a
  position and a time. Tools use them to draw pictures.

Generated circuits use as many rounds as the distance, a common
convention. A bigger code gets a longer experiment, so that errors in
time are tested as fairly as errors in space.

## Bigger codes, fewer failures

Now the experiment. Same noise, 3% per step, and four distances:

```python
for d in [3, 5, 7, 9]:
    rate = logical_error_rate(repetition(d, 0.03))
    print(f"d={d}: {rate:.2%}")
```

Each step up in distance cuts the failure rate by about five times.
Distance 9 fails in about one shot in ten thousand. Every two extra
data qubits divides the failure rate by a roughly constant factor.

That constant factor is the heart of the matter. It means the
logical error rate falls **exponentially** with distance. Want a
thousand times fewer failures? Add a handful more qubits. This is why
error correction can, in principle, get as reliable as we need.

The factor has a name in the research literature: the Greek letter
lambda, **Λ**. It measures how much better the code gets for each
step of two in distance.

## When bigger is worse

Now turn the noise up to 20%:

```python
for d in [3, 5, 7, 9]:
    rate = logical_error_rate(repetition(d, 0.2))
    print(f"d={d}: {rate:.1%}")
```

The trend has reversed. Every bigger code fails more often.

The reason is a race. A bigger code needs more errors to fool it, but
it also has more qubits and more rounds, so more errors happen. At
low noise, the first effect wins: errors are rare, so piling up
enough of them is very unlikely. At high noise, errors are so common
that the extra places for them to happen win. Adding qubits adds
damage faster than it adds protection.

## The threshold

Somewhere between 3% and 20%, the two effects balance. Below that
noise level, bigger codes are better. Above it, they are worse. That
balance point is the **threshold**.

The threshold is the most important number in error correction. If
your hardware's noise is above it, no amount of qubits will help. If
it is below, you can make the logical error rate as small as you like
by adding qubits. The further below the threshold you are, the larger
Λ becomes, and the fewer qubits you need.

For this repetition-code experiment, the threshold sits somewhere
around 15%. That sounds generous, but remember that the repetition
code ignores phase flips entirely. A code that catches both kinds of
error has to do more work, and its threshold is much lower.

## How Stim makes this cheap

Each line of output above came from 100,000 shots of a circuit with
up to 17 qubits and nine rounds, each shot decoded. On a laptop, all
eight rows take a few seconds.

Two features of Stim make it fast. Its tableau tricks from chapter 5
avoid the exponential cost of quantum simulation. And its samplers
don't simulate each shot from scratch. They simulate one perfect run,
then work out how each random error changes the results, handling 64
or more shots at once.

## Summary

- `stim.Circuit.generated` writes standard code circuits, with noise
  where you ask for it.
- Below the threshold, each step up in distance divides the logical
  error rate by a roughly constant factor, Λ.
- Above the threshold, bigger codes fail more, because more qubits
  give more places for errors.
- The threshold decides whether error correction can work on given
  hardware.

## Exercises

1. At 3% noise, distance 5 failed about 0.3% of the time. Roughly
   what would you expect from distance 11?
2. Why do generated circuits use as many rounds as the distance?
3. Hardware improves from far above threshold to just below it. Is
   error correction now practical?
4. Why does adding qubits hurt above the threshold?
