# What GrapheneOS changes

Mina has sent a drawing of the bicycle compartment. Your phone makes a
little preview before you decide whether to open it.

Pause there. The phone has already done some work on something that came
from outside. Somewhere, a program read the instructions that describe
the picture and decided how much memory to set aside for the result. It
had to make decisions about sizes, shapes and formats.

You haven't touched a thing.

That little preview helps explain a surprising amount of the engineering
in GrapheneOS.

## Work the phone does for strangers

There are many ways to get a phone to do work. A website sends a font. A
nearby accessory offers a connection. Somebody plugs a device into the
charging port. A caller sends sound in a format that has to be decoded.

The collection of ways an outsider can reach code on the phone is called
its **attack surface**. Some of that work is essential. You bought the
phone partly because you want people to call it.

For other work, timing matters. You might want to plug a keyboard in
while writing a ride report at your desk. When your phone is locked in a
bag on a luggage rack, a new keyboard would be quite a surprise.

GrapheneOS makes a choice for you here. With its usual USB setting, a
locked phone will charge, but a newly attached device doesn't get a data
connection. The restriction reaches down to the USB controller on
supported hardware. The system has less to do with an unfamiliar object
at the end of the cable.

An existing connection can continue when you lock the screen. That
detail matters if you picture the setting as an emergency disconnect.
Unplug an accessory you have finished using.

Look at the shape of this defense. The system asks whether the work
needs doing at all, and when. Every piece of code it can leave idle is
one fewer piece that has to get an unfamiliar conversation right.

## When the work is necessary

Back to Mina's drawing. We want the preview. Suppose the program
rendering it has a mistake involving memory.

A program might reserve room for a row of pixels, draw it, then give the
room back. If it later tries to use that space again, some other part of
the program may already be keeping something there. Engineers call this
a **use after free**. It can wreck the result, crash the program or, in
some circumstances, give an outsider influence over what the program
does.

A **memory allocator** is the part of a program that hands out these
pieces of room and takes them back. GrapheneOS provides a hardened
allocator for native software. Among other precautions, it can keep
returned memory out of circulation for a while. This gives a stale
reference less chance to touch some other useful object immediately.

Our Pixel also has hardware **memory tagging**. Imagine a ticket for a
particular numbered seat. The ticket carries a second mark for this
performance. You need the right seat and a matching mark. Come back
tomorrow with today's ticket and the seat number may be right while the
mark is wrong.

The processor can compare a tag associated with a memory reference with
one on the memory being accessed. A mismatch can bring the offending
program to a halt. Tags have a limited range. Matches can occur by
chance, and many kinds of software error are outside the scope of this
check.

GrapheneOS uses this hardware in the base system and with compatible
apps. You benefit from it while looking at pictures, with no decision to
make about each one.

## The value of a crash

A preview vanishes and the app closes. This is inconvenient. It can also
be a much better outcome than letting a program continue after losing
track of its memory.

A crash by itself tells you very little about anybody's intentions. Mina
can send a perfectly ordinary drawing that happens to reveal a bug in
your viewer. You might see a GrapheneOS report indicating a memory
error. Read the report before making changes. Look for updates to both
the app and the OS. See whether the developer already knows about it.

There are compatibility options for individual apps that struggle with
the extra checks. Enabling an exception can make an app appear reliable
again while the original fault remains. If a train operator has a
working website, you have another option while waiting for a fix.

You can make a better decision if you distinguish the fault, the thing
that detected it and the symptom you noticed.

## Keeping mistakes local

Suppose the program does go wrong and none of those checks catch it. Now
its privileges matter.

Picture a browser with a separate process responsible for turning a web
page into what you see. That process needs to handle an enormous variety
of material. It has little reason to open your club database. A
restricted process can do the risky work and request particular tasks
from more trusted parts of the browser.

GrapheneOS ships **Vanadium**, its hardened browser based on Chromium.
It also supplies the system WebView used to display web content inside
many apps. Two very different icons can depend on a common component for
reading a web page.

That gives a browser update quite a reach. It also gives you a reason to
care about a built-in component even if you prefer another browser. An
app can bring its own engine, so the reach has limits.

The same principle operates at other levels. The app has a sandbox. A
component inside it may have a tighter one. Below both, the kernel
enforces rules and has hardening of its own. An error in a small part of
the system can stay a small problem if it has little authority and few
ways to enlist help.

## A change you can see

Most of the work so far happens below the settings screen. Now consider
a feature you will actually touch.

A bicycle level app for setting up a saddle needs to know which way the
phone tilts. A ticket wallet has little reason to know. Motion sensors
that many Android apps can ordinarily use without a question come under
a separate Sensors control in GrapheneOS. You can limit them for the
wallet.

That solves a different problem from the drawing. The wallet might be
perfectly correct software doing exactly what its author intended. You
simply prefer to give it less information.

This distinction is worth keeping when people ask whether GrapheneOS is
useful if you still run the same apps. A more cautious memory allocator
can help with a mistake in a program you trust. A smaller grant can help
with an intention you don't share. Keeping the app can make sense in
either case.

## The part that changes next week

Hardening buys time and limits damage. A repair to the faulty code does
something more direct. Once installed and in use, it removes that
particular error.

Phones have a long list of authors. The people maintaining the browser,
the chip vendor and the operating system project may all have fixes to
deliver. The phone you choose decides how long they can keep doing that
together.

Jo sends a link to a secondhand phone that looks like a bargain. We have
a much better question for the seller now than how many scratches there
are on the back.

## Summary

- Phones process outside input even when you haven't tapped anything.
- Reducing attack surface means doing less unnecessary work for
  outsiders.
- Hardened memory handling can turn some errors into a stopped program.
  Sandboxes limit what a running program can reach.
- Permissions also matter when software is working exactly as intended.

## Exercises

1. A keyboard was connected before you locked the phone. Why might it
   still work under the usual USB setting?
2. A viewer crashes on an ordinary club drawing. What two explanations
   could account for the timing without blaming the sender?
3. Why care about the system WebView if you use a different browser?
4. A level app accurately measures tilt and quietly records each
   reading. Which part of this chapter helps you reason about that
   behavior?
