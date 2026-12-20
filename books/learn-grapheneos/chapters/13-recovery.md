# When things go wrong

The train doors close. You put a hand in the pocket where the Pixel
should be. Your fingers close on three coins and a small Allen key.

Jo is waving from the other side of the glass. For a moment you can't
remember whether you put the phone down beside her or left it on the
folding seat near the door.

Freeze the scene. We're going to rehearse the next hour twice. The first
time we'll discover all the jobs that one phone was doing. The second
time we'll have made a few changes on Thursday night.

## The first hour, unprepared

You borrow Kit's phone to ring yours. No answer. You'd like to get into
your email to find the booking reference for lost property. Your email
password is in a password manager. The password manager wants a second
factor from an app on the train.

There is a recovery code. You took a picture of it.

The picture is on the train.

Maybe the phone backup will help. The backup is encrypted and lives on a
storage service. You need the password manager to sign in to that
service. You remember having written down the backup's recovery phrase,
but the note is in a private notes app.

Everything here could have been faithfully saved. Every service could be
doing exactly the right thing by asking for proof. You still can't get
started.

## Find the first thing you can open

Draw a line from each thing you want to the thing you need first. To
open mail you need the manager. To open the manager you need a second
factor. To restore that factor you need the backup. To reach the backup
you need the manager.

You've drawn a circle.

A second copy of one item on another service inside the same circle may
do little good. You need a way in from outside. That could be a spare
hardware security key already registered with a service, an unused
recovery code kept securely away from the phone, or a trusted computer
with an independent way to open the manager.

For this trip you arrange access from your home computer and prepare the
recovery method supported by each essential account. You keep a sealed
record in a secure place at home. You also need something usable before
you get home. Kit has a copy of the booking reference, and you carry the
operator's printed ticket and a useful phone number separately from the
Pixel.

Keeping extra proof of identity creates something else worth protecting.
A person who finds both the primary password and a usable second factor
may be in a very strong position. Decide where each belongs with that in
mind. Avoid leaving a complete set behind a transparent phone case.

## Three jobs for a backup

Look through the phone one evening and divide what you care about into
three kinds.

**Things you made.** Photos, route notes, voice recordings, local
contacts and files. Establish where the originals live. Make a copy on
separate storage. Pick a particular item and open the copy from another
device you trust.

**Things an app knows.** A messenger's local history, a draft ride
report, an offline map or a carefully built set of preferences. Some can
be fetched again. Some have an export or transfer procedure. Some
disappear with the installation. Check the particular app.

**Authority to do things.** Approval for a bank transfer, a passkey, an
authenticator entry, the ability to receive calls on your number. These
can depend on a particular device, a sync system or a separate
registration. A collection of backed-up files may have no power to
recreate them. Check enrollment and recovery with each provider.

When you're tired, ask a specific question. “If I restore this, can I
approve a purchase?” is easier to investigate than “Is the bank backed
up?”

## Seedvault and the missing rows

GrapheneOS includes **Seedvault**, an optional backup service. Find
Backup in Settings and inspect the available destination and backup
choices. You have to set it up. Make sure the destination can survive
losing the phone. A removable drive in the same lost bag offers little
help with that particular accident.

During setup protect the recovery words. They matter to restoring the
encrypted backup. Store them where you could find them without reading
that backup first. Verify them as directed. Keep the destination
available often enough for backups to happen.

Read the backup status for the apps you care about. Some apps exclude
data or don't participate. A recent successful run can quite truthfully
have saved all the data offered to it and still omit the thing you
wanted most. Check the file selections independently of the app data.

Look at Club as a separate job. Don't assume a backup configured in
Owner has taken care of it. For us the club server holds the
authoritative roster. The second officer checks that she can read it
from her own device. We don't put a personal copy of every member's
details on our household backup drive.

A related trap is synchronization. If you delete a picture on one
device, a sync service may faithfully delete it everywhere. A backup
with older versions can help with an error that has already spread.
Check how long old copies are kept, especially when you've promised to
remove sensitive information after a ride.

## A small rehearsal

On Thursday you put the phone in a drawer. You sit down at the trusted
computer and work through a harmless rehearsal.

Can you reach your manager and email without a prompt from the drawer?
Can you find the mobile provider's support number? Can you open the
return ticket and yesterday's route note from your independent copies?
Can the other officer check the current roster without you?

For an encrypted backup, the stronger test is a restore to a spare
compatible device where you can safely do it. Check a representative
file and an app whose data you expected. Keep your good copy intact.
Some account moves can disconnect an existing device, so check the
provider's instructions before testing a transfer.

If you used a one-time recovery code, mark it spent and maintain enough
valid spares. If you only found the envelope, record the difference. “I
located the words” and “I restored the data” are distinct results.

## The second hour, prepared

Return to the platform. Call the phone and contact railway staff. Use
the booking reference you have on paper. Avoid confronting somebody
based on a dot on a map. You know the Pixel has a good lock and limited
previews. You also know that those facts can't tell you who might
already have seen the screen.

If it looks lost, contact the carrier promptly about securing the line
and arranging replacement service. From a trusted device, review
signed-in sessions and revoke access for the lost phone where possible.
Prioritize email, the password manager, financial accounts and any club
systems you can administer. Contact the bank through an established
channel if payment access could be at risk. Tell the other club officer
enough to secure shared resources.

If you set up a remote service, use its current documented options with
care. Remote actions may require connectivity. An erasure destroys local
data and can end opportunities to locate the device. Make your plan work
even if no remote command ever arrives.

## When the phone is still in your hand

Sometimes the first warning is a message about a login you didn't make.
An account can be taken over while your Pixel sits safely on your desk.

Go to the service independently from a device you trust. Check recent
activity, sessions, recovery addresses, second factors and connected
apps. In email, check forwarding rules too. Revoke unfamiliar access,
change exposed passwords and replace reused ones elsewhere. Use the
provider's recovery process if you're locked out. Warn affected people
through a reliable channel.

Resetting a phone can destroy useful evidence while leaving a stranger's
session on a distant server untouched. If you suspect targeted
interference, get competent help before wiping a device that might help
establish what happened.

## Summary

- Arrange one way back into essential accounts that works without the
  missing phone.
- Check files, app data and the authority to sign in or approve
  separately.
- Verify backup coverage and rehearse restoration where you can do so
  safely.
- A lost device and an account takeover call for different responses,
  sometimes at the same time.

## Exercises

1. Your backup password lives only in the manager, and the manager's
   only recovery method lives in that backup. What has gone wrong?
2. Why might a current Seedvault backup leave a messenger's history
   unavailable?
3. Give one loss that file sync can handle well and one it might copy to
   every device.
4. Why check email forwarding after recovering an account, even if
   you've changed the password?
