# Where your apps come from

The club treasurer sends a link. There's a new version of the directory.
The page looks familiar and offers a download. Halfway through the
installation Android objects. You already have a package by that name,
and the proposed update can't take its place.

Under the error there's an attractive suggestion from the web page.
Remove the old app and try again.

Leave the old app where it is. It may be doing you a last quite valuable
service.

## What a signature buys you

An Android installation package is often called an **APK**. A single app
can be delivered as several parts, with a base package and extras chosen
for your device. The software has a package name, an internal identity
distinct from the friendly label under its icon.

The developer or distributor signs the package. Android checks the
signature. When an update arrives, Android can compare its signing
identity with the one it knows for that package. An update normally
needs the same signing key or a valid succession to a new one that the
system recognizes.

Why be so particular? An update can take over an existing app's job. It
can inherit local data, permissions and a signed-in session. Anybody who
could substitute a program of their choosing might be handed those
things with the first launch.

A signature can establish continuity. It can tell the system that the
people authorized to sign this app also authorized the new package. A
properly signed update can still add an unpleasant feature. It could
contain an honest mistake. The company operating the service might even
have changed hands.

Think back to verified boot. Both cases involve checking software
against an established key. In one case you're choosing the system that
starts the computer. In the other you're deciding who may inherit one
app's drawer.

## The first installation

On a first installation, the phone has no previous copy of that app to
compare. Someone can put an attractive compass icon on a package, sign
it with their own key and call it the club directory.

How do you establish the first link?

Start from a place whose identity you already have reason to trust. For
the directory, that might be the club's established website, reached
through your usual bookmark. Follow its link to the publisher's store
listing. Look at the publisher, the purpose of the app and the update
history. A message in a public ride group is a poor starting point for
software that will hold member information.

Our treasurer checks the link with the maintainer through their existing
club contact. This time there's a mundane explanation. The website
offered a separate build made for a test group. It has the same package
name and a different signer.

That's possible even when two programs came from the same source code. A
store or a distributor may build and sign its own edition. One build can
be legitimate and still fail the checks for replacing the other.
Uninstalling first can throw away both the comparison and valuable local
data. If you do intend to change distributions, establish their
identities and plan the data transfer first.

## Pick a route for repairs

Each app needs somebody to bring you the next version.

**The GrapheneOS App Store** supplies project apps and selected
components, including the Google Play packages used in chapter 8. Let it
keep its own offerings up to date. It's a small catalog with a
particular job.

**The Google Play Store** is a general catalog. In our Owner user it
runs in the sandbox. It needs permission to act as an installation
source and your consent for installations as required by Android. It can
keep apps it installed up to date through Android's update mechanisms.
Using it for a new download involves signing in.

**A developer's distribution** can be appropriate for an app you obtain
directly. Find out whether the app checks for updates, how you're
notified and who signs the downloads. A download you have to remember to
repeat every week creates a small ongoing obligation.

**A separate repository** may publish builds made from public source
code. Ask who builds, signs and delivers them, and how long a security
release takes to arrive. These are good questions for any store.
Publishing the source makes inspection possible. It takes further work
to connect that source to the program you've installed.

For the directory we keep the existing stable distribution. The
maintainer points out that it already checks for updates every time you
open it. Since Club can spend a month asleep, we make checking for a new
version the first job of a meeting.

## A powerful request

The new test page also offered a helper that wanted to become an
accessibility service. This deserves a separate decision.

An accessibility service may need to inspect interface elements or
perform actions on your behalf. Those powers can make an otherwise
unusable phone accessible. They can also reveal considerably more than
ordinary file access. If a store helper wants those powers just to save
a few taps, you have to decide whether it should have that much
influence over other apps.

Think in verbs. Read what's on screen. Act on my behalf. See
notifications from other programs. Install software. An app can have no
interest in your pictures and still ask for extraordinary authority.

## How the system updates itself

The OS has its own updater. GrapheneOS can prepare a new installation in
the background while you continue to use the current one. When the
update is ready it asks for a reboot. That's when the new installation
takes over.

Imagine a kitchen with two ovens. Dinner is still cooking in one while
the repair crew services the other. A note saying the second oven is
ready doesn't move the dinner.

Check for outstanding restart prompts. If you're usually away from
Wi-Fi, check whether the updater's allowed networks give it a real
chance to download. You can opt into automatic restarting after an
update while idle. That option has a different trigger from the
long-locked timer in chapter 6.

## A real update to our running example

Open the [notes for build
2026121600](https://grapheneos.org/releases#2026121600). There's a
change to Contact Scopes.

Recall the contact provider from chapter 2. Imagine answering questions
about a large address book while carefully excluding all the entries the
caller has no right to see. You have to handle every form of question
correctly. Another approach is to prepare a small book containing the
permitted entries and let the app ask questions of that.

The release notes describe a move to the second approach to address
problems with the first. The visible choice on your phone can still be
Jo's mobile number. Underneath, the way that choice is enforced has
changed.

There's a useful answer here to “Why update if I don't want any new
features?” You may care very much about the old ones.

## Summary

- A signed update can inherit an existing installation. Investigate
  unexpected conflicts before removing anything.
- Establish the source of a first install and a dependable route for
  future fixes.
- Consider special powers such as accessibility separately from ordinary
  permissions.
- An OS update prepared in the background needs a restart to take
  effect.

## Exercises

1. Two packages show the same name and icon. What stronger evidence does
   Android use when one replaces the other?
2. How could two honest distributors publish incompatible updates from
   the same public code?
3. Why might an accessibility grant deserve more attention than a
   request for a single image?
4. A Contact Scopes repair has downloaded and the phone asks for a
   reboot. Which version is still doing the work?
