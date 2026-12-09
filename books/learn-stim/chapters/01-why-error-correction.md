# Why quantum computers need error correction

Your laptop takes billions of error-free steps every second. Its
bits are big, sturdy things: a bit is a voltage, held by millions of
electrons. A stray bump of heat can't flip it. Errors happen so
rarely that programmers almost never think about them.

Quantum computers are different. Their bits, called **qubits**, are
single atoms, single particles of light, or tiny circuits cooled to a
hair above absolute zero. They are fragile by nature. A little heat,
a stray magnetic field, or a control pulse that is slightly off, and
the qubit drifts away from what it stored.

This chapter explains why that matters, what we do about it, and why
a simulator called Stim is the tool researchers use to design the
fix.

## How fragile is fragile?

The best quantum hardware today gets roughly one operation in every
few hundred to a thousand wrong. That sounds good until you count how
many operations a useful program needs.

The famous quantum algorithms, such as breaking today's encryption or
simulating new materials, need billions of operations. If one in a
thousand fails, a billion-step program fails about a million times.
The answer is noise.

So we need error rates around one in a billion or better. Engineering
alone won't get physical qubits there. Better hardware helps, but
we need a different idea.

## The idea: spread one qubit across many

Classical computers met this problem decades ago, in noisy radio
links and scratched CDs. The fix was redundancy. Store each bit
several times, check the copies against each other, and repair the
odd one out.

Quantum error correction is the same idea with quantum rules. We
spread one **logical qubit**, the one the program cares about, across
many **physical qubits**, the fragile ones in the hardware. Then we
check them, again and again, for signs of damage, and repair it.

There are catches, and much of this book is about them:

- You can't simply look at a qubit to check it. Looking changes it.
- You can't copy a qubit. Quantum rules forbid it.
- Qubits suffer more kinds of errors than bits do.

The solutions are clever, and they work. In 2024, a team at Google
showed a logical qubit whose error rate fell as they made it bigger,
using the surface code you will build in chapter 12. That is the
whole point: add more qubits, get fewer errors.

The price is size. A good logical qubit can take hundreds or
thousands of physical qubits. Designing schemes that use fewer, and
proving they work, is an active research field.

## Why we need a simulator

Before anyone builds an error-correcting chip, they simulate it. They
run the circuit millions of times on a classical computer, with
random errors sprinkled in, and count how often the logical qubit
survives.

Simulating a quantum computer is usually hopeless. To track 50 qubits
exactly, you need about a quadrillion numbers, which is around 18
petabytes of memory. Each extra qubit doubles that. That blow-up is
why people build quantum computers at all.

But error-correction circuits use a limited set of operations. For
circuits built only from those, there is a shortcut, known since the
1990s, that tracks the state with a small table instead of a huge
list of numbers. Chapter 5 shows how it works.

**Stim** is a simulator built on that shortcut, and built for speed.
Craig Gidney wrote it at Google Quantum AI and published it in 2021.
It can simulate circuits with thousands of qubits and sample millions
of noisy runs in seconds. It became the standard tool for this work.

Stim is a Python package. Here is the version this book uses:

```python
import stim
stim.__version__
```

## What Stim is not

Stim is not a general quantum computer simulator. It can't run every
quantum algorithm, because most algorithms need operations outside
its limited set. It doesn't model every physical detail of real
hardware either.

What it does is answer one question very well: if this circuit runs
with this much noise, how often do errors get through? That is the
question at the heart of error correction, and the question this book
is about.

## How the book builds up

We start small. Chapters 2 to 5 teach just enough quantum computing
to read Stim circuits: qubits, measurement, gates, entanglement, and
the shortcut behind Stim's speed.

Then we add noise and fight it. You will build a **repetition code**
by hand, the simplest error-correcting code, then teach Stim to watch
it for errors, then hand those warnings to a **decoder** that decides
what went wrong.

Finally, we scale up to the **surface code** and measure its
**threshold**: the noise level below which making the code bigger
makes it better. That one number decides whether a quantum computer
can work at all.

## Summary

- Qubits are fragile. Today's hardware gets about one operation in a
  few hundred to a thousand wrong.
- Useful quantum programs need billions of operations, so they need
  far lower error rates.
- Error correction spreads one logical qubit across many physical
  qubits and repairs damage as it happens.
- Stim simulates error-correction circuits quickly, by using a
  shortcut that works for the limited operations they need.

## Exercises

1. A program needs ten million operations. Each fails with
   probability one in a thousand. About how many failures do you
   expect in one run?
2. Why can't engineers simply build better qubits instead of using
   error correction?
3. Name two ways quantum error correction is harder than storing
   three copies of a classical bit.
4. Why can't a general quantum simulator handle a few hundred qubits,
   while Stim can handle thousands?
