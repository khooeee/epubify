# Decoding with PyMatching

We have alarms, and a map of which errors set off which alarms. Now
we need someone to read the alarms and decide what happened. That job
belongs to the **decoder**.

This chapter hands our memory's detection events to PyMatching, the
most widely used decoder for codes like ours, and measures how much
it helps.

## What a decoder decides

Look again at the graph from chapter 9. Every error is a line, and
detection events appear at the ends of chains of errors. A decoder
sees only the events. Its job is to guess the errors that caused
them.

Usually, many different sets of errors could explain the same
events. Two events next to each other might be one error between
them, or three errors taking the long way round. The decoder picks
the **most likely** explanation. Since each error is rare, that
usually means the explanation with the fewest errors.

Each line gets a **weight**: low for likely errors, high for unlikely
ones. The decoder pairs up the events, or pairs an event with the
boundary, so that the total weight of the lines used is as small as
possible. This is called **minimum-weight matching**, and it is a
classic problem from computer science with fast solutions.

## The decoder only needs one answer

You might expect the decoder to list which qubits to fix. For a
memory experiment it needs much less. All that matters at the end is
whether the observable flipped. So the decoder answers one question:
did the errors it found cross a starred line an odd number of times?

If it predicts a flip, we flip our final answer. If the prediction
matches what really happened, the memory survived.

Real machines work the same way. They don't rush to fix each qubit.
They keep track of the corrections in ordinary software and apply
them to the answer at the end.

## Meeting PyMatching

PyMatching was written by Oscar Higgott. Its second version, built
with Craig Gidney, uses an algorithm called **sparse blossom**, fast
enough to decode large codes on a laptop. It reads a detector error
model directly:

```python
import pymatching

dem = memory.detector_error_model(decompose_errors=True)
matcher = pymatching.Matching.from_detector_error_model(dem)
print(matcher.decode(dets[2]))
```

Shot 2 from chapter 8 had one event, from a flip on qubit 0. The
cheapest explanation joins it to the left boundary, which doesn't
cross a starred line. So the decoder predicts no flip: `[0]`.

Now shot 14, where qubit 4 flipped in round five. Its single event
sits next to the right boundary, across a starred line:

```python
events(dets[14])
print(matcher.decode(dets[14]), obs[14])
```

The decoder predicts a flip, `[1]`, and the observable really did
flip, `[ True]`. Without correction, this shot would have failed.
With it, we flip our answer back and the memory survives.

## Measuring the improvement

One shot is a story. To measure a code, we need thousands of shots
and a count of failures. This helper samples a circuit, decodes every
shot at once, and returns the fraction where the decoder's guess was
wrong, the **logical error rate**:

```python
def logical_error_rate(circuit, shots=100_000):
    dem = circuit.detector_error_model(decompose_errors=True)
    matcher = pymatching.Matching.from_detector_error_model(dem)
    sampler = circuit.compile_detector_sampler(seed=1)
    dets, obs = sampler.sample(shots, separate_observables=True)
    guesses = matcher.decode_batch(dets)
    return (guesses != obs).any(axis=1).mean()
```

The rest of the book uses it constantly. Compare it with doing
nothing, which fails whenever the observable flipped:

```python
raw = memory.compile_detector_sampler(seed=1).sample(
    100_000, separate_observables=True)[1].mean()
print(f"without decoding: {raw:.1%}")
print(f"with decoding:    {logical_error_rate(memory):.1%}")
```

The same noisy hardware, the same five rounds. Decoding cuts the
failure rate to about a fifth. That is error correction working.

## Why it still fails sometimes

The decoder chooses the most likely explanation, not the true one.
When two errors strike near each other, there is sometimes a cheaper
explanation that goes the other way, through the opposite boundary.
The decoder takes it, predicts the wrong flip, and the memory fails.

For our distance-3 code, two errors in the right places are enough
to fool it. That is why the failure rate didn't fall further. The fix
is a bigger code, where it takes more errors to fool the decoder.
That is the [next chapter](#chapter-11).

## Other decoders

Matching works when each error flips at most two detectors, which is
why we asked Stim to decompose errors into graph-like pieces. Other
decoders handle more general models, or trade a little accuracy for
speed, or the other way round. Names you may meet include union-find,
belief propagation, and correlated matching. Decoding fast enough to
keep up with real hardware, a million rounds a second, is an active
area of engineering.

## Summary

- A decoder reads detection events and guesses which errors caused
  them.
- Matching decoders pick the lowest-weight set of error lines whose
  ends match the events. Likely errors have low weight.
- For a memory, the decoder only predicts whether the observable
  flipped.
- The logical error rate is the fraction of shots where the
  decoder's prediction was wrong.
- Decoding cut our memory's failures to about a fifth, but two
  nearby errors can still fool a distance-3 code.

## Exercises

1. Two detection events sit side by side in the same round. What is
   the cheapest explanation?
2. Why do likely errors get low weights and unlikely errors high
   ones?
3. A shot has one event, right in the middle of a long code. Why is
   this hard for the decoder?
4. Why is it enough for the decoder to predict the observable,
   without listing the qubits to fix?
