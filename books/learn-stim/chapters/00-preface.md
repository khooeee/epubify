# Preface {.unnumbered}

This book teaches quantum error correction from zero, using a tool
called Stim. You don't need to know any quantum physics. You don't
need linear algebra. You need to be curious about how a machine made
of very fragile parts can still compute something reliably.

It is written to be read away from a screen, before bed. Each chapter
explains one idea in plain words. The code is there to show the idea,
not for you to type. Every example is short, and its output is real.

## What you will build {.unnumbered}

The whole book follows one running example: keeping a single bit of
quantum memory alive. It starts as one qubit that slowly forgets what
it stored. By the end it is a surface code, the scheme most quantum
hardware teams are betting on, and you will know how to measure how
well it works.

The book has three parts:

1. **Quantum basics** (chapters 1–5): qubits, measurement, gates,
   entanglement, and the trick that lets Stim simulate thousands of
   qubits.
2. **Errors and catching them** (chapters 6–9): noise, the
   repetition code, detectors, and the error model Stim builds from a
   circuit.
3. **Correcting and measuring** (chapters 10–14): decoding, code
   distance, the surface code, thresholds, and what comes next.

Each chapter ends with a summary and a few questions to think about.
None of them need a computer. Answers are in Appendix B. Appendix A
is a glossary and cheat sheet.

## How to read the code {.unnumbered}

Examples are Python. Each one runs in order, in one session, so later
examples can use names made by earlier ones. Output follows the code:

```python
print("Hello, qubits")
```

When the last line of an example is a value, the book shows that
value, the way the Python prompt does:

```python
2 + 2
```

Some setup, such as imports, runs out of sight so the pages stay
short.

## Versions {.unnumbered}

Every example was tested with Python 3.14, Stim 1.16.0, PyMatching
2.4.0 and sinter 1.16.0. Random results use fixed seeds, so the same
versions on the same kind of computer print the same numbers.
