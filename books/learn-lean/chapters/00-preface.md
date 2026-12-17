# Preface {.unnumbered}

I can prove that my sorting program always returns a list
in order. The proof fits on a small screen. So does the
program. It throws away every item you give it.

Which line of the proof would you challenge?

Keep that question in mind as you read. In chapter 7 we'll
meet the sorter and decide what it would take to trust a
replacement. By chapter 12 we'll be asking much the same
question about a tool that could quietly erase a colleague's
work.

## A dozen small programs {.unnumbered}

This book is for people who write software. If you've written
a function, used a list and chased a bug, you know enough
to begin. You can leave the laptop closed.

The Lean 4 programming language lets us write an ordinary
function and a precise claim about that function in the same
file. Its proof assistant helps us build evidence for the
claim. We'll read the program, try to break the claim and
follow the evidence a few lines at a time. When we get stuck,
we'll ask to see the goal that remains.

The projects come in three groups.

- **Small promises.** Chapters 1–4 start with an editor's
  undo stack, a retry, a configuration system and a store
  with two writes in flight.
- **Larger inputs.** Chapters 5–9 reverse a log, keep a queue,
  sort jobs and build an optimizer and compiler for a ticket
  machine. Induction lets us handle inputs of any size.
- **Sharing work.** Chapters 10–12 follow two edits to the
  night bus website. We'll build a diff, replay changes and
  prove when a three-way merge must stop. This is our own
  whole-file model, inspired by Git™.

The main thread is learning to choose a useful promise. Each
chapter ends with questions you can answer in your head. The
answers are in Appendix B. For the symbols and tactics, keep
a finger in Appendix A.

## How much to trust {.unnumbered}

A proof settles a particular statement about particular
definitions. We can check the statements in this book by
machine. Connecting a definition to a real editor, a real
ticket machine or the Git implementation is a separate job.
We'll pause at those boundaries as we come to them.

## Versions {.unnumbered}

The examples ran with the Lean 4.37.0 compiler and its bundled
library on macOS 27.2.1, Apple silicon. They use the default
imports alone. Every example ran, including the deliberately
failed proof attempts. Successful blocks share a single file.
Failed attempts leave that file untouched. The build treats
warnings as errors and omits compiler file locations from the
printed messages.

This independent book has no affiliation with or endorsement
from Lean FRO or the Git Project. The Lean name is a trademark
of Lean FRO. The Git name is a trademark of Software Freedom
Conservancy, Inc.
