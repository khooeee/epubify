# Installing GrapheneOS

There's an uncomfortable moment in the installation. You have just spent
the better part of an evening arranging for a phone to run trustworthy
software. You turn it on and the first thing it does is warn you about
the operating system.

On our Pixel that can be a sign of success. To understand the warning,
we need to know what the phone was prepared to believe when it left the
factory, and what we've asked it to believe now.

## Before the first erasure

**Unlocking the bootloader erases the target phone. Flashing replaces
its contents. Locking the bootloader erases user data again.** Treat
everything on the target as disposable before beginning. Leave your
other phone out of the installation.

The installation guide is a live tool. Open the [official GrapheneOS web
installer](https://grapheneos.org/install/web) on a trusted, up-to-date
device. Read through the whole page before proceeding. Confirm the
domain, supported target, host system and browser. Use its current
instructions for the actual installation. Put this book aside while the
installer is running.

If you're converting your only phone, pause here. Imagine it already
erased. Can you open your email from another device? Can you get a
second factor for every important account? Do you have the means to
reestablish mobile service? Have you opened a backed-up photo and
checked how the messaging app transfers history? Read chapter 13 before
you commit.

An empty new phone makes the puzzle easier. We'll follow that case.

## What happens when you press Power?

The first software to run on a phone is small and closely tied to the
hardware. It checks the next software it loads. That software checks
further stages. Eventually a program called the **bootloader** decides
whether to start the operating system.

How does a check survive a change to the system every few weeks? It
would be awkward to put a list of every future file into a chip at the
factory.

Instead, the builder of a release signs information describing the
software. A signature can be checked with a corresponding public key.
The phone can keep a trusted key and accept a succession of releases
signed by its holder. The key used to sign those releases stays with the
builder.

The signed information includes a way to check the data on the system
partitions. Large pieces of the system can be verified as they're read.
Alter a protected piece and the phone can detect the inconsistency. This
arrangement is called **verified boot**.

An old release may also carry a perfectly valid signature. **Rollback
protection** lets the device remember minimum acceptable versions for
protected components. The distinction is between software the builder
once approved and software still recent enough for this phone to accept.

These checks concern the system. They leave you free to change a photo,
add a rider to an address book or install an app.

## Giving permission to replace the system

Out of the box the Pixel starts with the manufacturer's trust decisions.
We want to establish a new one for the operating system. That takes
several deliberate actions.

First, in the original operating system, the owner enables the option
that permits bootloader unlocking. Chapter 4 introduced that switch. At
this point the bootloader can still be locked.

Next the phone enters **Fastboot Mode**. The bootloader is running and
waiting for instructions. The usual Android home screen hasn't started.
The computer talks to that interface over a USB data connection.

The web installer uses a browser capability called WebUSB. You authorize
the site to talk to the specific device. A browser can be perfectly good
for buying a train ticket and lack this capability. If the phone doesn't
appear at this stage, check the installer requirements, cable, direct
port and device mode before drawing conclusions about the operating
system.

The unlock request leads to a decision on the phone itself. Confirming
it wipes the phone. Someone with physical access shouldn't be able to
replace your system and carry on using your old personal data in the
replacement.

## An interval of trust

Between unlocking and relocking, the computer, the installation page and
the things you put on the phone deserve particular attention. You've
deliberately relaxed a check.

The installer obtains a factory image for the device. A **factory
image** is the material needed to establish a complete installation. It
includes more than the Android interface you'll see at the end. The
installer writes firmware and system software and arranges for the Pixel
to recognize the alternate operating system's verification key.

The phone may restart into a bootloader screen during the process. Allow
the installer to manage it. A familiar screen appearing in the middle
doesn't tell you the job is over.

If anything fails, keep the exact error and the current device state.
Consult the troubleshooting directions or the [project's support
channels](https://grapheneos.org/contact#community) before improvising.
Avoid posting identifiers or photographs containing sensitive details. A
locked device with an incomplete installation is a particularly poor
place to discover what was missing.

## Closing the interval

Once the official installer reports successful flashing and directs you
to lock the bootloader, follow its locking step and the confirmation on
the Pixel. This is the other wipe. There's a good reason we haven't set
up the bank yet.

A locked bootloader can now enforce verification for the installed
system. Boot GrapheneOS as directed. During setup leave the recommended
option to disable OEM unlocking selected. You are removing permission to
request a future unlock easily. The lock has already been put in place.

![The Pixel moves from locked with its original system through an unlocked installation to locked with GrapheneOS. Each lock-state change wipes data.](books/learn-grapheneos/figures/boot.png)

There are two separate questions to answer at this point.

1. Is the bootloader enforcing its checks?
2. Is the alternate system the one you meant to trust?

A locked phone running somebody else's signed build might give a very
satisfactory answer to the first question.

## Reading the notice

On our Pixel the alternate OS notice at startup displays an ID derived
from the public key used for verified boot. The notice tells you that an
alternate system was selected. A warning that the bootloader is unlocked
would mean something different.

Compare the **entire** displayed value with the official verified boot
key hash for the exact model on the [installer's verification
page](https://grapheneos.org/install/web#verified-boot-key-hash).
Consult a separate trusted device for the reference if possible. A
comparison with a value supplied by the same untrusted seller who handed
you the phone would be a weak check.

There's no hash printed in this book. The live page identifies the right
device and the current reference. If you can't establish a match, stop
before entering personal information and resolve the discrepancy.

Why compare this string when you've already locked the bootloader? The
phone can faithfully enforce a choice without knowing which project you
intended to choose. You're the one with that knowledge.

## Letting another device ask

GrapheneOS includes **Auditor**. For a local check you can use another
suitable Android device as the verifier. The phone under examination is
the *auditee*. The verifier issues a fresh challenge. The phone returns
evidence tied to that challenge and backed by its hardware. The result
is evaluated on the other device.

In the [Auditor tutorial](https://attestation.app/tutorial), the cameras
and QR codes carry this conversation. After an initial pairing, later
checks can use the relationship already established with that particular
phone. An optional remote service can perform periodic checks.

This is **attestation**, a way to provide evidence about a device to
another party. It has a scope. A result about the boot state can't tell
you whether a rider really wrote a message or whether yesterday's
spreadsheet was accidentally made public.

## The next restart

The room is quiet again. Both phones are on the table. You've done
something quite specific. You've arranged for the new one to check the
system it starts, and you've checked the identity of the system you
chose.

The next question is more personal. When the phone starts that system in
an empty railway carriage, which of your files can it open without you?

## Summary

- Preserve the data and access you need before any unlock, flash or
  relock.
- Use the live official installer for the actual device. Finish flashing
  successfully before following its relocking step.
- A locked bootloader enforces a trust decision. Compare the alternate
  key ID with an independent official reference.
- Attestation lets another device evaluate evidence about the phone.

## Exercises

1. The OEM unlocking switch is on. What do you know about the
   bootloader's current state from that fact alone?
2. Why is a release signature alone insufficient to prevent installing
   older software?
3. A seller supplies a signed system, a locked bootloader and a printed
   key hash. What would you compare independently?
4. Would a successful Auditor check settle whether your club file was
   shared with the wrong person? Explain.
