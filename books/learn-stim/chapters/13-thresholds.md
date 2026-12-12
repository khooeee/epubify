# Thresholds with sinter

Chapter 11 found the repetition code's threshold by trying a few
noise levels by hand. For the surface code, we want to be more
careful: more sizes, more noise levels, and enough shots at each to
trust the answer. This is routine work in research, and Stim comes
with a tool for it, called **sinter**.

## Why a tool helps

Measuring a logical error rate is counting rare events. If a code
fails once in a million shots, you need many millions of shots to see
enough failures to trust the number. Meanwhile, at high noise, a few
thousand shots are plenty.

Sinter handles that for you. You give it a list of circuits, called
**tasks**, and two limits: the most shots to take, and the number of
failures after which it can stop. It spreads the work over all your
processor cores, samples with Stim, decodes with PyMatching, and keeps
going on each task until one of the limits is reached.

## Describing the tasks

Each task is a circuit plus a note to yourself, called metadata, that
says what the circuit is. We sweep three distances across four noise
levels:

```python
import sinter

tasks = [
    sinter.Task(circuit=surface(d, p),
                json_metadata={"d": d, "p": p})
    for d in [3, 5, 7]
    for p in [0.003, 0.005, 0.009, 0.011]
]
```

Twelve circuits in all, from 17 to 97 qubits.

## Collecting

Now sinter runs them. We allow up to a million shots per task, and
stop any task early once it has seen 1,000 failures, which is enough
to pin down its rate to within about 3%:

```python
stats = sinter.collect(
    num_workers=4, tasks=tasks, decoders=["pymatching"],
    max_shots=1_000_000, max_errors=1_000)
```

Each result records the task's metadata, how many shots it took, and
how many of those the decoder got wrong. This prints the logical
error rates as a table, one row per noise level:

```python
rate = {(s.json_metadata["d"], s.json_metadata["p"]):
        s.errors / s.shots for s in stats}
print("noise     d=3     d=5     d=7")
for p in [0.003, 0.005, 0.009, 0.011]:
    row = [f"{rate[d, p]:7.2%}" for d in [3, 5, 7]]
    print(f"{p:.1%}  " + " ".join(row))
```

Sinter picks fresh random seeds each run, so these numbers change a
little every time the book is built. The pattern doesn't.

## Reading the table

Read across each row. At 0.3% and 0.5% noise, the numbers fall from
left to right: bigger codes win. At 0.9% and 1.1%, they rise: bigger
codes lose. Somewhere between 0.5% and 0.9% the rows flip over.

That crossing is the surface code's threshold, for this noise model:
roughly 0.7%. You will often see "about 1%" quoted for the surface
code. The exact number depends on the noise model, the decoder, and
how the circuit is built, but it always lands near there.

Compare that with the repetition code's 15%. The surface code has to
catch both kinds of error with checks that are themselves noisy and
take four CNOTs each. Each step adds chances to fail, so the bar is
lower. It is still high enough for real hardware to get under, which
is why the surface code leads the field.

## Being below is not enough

Look at the 0.5% row again. Bigger codes win, but only just. Each
step of two in distance helps a little. At that rate, a very reliable
logical qubit would need an enormous grid.

At 0.3%, the gains are bigger. And at 0.2%, in chapter 12, each step
divided the failure rate by nearly three. The further below the
threshold, the larger Λ, and the fewer qubits it takes to reach a
target. That is why hardware teams keep pushing their error rates
down, even after crossing the threshold.

## Per shot and per round

One detail matters when comparing numbers from different papers. Our
rates are **per shot**, and a distance-`d` experiment runs `d`
rounds. Bigger codes run longer, so per shot they face more noise.
Papers often quote the error rate **per round** instead, which is
roughly the per-shot rate divided by the number of rounds.

The threshold moves only a little when you switch, since both views
roughly agree on where bigger stops being better. But Λ and footprint estimates do
change, so it is worth checking which one a paper uses.

## Beyond the table

At a computer, sinter does much more. It can save results to a file
as it goes, so a long run can stop and resume. It plots error rates
against noise with matplotlib, with error bars. It fits lines to
estimate Λ. And it runs from the command line, so a sweep can run
overnight on a big machine.

## Summary

- Sinter runs many Stim tasks in parallel, sampling and decoding
  until it has enough failures or hits a shot limit.
- About 1,000 failures per task gives rates good to within about 3%.
- Below the threshold, rows fall from left to right. Above, they
  rise. The crossing is the threshold.
- The surface code's threshold is roughly 0.7% to 1%, depending on
  the noise model.
- The further below threshold, the bigger Λ and the smaller the code
  needed.

## Exercises

1. Why does a task with a tiny error rate need many more shots than
   one with a large rate?
2. In the table, at which noise levels would you choose distance 3
   over distance 7?
3. Why is the surface code's threshold lower than the repetition
   code's?
4. A paper quotes a per-round logical error rate of 0.1% for a
   distance-5 code run for 5 rounds. Roughly what is the per-shot
   rate?
