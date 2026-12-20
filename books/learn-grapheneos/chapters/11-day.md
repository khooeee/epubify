# The everyday phone

It's Wednesday. The tickets go on sale at noon. You've allowed half an
hour to buy four of them, which seems generous until the website opens
an approval request on a phone you aren't carrying.

The old phone is at home. The new one shows the correct bank balance.

We've just discovered the difference between installing an app and
moving a life.

## The last step of a purchase

A bank may treat reading statements, registering a device and
authorizing a payment as different activities. Each can involve a
different combination of services. Your password may get you as far as
the balance. The bank may have enrolled your old phone separately for
approvals.

Before changing anything, find out how the bank moves that authority.
Use a channel you know belongs to the bank. Some moves retire the
previous device immediately. Arrange a fallback and understand the
effect on the old phone before starting.

GrapheneOS adds a second consideration. An Android app can depend on
Play services. It can also ask a server for an assessment of the
environment it's running in. The bank may accept only certain results.
Installing sandboxed Google Play can satisfy a software dependency while
leaving that policy decision unchanged.

In chapter 5 we verified our chosen operating system. A bank asking
whether a device belongs to a set it has chosen is asking a different
question. A phone can pass your check and fail the bank's.

Start with the latest system and the bank's official app. Consult the
current [banking guidance](https://grapheneos.org/usage#banking-apps).
If the app needs Play services, check they're in the same user. Record
the exact step that fails. A message about an unregistered device calls
for a different conversation with support than one about an unsupported
operating system.

If the bank won't support the combination, check whether its website and
an approved alternative method of authorization will do the job. Resist
offers to install a specially modified banking app. You're about to
entrust this software with a very consequential decision.

In our story the bank offers a supported way to approve from the old
device until the change is complete. You buy the tickets at home that
evening and arrange the move on Thursday.

## Paying at the counter

At the station café there will be another kind of transaction. Your
phone has a short-range radio called **NFC**. It can talk to compatible
readers and tags. A working radio is only part of what makes a
contactless bank card work on a phone.

There's the wallet software, the issuer's willingness to provision the
card and the wallet provider's device requirements. Google publishes
[security requirements for contactless
payment](https://support.google.com/wallet/answer/12200245?hl=en) that
exclude modified operating systems. Plan on using another method for
Google Wallet tap-to-pay on GrapheneOS.

A boarding pass with a barcode, an online purchase and a contactless
card at a counter can all appear under the heading “wallet.” Success
with one predicts surprisingly little about the other two. Some banks
offer their own payment arrangements. Check the actual issuer and
country.

There's a card in your other pocket now. It has excellent battery life.

## The ticket itself

The railway offers a web ticket and an app. You can open the web page in
Vanadium and save an allowed PDF. Check the conditions. Some railway
tickets have a changing code, require activation or are tied to an app
and a particular device. A photograph of yesterday's screen may be
useless at the gate.

Our fictional operator explicitly accepts the printed PDF and the
original PDF shown on a screen. You download it, temporarily disconnect
and open the file through the viewer. Check the return journey too. The
email confirmation looks almost identical to the ticket until you get to
the bottom.

The four bookings are on separate pages. You send each rider their own
ticket using the operator's permitted method. The rest stay out of the
group conversation. The same rule that protected the pickup list works
nicely for booking references.

## Messages and the mobile line

The kitchen test used Wi-Fi. On Thursday take a short walk outside its
range. Check a normal call, an ordinary text and the group messenger.
They take different routes. Being able to send a message over data gives
little evidence about a carrier's support for voice calls.

If your service uses an **eSIM**, the subscriber information can be
provisioned electronically. GrapheneOS has an eSIM support option under
Network & internet. Its management function can work without installing
Google Play. The carrier still decides how to issue or transfer service.
A QR code supplied for one activation may have limited reuse. Confirm
the process before you remove the old arrangement.

Features such as Wi-Fi calling and richer messaging depend on the
carrier, app and configuration. If the club relies on one, try that
exact combination. Ask Jo to tell you which kind of message she
received. An app falling back to another transport can alter the privacy
you expected.

## Getting to the right entrance

A map does three jobs on the way to the station. It draws the streets,
estimates where you are and works out a route between two points. Each
can have a different dependency.

A downloaded map can draw streets without a network. The phone can
receive satellite signals to estimate position outdoors. A route planner
might still submit both endpoints to a server. Check whether your app
includes local routing for the kind of journey you're making. Walking,
cycling and transit can have different coverage.

For this trip we download the surrounding area and look up the step-free
entrance in advance. At the station the roof can make satellite
reception poor. A clearly written street name in the route notes may
help more than repeatedly tapping the location dot.

If you have no use for background tracking, start with Location while
using the map. Check what happens after the screen sleeps if you expect
turn-by-turn directions.

## A photograph at the rack

The built-in GrapheneOS Camera normally strips most EXIF information
from a captured still image, retaining orientation for display. EXIF is
information stored alongside the picture, such as camera settings and
sometimes position. Other camera apps have their own choices. Don't
extend the still-image rule to every video or imported file.

Look at the picture itself. A station sign, a reflection in a window, a
luggage label and the barcode of a ticket can all say where you are or
who you are. No metadata setting will remove a return address written on
a pannier.

Jo turns the bag around before she takes the picture.

## The lift home

Kit will drive the last few miles. If you want **Android Auto**,
GrapheneOS offers it through its App Store with sandboxed Google Play.
Under Settings, Apps, Sandboxed Google Play, look for the Android Auto
controls. The system asks you to allow the integration needed for a
wired or wireless connection.

Start with the connection you're using. Wired operation generally needs
fewer permissions, although some cars require the wider set even with a
cable. Notification access is a separate choice. Apps you expect to see
on the car display need to support Android Auto and meet the
installation requirements in the [usage
guide](https://grapheneos.org/usage#android-auto).

Set it up and test it while parked. Ask who will be sitting beside you
when notifications appear. The club directory belongs in a closed
session. The address of Kit's home can travel in Kit's head.

## Summary

- Test a complete activity, including approval, offline use and the
  return journey.
- Software dependencies and a provider's acceptance policy can fail
  independently.
- Calls, messages, payments and tickets use different services.
- A map, a photograph and a car display each reveal information in more
  than one way.

## Exercises

1. The bank app shows your balance but approvals appear on the old
   phone. What is the first thing to establish?
2. Why would successfully reading an NFC tag tell you little about
   tap-to-pay?
3. An offline map displays your street but won't compute a bicycle
   route. Which pieces are working, and what might be missing?
4. The camera removed location metadata. Give two ways a photo can still
   reveal the station.
