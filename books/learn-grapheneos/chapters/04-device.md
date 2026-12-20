# Choosing a device

The listing says “Pixel, unlocked, still gets updates.” There are good
photographs of the corners. The battery has had an easy life. The price
leaves enough in the club budget for a set of lights.

Every word in the listing could be true and the phone could still be a
poor choice for GrapheneOS.

There are three things to establish. Can this particular phone run the
current release? Can you install it and restore the phone's checks on
what it boots? How many years of complete repairs can you reasonably
expect?

## A phone is a small fleet

The large processor runs Android. Other processors handle the cellular
radio, parts of the camera system and tasks involving secrets. Much of
the software on those components is called **firmware**. It lives close
to the hardware and has its own bugs and updates.

Think about all the software involved when you send a photo over a
mobile connection. The image comes through the camera hardware. The chat
app prepares a message. Android arranges a connection. A modem handles
the radio conversation with the network. A patch to the chat app alone
could never repair every piece of that path.

For some components only the manufacturer can supply an appropriate
signed fix. An operating system project can continue updating its own
parts long after that supply stops. It will have gaps.

This is why a recent date in the settings of an old handset is only part
of the answer. Ask whose updates are still arriving.

## Read two lists together

The GrapheneOS [device
FAQ](https://grapheneos.org/faq#supported-devices) is where to start.
Find the exact model. Read the support class. Then look for the same
model on the [releases page](https://grapheneos.org/releases). For an
everyday phone, look for full support and an available Stable release.

A project can publish experimental builds for a brand-new phone while it
finishes bringing up the hardware. At the other end of a phone's life it
can publish extended support releases to give owners time to move. Both
are good reasons to publish a build. Neither is the position we want to
buy into for the trip.

We've chosen the Pixel 9, the plain model. Its device name in the
project is *tokay*. That's useful when reading a release note that
mentions only a few models. A similar-looking name with “Pro” at the end
can mean a different target with different firmware.

In the December 2026 FAQ, the minimum support date for our model is
August 2031. The seven years in the table started when the phone
launched. If you bought it in December 2026 you'd be buying roughly four
years and eight months of that window.

Imagine two offers, purely to put a price on time. A $180 device has
eighteen months of full support left. A $360 device has forty-eight
months. The first costs $10 a supported month. The second costs $7.50.
The result depends on keeping the second phone, so include the cost and
availability of a battery replacement if you hope to do that.

You can perform this comparison again next year with entirely different
models.

## Which lock did the seller open?

There are several locks on a phone. A **carrier lock** limits which
mobile service you can use. A **bootloader lock** limits the software
the phone will start. A **screen lock** guards access to a running
phone.

A seller who says “unlocked” often means you can put in a SIM from a
different carrier. You need to know whether the device allows the owner
to unlock its bootloader. Some carrier variants prohibit that even when
the owner can change networks.

On the original operating system there's a developer setting called
**OEM unlocking**. OEM here means the manufacturer. This setting gives
permission for a later operation at the bootloader. The actual unlock
requires a separate confirmation on the device and erases data.

For a new purchase, the simplest course is a model sold independently of
a carrier with a clear return policy. For one you already own, check the
current installer guidance. Some variants need an online check during
setup before the state of the switch is meaningful. If the option
remains unavailable, establish why before you make plans around the
phone.

Leave a working phone alone while you're merely shopping. There's no
reason to perform the destructive part as a test.

## The ability to lock again

If anyone could replace the software that asks for your PIN, a
convincing imitation of the unlock screen would be a serious problem. We
want the phone to check the system it starts, even after we've chosen a
different one.

Our Pixel supports an owner-installed verification key for an alternate
operating system. That's what makes the second half of the installation
possible. We can install the project release, lock the bootloader again
and have the phone check subsequent boots against a key for that system.

This is a property of the whole arrangement, from hardware through
firmware to the signed release. Never carry a relocking recipe over to
an arbitrary Android phone or a build meant for a different device. A
phone that rejects its installed software can be difficult to recover.

The project also cares about rollback protection, which limits going
back to older, vulnerable software, and a secure element, a small
separate component that can enforce limits on attempts to guess an
unlock secret. We'll meet both shortly. A fast processor and an
excellent camera tell you very little about these properties.

## Things the spec sheet omits

Kit, who rides with us, relies on a particular accessibility service.
Mina gets a work login request when she starts her shift. Your own
sticking point may be a bank approval or the app that unlocks a rented
bike.

For each essential task, name the last action that counts as success.
The bank balance appearing on screen is a weaker test than approving the
purchase of a ticket. A map that opens at home can still fail to find a
station without service. A screen reader needs to work at the point
where you enter the first credential after a restart.

Look into those dependencies before you retire another phone. A short
loan of a suitable test device, where available, can teach you more than
a list of app names. Avoid putting sensitive accounts on a stranger's
device to conduct the test.

There's also an unglamorous hardware check. Our installation calls for a
reliable cable that carries data. The one in the bottom of the pannier
has charged a lamp for two winters. That's the full extent of its
qualifications.

## The phone we keep

We have a supported Pixel 9 with an unlockable bootloader, an adequate
support window and a working data cable. We have the old phone. We
haven't moved the club records onto the new one.

That last fact makes this an unusually good time to install an operating
system. We're about to erase the new phone twice.

## Summary

- Check the exact model, its support class and its current release
  channel.
- Count the remaining support window from the manufacturer's launch
  date.
- Carrier freedom and bootloader unlockability are separate questions.
- A suitable device can verify the alternative OS after you lock the
  bootloader again.
- Define success for essential apps in terms of tasks you can finish.

## Exercises

1. A seller demonstrates two carriers' SIMs working. What important
   question is still open?
2. Why might a phone receiving monthly OS updates still be missing a fix
   for a radio component?
3. A phone costs $240 with thirty supported months left. What's the
   monthly cost if you keep it the whole time?
4. Your only train ticket would live in an app. What's a more convincing
   test than reaching its home screen?
