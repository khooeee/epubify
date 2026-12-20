# Designing your own setup

At 9:10 on Friday evening the Pixel makes a small noise against your
keys. You take it out of your pocket. The screen tells you there's a
message. You unlock it.

A bicycle hangs from a hook in a train compartment, its back wheel a few
inches clear of the floor. Under the picture Jo has written, “It fits!”

The hardest part of the trip, it turns out, was finding a hook wide
enough for a mountain bike tire.

The phone is safely in your hand. Let's take the picture apart one last
time.

## Why the picture arrived

Jo took a photo and chose to share it. Her messenger needed access to
that picture. Depending on how she took it, the picture might have
started in the app's own storage or arrived through a system picker. The
rest of her photo library could stay out of the conversation.

Her messenger knew which conversation to use. Our messenger had access
to three mobile numbers and their associated names. It could keep its
own list of who was in the conversation. No direct read of the club
directory was required to make delivery possible.

While the screen was off, a push service helped our app learn that
something had arrived. In this setup Play services was available in
Owner. The phone had been unlocked since its last restart. The messenger
could work with its ordinary files in the background.

The mobile network carried data. The service handling the conversation
had its view of the event. The carrier had another. Those observations
didn't include a magic list of everyone in your contacts. They didn't
disappear just because the messenger had a small view of that list
either.

The system signaled you. The lock screen withheld the text. Your finger
and the extra PIN let you in. The software that drew the photograph
benefited from the hardening we met in chapter 3.

Several independent choices produced an entirely ordinary result.

## A page for the next phone

You can fit the important decisions about this Pixel on a page. Imagine
writing it for yourself a year from now, when you're setting up a
replacement with a train to catch.

**Keep working.** Calls and messages from the riders, the ticket without
a signal, the bank approval method, a way into email without the phone,
and a map of the station.

**Keep apart.** The member directory and personal chat. Backup recovery
material and the backup it opens. A public ride photo and the label on a
rider's bag.

**Main user.** Put the personal messenger, camera, map and ticket viewer
in Owner. Install sandboxed Google Play for delivery. Decide on store
sign-in when choosing the source of each app. Allow the messenger the
contact details it needs. Give the viewer the Ride folder. Keep the
level offline.

**Club user.** Keep access to the membership service here. Leave Play
out unless a real dependency emerges. Check that changes have reached
the server and end the session after a shift.

**When locked.** Hide private previews. Keep the normal USB protection
and the long-lock reboot timer. Remember that the primary passphrase is
needed after a restart.

**When missing.** Use the printed details, the carrier's established
support channel and the trusted computer. Check sessions. The second
officer can cover the club. The recovery record is in its agreed safe
place.

Keep actual secrets out of this page. Its job is to explain decisions. A
lost copy shouldn't open any doors.

## Change one thing about the rider

Mina has a similar Pixel. Her club job involves looking after a
one-night support line. Every rider must be able to reach her after
everyone else goes to bed.

Our arrangement for Club would fail her immediately. She could keep the
duty channel in Owner for that night and reserve the secondary user for
the full directory. She could instead keep Club running and deliberately
check how incoming notices reach her while another user is in front.
She'd want to test a locked screen, any quiet hours and the effect of a
restart.

The dry run would include somebody calling from a number absent from her
contacts. A filter that works beautifully on a personal phone could
silence the one rider who needs a lift.

Now think about Kit. He has no duty phone. His priority is being able to
hand a child the unlocked phone for twenty minutes on the train without
exposing work mail. Limited lock-screen previews have little bearing on
that problem. A carefully prepared guest or separate user with suitable
apps would give the child a more appropriate place to be. He'd check
what that user could see and whether returning to his own required
authentication.

Same platform, different successful outcomes. Appendix A offers three
other starting points.

## A way to make changes

An urge to improve things tends to arrive in batches. You read three
discussions, change the DNS provider, install a VPN, move the messenger
into another user and turn off several permissions. The next morning the
phone is wonderfully quiet.

It will take some work to discover why.

Begin with an observation you can repeat. Jo can send a message while
the phone has been idle. You can open the ticket with no network. Club
can reach the directory while its user is active. Write down the result
you expect.

Next, state a reason for one change. Perhaps the level doesn't need to
go online. Deny Network to that app. Tilt the phone. Check whether it
still works after closing and reopening it. If the level needs online
calibration once a year, you have a precise exception to consider.

Before changing the next thing, decide how to undo the first one. A
permission toggle is easy to revisit. Removing an app with unsaved data
or deleting a user is a different kind of decision. Give those changes a
slower afternoon.

A successful test has a scope. The fact that the level still displays an
angle tells you it can measure offline. It doesn't establish everything
the developer does with measurements when online. Keep the claim as
small as the experiment.

## A little maintenance

Tie the care of the phone to things you already do.

When the updater asks for a restart, find a good moment soon and
complete it. Unlock afterward when you need your ordinary services
running again. When you check the club roster, check the apps in Club
for repairs too. Before a trip, open the offline ticket and check the
last backup of the things you can't replace.

When a job ends, retire its permissions. Remove the ride group if it's
no longer useful. Review downloaded records and old shares. Confirm any
deletion obligations with the club and account for backup retention.
Once in a while repeat the drawer exercise from chapter 13. A new phone
number or a changed second factor can quietly spoil a good recovery
plan.

Then leave the phone alone. You bought the train ticket because there's
a river path on the other side of the hill.

## At the end of the line

The conductor comes by. You open the ticket. There's a dark patch
between two villages where the network vanishes, and the page still
comes up.

Jo sends a second photo. This one shows the view through the open
carriage door at the next station. There's a platform, a bench and an
absurdly small dog in a bicycle basket.

You start to send it to the whole club. Then you notice the tag on the
basket, with a name and a phone number in large clear letters.

You send a sentence instead. “Wait until you see who's riding with us.”

## Summary

- Build a short list of jobs the phone must do and things you want to
  keep separate.
- Match each decision to a particular job, observer or failure.
- Change one thing at a time and check the result in the conditions that
  matter.
- Review access and recovery when your circumstances change.

## Exercises

1. A club duty phone must receive urgent calls from strangers. Which
   part of our setup would you reconsider first?
2. Your new goal is to lend an unlocked phone to a child. Why won't
   hidden lock-screen previews suffice?
3. You deny the level app Network and it still measures tilt. What have
   you established, and what remains unknown?
4. A friend wants to copy your entire setup. What two questions would
   you ask before handing over the page?
