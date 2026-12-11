# Detectors and observables

In chapter 7, errors struck once, then we checked once. Real memory
is a long fight. Errors keep arriving, so the checks must run again
and again, in **rounds**. And the checks themselves can be wrong,
because measurements are noisy.

This chapter builds a proper memory experiment for our repetition
code and teaches Stim how to watch it. Two new ideas carry the load:
**detectors**, which raise an alarm when something goes wrong, and
**observables**, which say what we are protecting.

## One round of checks

Here is one round. Noise strikes the data qubits, the helpers collect
the parities, and then the helpers are measured:

```python
check = stim.Circuit("""
    X_ERROR(0.02) 0 2 4
    CX 0 1 2 3
    CX 2 1 4 3
    MR(0.02) 1 3
""")
```

The CNOTs come in two layers because a qubit can only take part in
one gate at a time. `MR` means measure, then reset to 0, so each
helper is fresh for the next round. Its measurement is noisy too: 2%
of the time it reports the wrong parity.

## From checks to detectors

With no noise, both helpers read 0 every round. So in round one, any
1 is an alarm.

After that, things are subtler. Suppose qubit 0 flips in round two
and stays flipped. Helper 1 reads 1 in round two, and again in round
three, and in every round after. We don't want an alarm every round
for one old error. We want an alarm when something *changes*.

So from round two on, each alarm compares a helper's result with its
result in the previous round. Same as before: quiet. Different:
alarm. In Stim, an alarm like this is a **detector**: a set of
measurements whose parity is always 0 when nothing goes wrong. When
it reads 1, we call that a **detection event**.

Detectors point back into the measurement record. `rec[-1]` is the
latest measurement, `rec[-2]` the one before, and so on. Each round
measures helper 1, then helper 3. So in the latest round, helper 1 is
`rec[-2]` and helper 3 is `rec[-1]`. A round earlier, they are
`rec[-4]` and `rec[-3]`:

```python
first = stim.Circuit("""
    DETECTOR rec[-2]
    DETECTOR rec[-1]
""")
later = stim.Circuit("""
    DETECTOR rec[-2] rec[-4]
    DETECTOR rec[-1] rec[-3]
""")
```

## The end of the experiment

When the memory experiment ends, we finally measure the data qubits.
Their values give one last check: qubits 0 and 2 should have the
parity helper 1 last reported, and qubits 2 and 4 the parity helper 3
last reported. Two final detectors compare them.

We also say what we were protecting. With no errors, every data qubit
holds the stored value, so any one of them will do. We pick qubit 4.
In Stim, the protected value is an **observable**, declared with
`OBSERVABLE_INCLUDE`:

```python
end = stim.Circuit("""
    M 0 2 4
    DETECTOR rec[-2] rec[-3] rec[-5]
    DETECTOR rec[-1] rec[-2] rec[-4]
    OBSERVABLE_INCLUDE(0) rec[-1]
""")
memory = check + first + (check + later) * 4 + end
```

Multiplying a circuit by 4 wraps it in a `REPEAT 4` block. So
`memory` is five rounds of checks, then the final readout. Its stored
value starts as 0, so if the observable reads 1, the memory has
failed.

## Sampling detection events

Stim has a sampler built for exactly this. Instead of raw
measurements, it reports detection events and observable flips:

```python
sampler = memory.compile_detector_sampler(seed=1)
dets, obs = sampler.sample(1000, separate_observables=True)
print(memory.num_detectors, dets.shape)
```

Twelve detectors: two per round for five rounds, plus two at the
end. One row per shot. To read a shot, this helper prints its events
as a grid, one row per round, with a dot for quiet:

```python
def events(shot):
    """Print a shot's detection events, a row per round."""
    for row in shot.reshape(-1, 2):
        print(" ".join("1" if e else "." for e in row))

events(dets[2])
```

One alarm, from helper 1, in round one. Something flipped qubit 0
before the first check. Only helper 1 watches qubit 0, so only it
fires, and only once, because after that the flip is old news.

## Patterns in the grid

Different errors leave different shapes. Here is a flip of the middle
qubit, which both helpers watch, in round four:

```python
events(dets[39])
```

Both alarms in one row. That is a sideways pair: an error **in
space**.

Now a measurement error. Helper 1 reported the wrong parity in round
one. Round one's detector fires because the report was wrong. Round
two's fires because the report changed back:

```python
events(dets[1])
```

The same detector, two rounds in a row: a pair **in time**. A
measurement error never touches the data. It just lies once.

## Most shots are quiet

With 2% noise everywhere, how often does anything happen at all?

```python
print(f"{dets.any(axis=1).mean():.0%} of shots have an event")
print(f"{obs.mean():.0%} of shots flipped the observable")
```

Many shots have some event. And without any correction, the
observable flips in a good fraction of shots: qubit 4 alone, left to
its fate. The detection events hold the clues to put that right. The
[next two chapters](#chapter-9) turn clues into corrections.

## Summary

- Memory experiments repeat rounds of checks, because errors keep
  arriving and measurements can lie.
- A detector is a set of measurements whose parity is 0 when nothing
  goes wrong. A detection event is a detector reading 1.
- After the first round, detectors compare each helper with its
  previous result, so they fire when something changes.
- `rec[-k]` points k measurements back in the record.
- An observable is the protected value. If it flips, the memory
  failed.
- Data errors make pairs of events in space. Measurement errors make
  pairs in time.

## Exercises

1. Why don't detectors after round one just use the helper's latest
   result?
2. Helper 3 lies in round three. Which detectors fire?
3. Qubit 4 flips just before round two. Which detectors fire, and
   what happens to the observable if nothing corrects it?
4. Why do we need final detectors that use the data measurements?
