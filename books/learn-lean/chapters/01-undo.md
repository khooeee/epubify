# One press of Undo

```{.lean .hide}
-- 01. One press of Undo
```

The cursor blinks at the end of a paragraph. You select a word,
start typing, and realize too late that you selected the entire
paragraph. Your hand goes straight to Undo.

For a second, while the screen catches up, you know exactly what
you want back. Every letter. The odd double space after the third
sentence. The typo you were about to fix.

There is another demand hiding in that small gesture. When you
press Undo a second time, you expect to undo the edit you made
a minute ago. The first press had better leave the rest of the
history alone.

Let's build the part of an editor that remembers old drafts.
By the end of the chapter we'll have a proof that a save followed
by a pop gives you both things back, for every draft and every
history.

## A shelf of drafts

A history is a list of strings, newest first. When the editor is
about to replace a paragraph, it hands us the old one. We save
it by adding one item to the front.

```lean
def save (draft : String) (past : List String) :=
  draft :: past
```

Read `def` as “define”. The function has two inputs. Each name
is followed by a colon and the kind of value it takes. `String`
means text. `List String` means a list whose elements are text.
The language uses spaces for application. In `List String` we
apply the type constructor `List` to the type `String`. In
`save "rain" []` we apply a function to two values.

The body starts after `:=`. Two colons together, `::`, put an
element at the head of a list. You can imagine a stack of paper
drafts. The latest goes on top. The rest of the stack stays
intact underneath it.

```lean
#eval save "rain" ["mist", "fog"]
```

The command `#eval` runs a piece of code and prints the result.
Throughout this book, the dotted line in the margin marks what the
computer printed. A solid line marks the code that produced it.
Some successful commands have nothing to say.

We left the return type off `save`. The type checker worked it
out from the two inputs and the operation between them. We can
ask what it learned.

```lean
#check save
```

A type is already a promise. Hand this function a draft and a
history and the result will be a history. A function that returns
an empty history every time could keep that promise. We'll need
a more demanding one.

## The bottom of the stack

What should Undo do in a brand new document? Returning a blank
paragraph would be dangerous. A blank paragraph might be just
what we saved. We need a way to say there's no saved draft.

A value of type `Option String` has two forms. The value `none`
means there's nothing there. The value `some s` carries a string,
which can be empty. Our successful answer needs to carry two
things together, so we'll give `some` a pair.

```lean
def undo : List String → Option (String × List String)
  | []      => none
  | s :: ss => some (s, ss)
```

The arrow separates input and output. The cross joins the two
types of a pair. Read the whole line aloud. Given a list of
strings, undo may return a string and a list of strings together.

Each line starting with a bar handles one shape of the input.
The empty list matches the first. Every other list has a first
element and a remaining list. The pattern `s :: ss` gives those
two pieces names. On the right of the double arrow we use both.

Try a fresh editor, then one in which we just saved a completely
blank draft.

```lean
#eval undo []
#eval undo (save "" [])
```

In the second call, the inner parentheses keep the arguments
of `save` together. This time there really is a draft to restore.
An interface that collapsed those answers would leave the editor
guessing.

## From a test to a theorem

Here's a perfectly good test. Save a draft, undo it, and compare
the result with the draft and the history we started with.

```lean
example :
    undo (save "rain" ["fog"]) = some ("rain", ["fog"]) := by
  rfl
```

There are three signs here worth keeping separate. The single
colon introduces the claim. A single equals sign *inside* the
claim says two values are equal. The `:=` introduces our evidence.
`by` says we'll supply that evidence with a series of instructions
called **tactics**. This series has one instruction.

`rfl` stands for reflexivity. Its simplest use proves that a thing
equals itself. Here the two sides look different. To understand
why it works, follow the left side with your finger.

First open `save`. We get a list starting with “rain” and ending
with the old list containing “fog”. Now open `undo`. The list
has a head, so the second pattern applies. It takes that head and
that old list and wraps the pair in `some`. The right side is
already sitting there in precisely that form.

Which step depended on the weather?

We used nothing about the strings. We didn't even look inside
the old list. Give the two unknowns names and try exactly the
same argument.

```lean
theorem undo_save (s : String) (past : List String) :
    undo (save s past) = some (s, past) := by
  rfl
```

This is our first **theorem**. It gets a name because we may
want to use it later. Its two inputs are arbitrary. Imagine
someone else gets to choose them after we've finished the proof.
They can choose a million entries for `past`. They can choose a
draft that already appears on the stack. They can pick two empty
values. We made no demands on either one.

The crucial detail is that `save` always builds a list with a
head. Even when `past` is unknown, the outer shape is certain.
That's enough information to select the second line of `undo`.
The checker can see that both expressions reduce to the same
thing. This kind of sameness is called **definitional equality**.

There's a useful habit to pick up here. Read a theorem twice,
once with the names in place and once with a mischievous
choice of values. Let `s` itself be a draft that has just
been undone. Let the first two entries of `past` be identical.
An implementation that quietly removed duplicate entries
might look tidy on screen. The right side of `undo_save`
still contains `past` exactly as we received it. That rules
the tidying out.

## Reading the receipt

A named proof can be used like a function. Supply a draft and
a history, and you get evidence of the claim for those inputs.
The tactic `exact` hands the current goal a finished proof.

```lean
example :
    undo (save "sea" []) = some ("sea", []) := by
  exact undo_save "sea" []
```

The goal is the claim we still owe. Once we supply evidence of
that exact claim, the goal disappears. Tactics construct evidence
and a small part of the proof assistant called the kernel checks
it. That separation will matter when we ask a tactic to do much
more work than `rfl` just did.

We can also ask which axioms a theorem used. An axiom is a
statement accepted as a starting point without a proof.

```lean
#print axioms undo_save
```

That is a reassuringly short answer. There is still one awkward
question to ask about the editor.

## A bug outside the proof

Imagine the caller has already replaced the paragraph by the
time it calls `save`. It passes in the new text. The user presses
Undo and gets exactly that new text back. Our theorem holds for
this call. In fact it explains the bug perfectly.

The storage routine returns the string it received. The editor
has a separate obligation to pass the previous contents *before*
an edit takes effect. We could put the current text and the
history together in one editor state and prove a law about an
edit followed by Undo. That would move the boundary out by one
function. It would still leave the cursor position, the selected
text and the contents of the file on disk for another day.

When you read a theorem, try drawing a line around the functions
it actually names. Then look at the first caller outside that
line. Often you'll already know the next theorem worth writing.

## Summary

- A pattern can select a branch even when some inputs are unknown.
- A proof with arbitrary inputs covers every choice of those inputs.
- A caller can meet the types and still save the wrong draft.

## Exercises

1. Which result distinguishes an empty stack from a saved blank paragraph?
2. Suppose Undo always returned the correct draft and an empty history. Which small test might miss the bug?
3. Why can `rfl` choose a branch of `undo (save s past)` when it can't choose a branch of `undo past`?
4. What extra state would a promise to restore the selection need?
