# How Android works

You have a picture of the station clock on your phone. The camera took
it yesterday. Today the chat app can show it to you, send it and
eventually put a little tick beside it.

How did one program get its hands on something another program made?

That question has several answers. One involves giving the chat app
continuing access to a library. Another involves letting it open a
single picture. To see why the difference matters, start with two
programs that can't share anything at all.

## Two desks

Think of the phone as a computer with several people working at it at
once. Give each person a desk and a locked drawer. Each can put a
notebook in their own drawer, leave the room and come back tomorrow to
find it there.

An ordinary Android app gets something like a drawer. When you install
it, the system gives it a place to keep private files. The little
database where the chat app remembers which conversations you've muted
might live there. Your railway app has its own place to keep saved
journeys.

In Linux, the operating system at the heart of Android, a **user ID** is
a number that identifies someone doing work. Android makes an unusual
choice about who counts as someone. In the usual case, each installed
app within a user gets a different Linux identity.

You may be the only human using the phone. The computer still has many
users.

## Who checks the drawer?

An app runs in one or more **processes**. A process is a running program
with its own view of memory. When you close the chat window, its process
may hang around. When memory is tight, Android may end the process.
Tomorrow a new one can open yesterday's database.

A process needs help to open a file. It asks the **kernel**, the part of
Linux that manages memory, files, devices and time on the processor. The
kernel knows the identity attached to the request. It checks whether
that identity can open that file.

Knowing the name of the railway app's private database gives the chat
app no right to read it. Rewriting the chat app in a different
programming language would leave the same check in place.

There are further checks. A policy called **SELinux** limits what a
process in a particular role can do to particular kinds of objects. Even
if ordinary file permissions would allow an operation, this policy can
still say no.

Together these limits form much of the app **sandbox**. It's a set of
rules enforced around a running program. A polite promise from the
developer would give us much less to rely on.

![Two apps can open their own files. A request from Chat for Rail's private file stops at a kernel check.](books/learn-grapheneos/figures/sandbox.png)

## A service with a better question

An address book needs different rules. You might want a dialer to look
up callers and a messaging app to look up friends. Giving both programs
the keys to a database file would be awkward. Either could damage it,
and every app would have to understand the way it was stored.

Android uses a **content provider** for jobs like this. A provider
answers requests about a collection of data. An app can ask for a list
of names or for numbers belonging to a particular entry. The provider
can check the caller before supplying an answer.

How does it know who called? Android has a system for sending requests
between processes called **Binder**. The kernel helps carry the request
and supplies information about the caller. That gives the service
something firmer to go on than a sentence saying “I'm the dialer.”

The system can check a **permission**, a grant associated with an app.
The grant can cover a whole class of operations. If you allow a chat app
to read contacts, it can ask for them again later, subject to the rules
on that grant. You won't necessarily see a question each time.

Notice the two different jobs. The kernel can stop a program opening a
file directly. A service can read the file on your behalf and hand the
program an answer. A great deal of phone privacy comes down to the size
of that answer.

## Picking one picture

Back to the station clock. Suppose the chat offers an attachment button
that opens the system photo picker.

The picker can display your photographs in a window the system controls.
You scroll past a picture of a letter from the bank. The fact that you
can see that letter in the picker doesn't mean the chat app has received
it.

You tap the clock. The system hands the chat app a reference to the
chosen image and permission to read it. Think of a library slip good for
one particular book. The app opens that image, may resize it and can
send the result.

Compare that with a photo organizer that indexes your whole collection.
It may need continuing access to images you haven't even taken yet. If
it has that broad grant, you can't infer what it has read from which
photo appears in its window.

Both apps can display the same clock. Their reach is quite different.

## What if the slip expires?

After it has opened the picture, the chat app can make a copy in its
drawer. A temporary right to open the original can lead to a permanent
copy. Revoking the right closes a route for future reads. The copy
already has an owner.

This also explains a small surprise. You can take away photo access and
still see old picture messages in a conversation. The app might be
reading its own stored versions. It might be fetching them from its
service. The continued appearance of a thumbnail tells you very little
about access to the camera roll today.

Try a more informative question. Could the app fetch a different, newly
taken photograph that you have never selected? Now the answer depends on
a current grant or some other path to that photograph.

## What crosses the boundary on purpose

Two apps can cooperate. The share sheet you use to send a ticket from
the railway app to a family member is one visible example. Apps can also
offer each other services behind the scenes. Both need the appropriate
route and authority for the exchange. You may never see a pop-up for it.

There's another possibility. A developer can include somebody else's
software inside an app. An analytics library built into the railway app
usually runs with that app's identity. As far as the phone is concerned,
the railway app is reading the departure station. There may be several
companies interested in what happens next.

This is why counting icons doesn't tell you how many parties receive
data. It also explains why removing a separate app belonging to a
particular company might have little effect on the code inside other
apps.

## Where Android ends

The Android Open Source Project, or **AOSP**, supplies the base for the
operating system on our Pixel. A phone maker adds hardware support,
system components and a collection of apps. Many Android phones also
come with proprietary Google software integrated into the system.

GrapheneOS starts with the open platform. It retains the app model we've
just explored. You'll still meet processes, providers, pickers and the
kernel. It changes some of their rules and supplies its own set of
built-in apps. Later we'll choose whether to add Google Play.

For the moment the old phone still has the photograph. Look back at the
two desks. We have quite good reasons to believe one clerk can't open
the other's drawer. What happens if the person checking the keys makes a
mistake?

## Summary

- Android ordinarily gives each app a distinct Linux identity within a
  user.
- The kernel checks operations such as opening a file. System services
  can make finer decisions about the answers they return.
- Selecting one picture can give an app a much smaller grant than access
  to a library.
- Apps can cooperate, and code inside an app can share its authority.

## Exercises

1. The railway app's process ends overnight. Why might your saved
   journey survive?
2. You see the whole photo library while attaching one image. What would
   you need to know to judge the chat app's access?
3. The chat app keeps a thumbnail after a temporary grant expires. Give
   a simple explanation consistent with the sandbox working.
4. An advertising library runs inside a mapping app. Whose location
   permission is relevant?
