# What's next

You started with one qubit that forgot what it stored. You end with a
surface code that, below threshold, can remember as long as you like,
if you give it enough qubits. This last chapter asks how many is
enough, looks at what real hardware has shown, and points to where
the field goes from here.

## How many qubits for one good qubit?

Useful algorithms need logical error rates around one in a billion,
or better. Our surface code at 0.2% noise had a distance-7 failure
rate of a few hundredths of a percent. How far must we grow it?

Λ tells us. Each step of two in distance divides the failure rate by
Λ. So we keep stepping until we pass the target, using the rates
from chapter 12:

```python
lam = rates[5] / rates[7]
d, rate = 7, rates[7]
while rate > 1e-9:
    d, rate = d + 2, rate / lam
print(f"Λ = {lam:.1f}: distance {d}, {2*d*d - 1} qubits")
```

About two thousand physical qubits for one good logical qubit. This
is a rough, back-of-the-envelope figure. It uses per-shot rates, and
it assumes Λ stays steady as the code grows, which it does in
simulation but must be proved on hardware. Still, it gives the right
picture: hundreds to thousands of physical qubits per logical one.

A useful machine needs many logical qubits, plus room to compute with
them. Estimates for breaking today's common encryption, for example,
have come down over the years to under a million physical qubits.
That is far more than any machine has today. Growing chips while
keeping their noise low is the engineering challenge of the coming
years.

Lower the noise and the numbers shrink fast. Exercise 3 asks you to
think about why.

## What hardware has shown

For years, every experiment was above threshold: bigger codes did
worse. In late 2024, Google's Willow chip ran surface code memories
at distances 3, 5 and 7, and each step roughly halved the logical
error rate. It was the first clear demonstration that adding qubits
makes a logical qubit better, the result this whole book has been
building towards.

Other teams, using trapped ions, neutral atoms and other
superconducting designs, have run their own error-correction
experiments, often with different codes. The race now is to lower
physical error rates, grow chips, and keep everything fast enough.

## Beyond memory

Everything in this book stored one qubit and kept it safe. A
computer must also compute. A few of the next ideas you will meet:

- **Logical gates.** Operations on encoded qubits, such as
  **lattice surgery**, which merges and splits surface code patches
  to make them interact.
- **Magic states.** Clifford gates alone can't do everything, and
  the `T` gate from chapter 5 is hard to protect directly. Instead,
  machines prepare special "magic" states, check them carefully, and
  consume them to perform `T` gates.
- **Other codes.** Color codes, and a family called **qLDPC** codes,
  promise to protect qubits with far fewer physical qubits, at the
  cost of needing longer-range connections between them.
- **Real-time decoding.** Hardware runs a round every microsecond or
  so. The decoder must keep up, or the backlog grows without end.

Stim is used to design and test all of these. The tools you met,
circuits, detectors, error models, decoders and sinter, are the same
ones researchers use.

## At a computer

This book kept away from screens. When you do sit at one, Stim has
more to offer. It draws circuits and detector layouts as pictures,
which helps a lot with real codes. It has a command-line tool, so you
can generate, sample and analyse circuits without writing Python:

```bash
stim gen --code surface_code --task rotated_memory_z \
    --distance 3 --rounds 3 \
    --after_clifford_depolarization 0.001 > code.stim
stim detect --shots 1000 --in code.stim > events.01
stim analyze_errors --in code.stim --decompose_errors
```

Sinter has its own command line too, with `sinter collect` to run a
sweep and `sinter plot` to draw the threshold plot. And Stim comes
with **Crumble**, a circuit editor that runs in a web browser and
shows errors spreading as you build.

## Where to learn more

- Stim's own documentation and its "Getting Started" notebook, on
  GitHub at `quantumlib/Stim`. This book follows its arc.
- Craig Gidney's blog, at `algassert.com`, with clear posts on Stim
  and error correction.
- The Error Correction Zoo, at `errorcorrectionzoo.org`, a catalogue
  of codes.
- *Quantum Computation and Quantum Information* by Nielsen and
  Chuang, the standard textbook, once you want the mathematics.

## Summary

- Λ turns a target error rate into a code size. At 0.2% noise, one
  good logical qubit needs a couple of thousand physical qubits.
- In 2024, real hardware first showed logical errors falling as the
  surface code grew.
- Next steps include logical gates, magic states, more efficient
  codes and real-time decoding.
- Stim, PyMatching and sinter are the everyday tools for all of it.

## Exercises

1. If Λ were 2 instead of nearly 3, would the code need to be bigger
   or smaller to reach one in a billion?
2. Why must the decoder keep up with the hardware in real time?
3. Physical noise drops from 0.2% to 0.1%. What happens to Λ, and to
   the qubits needed per logical qubit?
4. What does a magic state let a machine do that Clifford gates
   alone can't?
