# One phone, multiple identities

At the end of the club meeting you give the treasurer her folder back.
The meeting room is locked up. People disperse into the rain. On the
ride home your phone buzzes.

“Do you still have the key to the shed?”

It's a perfectly reasonable question. You'd like club business to have
closing hours all the same.

A user profile gives you a way to put a collection of apps away
together. It can also solve a more technical problem. You can give one
set of apps a common service without making it available to another set.

## A fresh installation of your life

Open the multiple users section in system settings as Owner. Imagine
creating a new user called Club, setting its own unlock credential and
switching to it.

There are no personal chat conversations there. Your personal list of
contacts isn't waiting for you. You can put the same browser in both
places and find independent histories, cookies and sign-ins.

An Android **user** has a separate set of app data, accounts and
permission decisions. You'll often see GrapheneOS documentation call it
a *user profile*. Android also uses *profile* in a narrower sense for a
space tied to a parent user. We'll call the separate login a **secondary
user** and name the attached kinds when we need them.

Here's a useful distinction. The phone can share the installed program
itself while keeping its data separate. GrapheneOS lets Owner make an
installed app available to another user without downloading it again.
The second copy of the app's world begins with its own empty drawer.

An update to that package can change the program used by both users.
Don't expect to keep a favorite old version in Club and a newer one in
Owner. The phone also shares the operating system, hardware, and some
settings such as Wi-Fi. You're still carrying one computer.

![Owner contains the messenger and Play services. Club contains the directory and club browser data. Both use the same system and hardware.](books/learn-grapheneos/figures/users.png)

## A small directory

We put a browser and the club's directory app in Club. The directory
consults the membership service when we need to check a ride roster. It
keeps a few records locally for the current shift. The full list stays
on the club server. We leave Google Play out of this user.

The messenger in Owner can still use Play services there. The directory
can't simply bind to that service across the user boundary. If the
directory required it, we'd have a decision to make. For our fictional
club it doesn't.

We leave the trip's three personal numbers in Owner with the scoped
grant from chapter 7. For those three people you have two relationships.
They're fellow members and friends. The fact that you can call Jo on
Sunday doesn't imply that the whole membership list belongs in your
everyday contacts.

Try a prediction. Suppose you accidentally grant the directory broad
Contacts access in Club. Which address book could it see? The one in
Club. If that book is nearly empty, a careless tap costs you much less.

Now suppose you sign in to a cloud account there and enable
synchronization of all six hundred personal contacts. The prediction
hasn't changed. The contents of the address book have.

## Three ways to leave

You can switch back to Owner. Depending on the background settings and
system resources, Club may continue running. That can be useful if you
want to receive mail while you use your map.

You can also explicitly **end the session**. On GrapheneOS, look for End
session in the user controls while using the secondary user. Its apps
stop. The system removes that user's active storage keys, putting its
credential encrypted files back at rest. The data remains on the device
for the next login.

Finally you can delete the user. That destroys its local data. A shared
document stored on a club server can survive the deletion. A
half-written report kept only inside a local editor can disappear for
good.

For our meeting, first check that the secretary can see the update you
made. Then end the session. Next week you'll enter the Club credential
again.

Owner is special. It holds system-wide information and must be unlocked
first after a reboot. To return Owner's credential encrypted files to
the state before first unlock, restart or power down the phone.

## What happens to the bell?

GrapheneOS offers notification forwarding from a running background user
to the user you're looking at. Enable it in the user whose notifications
you want forwarded. It's off by default. Try a harmless message to see
how the indication appears in your setup.

Forwarding has a cost. A signal that comes across the boundary may
reveal the existence or timing of activity. It also needs the source
user to be running. An ended session has no listening app to forward
anything.

There's a design lesson here. If you're on call every evening for the
next week, putting the duty phone in a user you faithfully stop at five
is likely to disappoint someone. Put the duty channel somewhere it can
work, or arrange a different person to cover the evening.

Jo knows to use our personal chat about the train.

## A space inside a user

**Private Space** offers a different rhythm. You can open a separate
collection of apps from the launcher without moving your whole
foreground session to another user. You can give the space its own lock.
Installing an app there gives it separate data.

Locking Private Space stops its apps. Their notifications go quiet. The
apps disappear from many everyday views, including the usual list of
recent apps. Choose when the space should lock automatically and check
that behavior on your phone.

This makes it handy for an occasionally used app, perhaps an archive of
receipts. It makes it a poor home for something that must keep watching
for a change of platform.

Treat the hiding as a courtesy when sharing a screen. There are ways for
a person inspecting the device to discover that the space exists. And
make independent arrangements for data that lives only there. Standard
device backup and restore doesn't recreate Private Space for you.

A **work profile** has a different purpose again. It's a managed space,
with a controller that sets policy. If an employer asks you to enroll,
find out which management mode it requires and what its administrator
can change or erase. A work email address by itself doesn't answer that
question.

## The same person appears twice

Imagine ordering two tickets in separate users. You enter the same
loyalty number in each. How many customers will the railway see?

The railway has an excellent way to join the two bookings. Other clues
include a shared payment method, phone number or email. Even with
separate accounts, two requests might arrive from the same public
network address and share characteristics of the device.

The users have done their job. The browser in one couldn't simply read a
cookie from the other. You supplied a link at a different level.

For our club, that's fine. The aim was to limit accidental access and
put the directory away after meetings. We never promised the railway it
would be carrying two different people in the same seat.

## Summary

- Separate users give apps distinct data, accounts and grants while
  sharing the underlying device.
- Switching users may leave one running. Ending a secondary session
  stops it and returns protected files to rest.
- Locked Private Space stops its apps. A managed work profile adds an
  administrator.
- A shared account or payment can tie activity together across users.

## Exercises

1. You enable personal contact sync in Club. What happens to the
   advantage of keeping its address book small?
2. After switching to Owner you still get an indication of Club mail.
   What two conditions could explain that?
3. Would you put a medication reminder that must ring throughout the day
   in a normally locked Private Space?
4. Two browser histories are separate but the railway joins both
   bookings. Name two ways it might do that.
