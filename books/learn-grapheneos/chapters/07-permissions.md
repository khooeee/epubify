# What an app can see

You open a new messenger on the Pixel. It asks for permission to read
your contacts.

You have six hundred contacts. For Friday's trip you want to talk to
three people. Even “three” is generous. Jo has two phone numbers, a work
email, a birthday and a note reminding you which house has the friendly
dog.

You only want to give the messenger her mobile number.

## The smallest useful answer

Start by looking for a way to do the task without a continuing grant.
Maybe Jo can send an invitation link by a route you already use. Maybe
the app accepts a username or a number you type yourself. If that works,
the messenger can start a conversation with no direct access to your
address book.

There's a social question too. Finding a friend by number may involve
asking a service which of its customers use that number. The details
depend on the messenger. Before you feed somebody else's information
into a new service, think about what that person expected when they gave
it to you.

In our example the messenger is stubborn. It insists on a Contacts grant
before it will show a list of possible friends. You could abandon it.
All three riders already use it, so you'd like to try one more thing.

## Contact Scopes

Long-press the app icon and look for its app information, often shown as
a small letter *i*. You can also find the app through Settings under
Apps. Open its permissions and look at Contacts. If the app has broad
access already, remove that grant before setting up the narrower
alternative.

GrapheneOS offers **Contact Scopes**. From the app's point of view a
permission check can succeed. The system still controls the view of the
address book it supplies. When you first enable the feature with no
entries selected, the view is empty.

This is an interesting answer to an app that asks two questions.

> Am I allowed to read the contacts?
>
> Which contacts are there?

An ordinary denial stops the app at the first question. A scoped answer
lets it move on to the second. Now you can shape the result.

There are three useful sizes.

- **One piece of contact data.** Give it Jo's mobile number. The name
  goes along with it. You can keep her other number and email out.
- **One contact.** Give it Jo's contact entry. This exposes much more of
  the card, with the contact photo excluded.
- **A group.** Give it the contacts under a label such as Friday ride.
  Membership in the group now matters to your privacy policy.

With Contact Scopes the app can't edit the address book through that
grant. It also doesn't get the identity of the account the contact
belongs to.

For this trip choose three individual mobile numbers. If Jo has a long
private note attached to her card, you're no longer relying on the
messenger to ignore it.

## The group that grows

Suppose instead you select the whole Friday ride label. That sounds
convenient. On Thursday the club secretary puts all the emergency
drivers in the same group, including a parent who won't be traveling.

A group grant can grow without any change in the app's settings. That's
a reason to give such a group a name that states what membership means.
“Share with ride chat” gives the person adding entries a useful warning.
“Friday” tells them almost nothing.

There's another wrinkle. A messenger may remember a previous lookup.
Remove Jo from the scope and the system can exclude her from future
results. Her name may still be in a local conversation or on a server.
The safest time to make the view small is before the first lookup.

## A folder for the journey

Kit has put the route, a repair diagram and a picture of the bike
compartment into three files. You'd like a simple document viewer to
open them. It asks to manage every file it can reach.

First try opening a file from the system file manager and choosing the
viewer. A one-off grant may do everything you need. If the viewer wants
to maintain a bookshelf, a folder can make sense.

**Storage Scopes** is the corresponding GrapheneOS option for shared
storage. Start with broad storage permissions denied. Enable Storage
Scopes in the app's storage permission controls. The system can tell the
app its requested storage permissions are present while keeping access
to other apps' files limited. Add individual shared files or a directory
you choose.

Create a folder called Ride containing the three files. Give the viewer
that folder. Leave bank statements in Downloads outside it. Next month,
when someone proposes adding a medical form to Ride, remember who else
has a view of that shelf.

Even an empty selection doesn't leave an app with no storage. It can use
its private files. Under the modern Android storage model it can also
use files it creates in shared storage. And you can separately choose to
hand it a file through a picker.

An uninstall can be surprising here. A newly installed copy of the same
app may lose automatic access to shared files made by its predecessor.
If the files remain, you may need to select them again.

## What an offline app can do

Our bicycle level needs motion data. It can do its whole job on the
phone. GrapheneOS lets you deny the app **Network** access, including
when you install it through the regular installer. You can revisit the
choice in the app's permissions.

To the app, many operations will look like a network outage. The control
covers local network connections too. A bicycle computer reached over
home Wi-Fi could stop working along with the internet features.

Now suppose the level can export a report. You deliberately tap Share
and send the report through your online messenger. The report has left
the phone. The level didn't need to open a connection.

More generally, two consenting apps in the same user can exchange
information through allowed channels. The operating system restricts
many routes for indirect network use, but a network switch on one app
can't make every recipient of its data forget how to communicate.
Consider the other software you give that data to.

The reverse problem occurs when you briefly restore access. An offline
program can keep a history while it's offline. If you give it Network
next week, a backlog can leave then.

## The phone knows which way is up

The level has a legitimate use for **Sensors**. This GrapheneOS control
covers readings such as acceleration, rotation and magnetic field that
usually lack individual Android prompts. When blocked, apps asking for
those sensor readings get zeros. A level that sits dead flat as you tilt
it may be telling you about a permission.

Camera, Microphone and Location have their own controls. Denying Sensors
won't silence a microphone you've allowed. A compass app might need
motion or magnetic readings while having no reason to listen to the
room.

We end up with three very different grants. The chat gets a few numbers
and a connection. The document viewer gets a folder. The level gets
motion and stays offline.

For the first time you have a settings screen you could explain from
memory. Each choice corresponds to a job. That makes troubleshooting
much easier when Jo asks why her messages arrive only when you open the
app.

## Summary

- Try a one-time selection or manual entry before granting ongoing
  access.
- Contact Scopes can expose just a number and the associated name. A
  group can grow.
- Storage Scopes limits access to other shared files. Apps still have
  storage of their own.
- Network and Sensors are independent controls. Think about future
  grants and other recipients too.

## Exercises

1. You want to share Jo's mobile number while keeping her work email
   private. Which scope fits, and what else accompanies the number?
2. A viewer could see three documents yesterday and four today. No
   permission changed. How could that happen?
3. A level app can send a report through the share sheet with Network
   denied. Which app might actually use the network?
4. You turn off Sensors. Can you now assume the app can't record sound?
   Why?
