# Who are you protecting yourself from?

Jo wants to know whether anyone else is taking the Friday train. You
open the club spreadsheet to find out. Its first column holds names. The
next two hold phone numbers and pickup addresses. A fourth says who
needs a lift.

The answer is three people.

You take a screenshot, crop it to the three rows and send it. A minute
later you notice the last column. Next to one name it says, “Please
don't call at home.”

You can have a fully updated phone, a superb screen lock and end-to-end
encryption, and still have this particular bad minute.

## Start with a sentence

A **threat model** describes something valuable, someone or something
that could harm it, and a way that harm could happen. You can write a
useful one in a sentence.

> I want to keep riders' home addresses out of the group chat when I
> arrange lifts.

That gives you a test for a proposed improvement. Would a longer PIN
have helped? No. Would a separate list containing just meeting places
and first names have helped? Yes. In fact you could have answered Jo
with a number.

Try a second sentence.

> If I leave my phone on the train, I want the person who finds it to
> learn as little as possible about club members.

Now a good unlock secret matters. So do the previews of incoming
messages. A finder can read whatever appears on the lock screen without
opening the spreadsheet.

The asset stayed the same. The way it could reach another person
changed. The two sentences lead to different work.

## Three wishes

People often use *private*, *secure* and *anonymous* to describe the
same phone. Give each word a job.

**Security** concerns what the system lets happen. Only the club
officers should be able to change the pickup list. If a stranger can
move someone's pickup point, you have a security problem even if
everyone already knows the addresses. Keeping information correct is
called integrity. Keeping it available matters too. The only copy on a
dead phone is a poor arrangement.

**Privacy** concerns who learns what about whom, under which conditions.
A rider gives you an address so you can pick them up. It would surprise
them to find it in a service that suggests friends to other users. A
service can work exactly as designed and still be a poor place for that
address.

**Anonymity** concerns whether an observer can tell which person did
something. The railway may need to know who bought the ticket. You can
still want the café running the station Wi-Fi to know very little about
that purchase. Anonymity is always relative to an observer and some
other people you could plausibly be.

The wishes can coexist. An account bearing your real name can be very
well secured. A public ride report under a pen name can reveal your
front door in the first photo.

## The path a copy takes

Suppose you put the full list on your phone. Count the places an address
might live.

1. There's a row in the online spreadsheet.
2. The spreadsheet app may have a local copy for use on a train without
   service.
3. A screenshot puts the row in a picture.
4. The chat app gets that picture when you attach it.
5. A recipient saves it to a photo library that syncs to another device.

At the end, deleting the row takes care of one place. You might have
some control over two or three. The last one belongs to someone else.

This is a useful way to read a permission prompt. Imagine the app
already has a perfect memory. Would you still hand it the information?
If the answer is yes for a departure time and no for a home address,
find a way to send just the departure time.

That small question will get us a long way with GrapheneOS.

## What a person can actually do

The stranger who finds a locked phone can look at the screen, press
buttons and plug in a cable. An app on that phone has a different set of
opportunities. It can ask the system for data. It can process what you
type. If you let it connect, it can talk to a server.

The company operating that server can compare today's request with last
week's. It might recognize your account even after you've replaced the
entire phone. A mobile carrier has another view. It must keep track of
where to deliver your calls.

Imagine asking one control to handle all four. Blocking the chat app's
internet access would interfere with the company receiving a new upload.
It would also make for a very quiet chat. It would do little about the
finder reading an old preview or the carrier delivering a call.

When a feature sounds wonderful, put a person on each side of it. Who is
trying to do what? Which part would the phone stop?

## Spend effort where it buys something

You have three evenings free. Your old phone has a cracked screen. Your
bank sends approvals to it. Your password manager is open on it, and you
can't remember the last time you signed in from anywhere else.

You could spend the first evening researching ways to hide your IP
address. Or you could sit at home with both devices working and find out
whether you can get back into your accounts.

There is a small experiment you can perform in your head. Pretend the
screen just went black. Trace what you would do next. The bank wants a
confirmation from the phone. Your email wants a code. The code generator
lives behind the black glass. Somewhere in a move you lost the envelope
with the spare codes.

That evening has just acquired a purpose.

A sensible priority takes account of the likelihood of a problem, the
cost if it happens and the cost of the precaution. Some precautions help
across many problems. Staying current on updates and arranging
independent recovery belong near the top for this trip. Others make
sense only for a particular person. A rider facing sustained harassment
may need help with shared accounts and location sharing before a new
operating system will make much difference.

## A plan for Friday

Our group consists of you, Jo, Mina and Kit. You need to reach all three
when a platform changes. The railway needs to sell you a ticket. The
club needs one officer besides you who can read the current list in an
emergency.

You decide on three rules for the trip.

- The full membership list stays with the club. Carry only the details
  you need that day.
- The three riders can reach you with the screen off. People looking
  over your shoulder see little.
- A lost or flat phone costs you some time. It doesn't cost you the
  journey home.

Each rule names something you can check. One of them will make us
install software we might otherwise have left out. Another will persuade
us to carry a slip of paper.

For now, Jo gets a fresh message. “Three of us. Meet by the clock at
eight.”

## Summary

- Name the information, the observer and the route between them.
- Security includes keeping data correct and available. Privacy depends
  on how the data is used.
- An observer can recognize an account on a brand-new device.
- Follow copies beyond the phone. Choose precautions that leave the trip
  possible.

## Exercises

1. A club member changes the pickup address in someone else's row by
   mistake. Which security property failed?
2. The phone is locked. A message on the screen says, “Kit, your lift is
   at 14 Elm Road.” Who can learn the address?
3. You delete a screenshot after sending it. Name two places where a
   copy might remain.
4. Suppose your only goal is to keep your home address from the railway
   app. What would you ask about the app before choosing a setting?
