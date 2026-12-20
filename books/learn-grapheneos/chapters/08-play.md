# Google without privileged access

Jo tries an experiment. You put the Pixel down on the kitchen table. She
sends you a message from the other end of the table.

Nothing.

You open the messenger. There it is, complete with a timestamp from two
minutes ago. She sends another while you're watching. It arrives
immediately.

The app can reach its server. So what was supposed to happen while it
was asleep?

## A quiet connection

An app could ask its server for news every minute. Most of the time the
answer would be no. Meanwhile a dozen other apps could be waking the
phone to ask the same question.

A different arrangement lets a server send a notice when something
changes. This is called **push messaging**. Several apps can share the
work of keeping one connection available. On many Android phones Google
Play services handles that job for apps using Firebase Cloud Messaging,
or **FCM**.

Some messengers maintain their own connections. Others support more than
one way to get updates. Some rely on FCM when the app isn't open. You
need to know which sort you have before diagnosing a quiet phone.

For our story the messenger can fetch messages whenever you open it. Its
only background delivery option on Android uses FCM. The app's help page
tells us so. That gives us a concrete reason to consider adding Google
software to the Pixel.

## Three different things called Google

It's useful to separate the pieces.

**Google Play services** is software that other apps can call for
functions such as push delivery. Much of its work happens without a
window on the screen.

**Google Play Store** is the storefront and installer. It also
participates in features such as in-app purchases and app licensing.

**A Google account** is an identity you can present to a service. It can
have purchases, personal information and a history associated with it.

You can have Play services running without having signed in to a Google
account. Push delivery can work that way. Installing apps through the
Play Store requires signing in. A particular app may independently
require an account for some other reason.

The distinction gives us an experiment. We already got our imaginary
messenger from its developer. We can try to fix background delivery
before deciding whether to supply an account to the store.

## Where the software lives

Many phones come with Google Play deeply integrated into the operating
system. GrapheneOS ships without it. If you add it, the official Google
apps run inside the ordinary app sandbox.

How can software built for a special position work without it?
GrapheneOS includes a **compatibility layer**. It adapts the way
requests are handled. Some operations can use an ordinary Android
service. Others can ask you for permission through the standard system
interface. Some features that depend on special privileges remain
unavailable.

Location gives a good example. A mapping app may use an interface
supplied by Play services to ask where you are. In the default
GrapheneOS configuration those location requests are redirected to the
operating system's own implementation. You can give the map location
access without giving Play services continuous access to your location.

Look again at the drawers in chapter 2. Installing Play services doesn't
let it rummage through every app's private files. A messenger can still
walk up to the counter and ask it to deliver something. The sandbox
doesn't make that conversation secret from the service taking part.

## Following a message

Imagine Jo taps Send. The messenger's server wants to reach your
installation. It has a delivery token associated with that app instance.
It uses the push service to get something to the phone.

The *something* matters.

One app might put the words “Meet on platform five” into a notification
payload. Another might send an encrypted message. A third might send a
short signal that causes the receiving app to collect waiting messages
over a separate connection.

FCM protects its network connections. To keep the content secret from
the delivery service, an app needs a design that protects the content
through that service, or leaves it out. You can learn about that from
the messenger's documentation. An icon of a closed envelope on your
screen tells you very little about the payload.

Even a signal with no message text has a destination and a time. Using
Play services without signing in avoids one direct tie to a named
account. There can still be connections, identifiers and records of
activity.

Now make a second distinction. The app that receives a message can
display words on your lock screen after decrypting it. Keeping a message
private in transit and keeping it from the person across the aisle are
two separate jobs.

## Putting it on our Pixel

For the first trial we'll use the main user, called **Owner**. The
[sandboxed Google Play
guide](https://grapheneos.org/usage#sandboxed-google-play) gives the
current instructions. In the GrapheneOS App Store, choosing Google Play
services brings in the Play Store as its companion. The GrapheneOS App
Store supplies updates for these components.

Put them in the same user as the messenger. Leave the location routing
at its default. For reliable push, follow the project's recommendation
to allow Google Play services to run without the usual battery
optimization. The store itself doesn't need that exception for this
purpose.

Some apps settle on a delivery method early in their setup. When
starting fresh with an app that depends on Play, install Play first.
With an existing account, look for a supported way to renew notification
registration. Avoid clearing app storage as a casual experiment. You
might be throwing away the only copy of a conversation or your means of
signing back in.

For our fictional app there's a switch to register again. You turn it
on. The store stays signed out for now.

## A better kitchen test

Leave the phone locked and give it time to go idle. Ask Jo for a
harmless message. If it arrives, try again on the mobile connection.
Then restart the phone, complete the first unlock and repeat.

If the screen stays quiet, separate three events.

1. **Delivery.** Could the messenger and its delivery service connect?
   Are they active in the same user? Does the provider show a successful
   registration?
2. **Display.** Has the messenger been granted permission to show
   notifications? Is the relevant notification category enabled? A muted
   group may behave differently from a direct message.
3. **Attention.** Did a silent setting, a focus mode or the lock-screen
   privacy choice hide the signal you expected?

A new message already sitting in the notification shade is a strong clue
to look at the third event. If new messages consistently appear only on
opening the app, investigate the first, while remembering that opening
it may also trigger a fresh download.

This time the Pixel makes a noise. The locked display keeps the contents
to itself. Jo has sent a picture of the kitchen clock.

## A decision with a boundary

We now have sandboxed Google Play in Owner. Every eligible app in that
user can choose to interact with it. You can leave the phone like this.
For a lot of people the simplicity is worth a great deal.

But remember the club spreadsheet. You would like to run a small club
directory app in a place where it has no Play services to call. You also
want to put the directory away at the end of your shift.

Android has a larger unit of separation than the drawer it gives each
app. It can give you a second set of drawers.

## Summary

- Background delivery can depend on a shared push service even when an
  open app works well.
- Installing Play services, signing in and granting permissions are
  distinct choices.
- Sandboxing limits authority. Apps can still exchange data with
  services they use.
- Diagnose delivery, display and attention separately.

## Exercises

1. Can a messenger use FCM while the Play Store has no signed-in
   account? What could still require sign-in?
2. If a map works with Location denied to Play services, what feature
   might explain that?
3. A delivery service sees an empty wake-up signal. What can it still
   learn about the event?
4. A message is in the notification shade but the phone made no sound.
   Where would you look first?
