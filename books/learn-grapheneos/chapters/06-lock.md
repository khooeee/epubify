# The locked phone

Two phones lie side by side. The time is 6:15. Each shows a padlock
above a picture of the sea.

You turned the first one on a minute ago. You unlocked the second at
breakfast, checked the weather, then pressed the power button to turn
off the screen.

Which would you rather lose?

On the first phone a great deal of your data is still unavailable even
to the software that usually reads it. On the second, the weather app
may already be preparing the next forecast. Both can be protected by
excellent screen locks. There's an important difference behind the
glass.

## A computer that wakes up in stages

A phone has to do useful work after a restart. Suppose an update
finishes at four in the morning. You'd still like an alarm at six.

Android has a mode called **Direct Boot**. It lets suitably written
parts of the system and apps work with a limited set of data before
anyone has entered a credential. An alarm app can keep the time it needs
in storage available at this stage.

Android calls this area **device encrypted** storage. The phone can make
its contents available to authorized software during startup. The other
main area is **credential encrypted** storage. This is the normal home
for private app data. Opening it takes a successful first unlock of the
relevant user.

The distinction is about when the keys become available. Both areas are
encrypted. Both still have rules about which app may read which file.

An alarm can therefore ring next to a phone that can't yet open your
normal message history. What a particular app can do at this stage
depends on how its author designed it. Don't count on an arbitrary
travel app to wake you before you've ever unlocked after a reboot.

## Where the secret fits

A large collection of files can be protected with a randomly generated
key. You couldn't conveniently type that key into a phone. Instead the
phone protects the means of getting it back.

On our Pixel several things contribute to that protection. One is your
primary credential, a PIN or passphrase. Another is a secret held by the
hardware. A separate secure element takes part in enforcing delays after
incorrect attempts. The GrapheneOS FAQ calls this part of the
arrangement **Weaver**.

Imagine the difference between a guessing game on your own desk and one
where a clerk controls an essential item and insists on making you wait
between attempts. The phone is designed to keep that clerk involved even
if somebody copies the contents of storage.

The design gives a well-chosen PIN considerable value. It also makes
loss of the correct credential a serious event. The operating system
project has no desk you can visit with a receipt to get back the
contents of that drawer.

## Choosing something you can use

The most important distinction for a short PIN is how it was chosen. The
six digits of a birthday have a very different history from six digits
chosen independently at random. The people around you may know that
birthday already. They might even have organized the party.

For our trip we'll choose a long, unique passphrase for the primary
unlock and practice entering it at home. A randomly generated PIN of
adequate length may work better for someone who must enter it often or
has difficulty typing. Think about the chances of being watched as well
as the chances of forgetting it.

GrapheneOS offers PIN scrambling. The positions of the digits change.
Someone who sees only the movement of your hand gets less from the usual
pattern. Someone who can see the digits themselves may still learn them.
Shading the screen with your body can be a remarkably effective addition
on a crowded platform.

Avoid reusing a banking PIN or the code to the club shed. The shed
combination has been on a piece of tape inside the pump box for years.

## What a finger can do

After the first successful primary unlock, you can use a fingerprint for
convenience when the system permits it. A restart brings you back to the
primary credential. Other conditions can also require that credential
again.

GrapheneOS offers an interesting middle choice. With **two-factor
fingerprint unlock** enabled, a matching finger gets you as far as a
second PIN. You need both to finish that kind of unlock. You can still
use the primary credential by itself.

For a long passphrase this can be a good arrangement. Enter the
passphrase occasionally in a quiet place, then use a finger and a
distinct shorter PIN while out. A person watching the shorter PIN alone
doesn't have your finger. Someone who knows your main passphrase can
still open the phone.

The feature concerns the lock screen. A bank app that asks for a
fingerprint has its own rules. Don't assume the extra lock-screen PIN
will appear in that conversation.

## After breakfast

Once you unlock, the system can use the keys for your ordinary files.
Locking the screen again stops casual access to the interface. It also
brings back restrictions such as the ones we saw for new USB
connections. Ordinarily, the system retains access to the user's
credential encrypted files.

That lets a messenger receive, store and process a message while the
phone is in your pocket. The sandbox still applies. A weather app
doesn't acquire the power to read messages just because their rightful
owner can now open them.

Engineers sometimes call these periods **before first unlock** and
**after first unlock**. First is measured from the most recent boot. One
trip to the home screen in the morning can leave you in the second
period all afternoon, even if you've locked the screen a hundred times.

![On startup ordinary private files are closed. First unlock makes them available to authorized apps. Screen lock leaves them available. Reboot closes them again.](books/learn-grapheneos/figures/locks.png)

## Leaving the phone behind

GrapheneOS has a timer called **auto reboot**. When you lock the phone
the countdown begins. A successful unlock of any user cancels that
countdown. Lock it again and a fresh interval starts. If the phone stays
locked for that whole interval, it restarts.

The documented default for this edition is eighteen hours. Suppose you
lock the phone at 9 p.m. on Friday and leave it on the rack. With the
default, uninterrupted power and no further unlock, it would return to
the before-first-unlock state around 3 p.m. on Saturday. If you turn it
off yourself at ten on Friday, you get the benefit of a shutdown much
sooner.

A shorter interval has a price. Imagine a six-hour timer and an
eight-hour sleep. Your first interaction with the phone each morning may
require the full passphrase. Some incoming information may have to wait
for that unlock. Test that schedule on an ordinary day before relying on
it for travel.

A reboot preserves your stored data. It doesn't retract a message, sign
a thief out of your email on another computer or make a visible
notification private.

## What a stranger sees

Jo sends a trial message. Your locked phone displays her name, the time
of the ride and a door code. You put it face down, then realize that
wasn't much of a security policy.

Decide what the screen should show while locked. You can hide sensitive
notification content or keep notifications off the lock screen
altogether. Check the messenger's own preview choices too. Try it with
an innocuous test message, including any watch or car display that
receives a copy.

For the club, a sound and a prompt to unlock are plenty. You want to
know Jo has news. The rest of the carriage can wait.

## Summary

- Direct Boot lets selected functions work before the first unlock.
- The primary credential and hardware protect access to ordinary private
  files.
- A screen lock leaves an already opened user's files available to
  authorized processes.
- A reboot returns the phone to its startup state. Preview settings
  decide what bystanders see in the meantime.

## Exercises

1. How can a phone ring an alarm after a restart without opening your
   ordinary chat history?
2. At 8 p.m. you lock the phone. At 10 p.m. you unlock it and lock it
   again at 10:05. With an eighteen-hour timer, when would an
   uninterrupted countdown end?
3. Someone learns the extra PIN used with your fingerprint. What other
   information or capability would let them complete an unlock?
4. Why might a commuter choose a longer reboot interval than someone
   storing a spare phone?
