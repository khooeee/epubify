# What the network can see

The station café gives you half an hour of free Wi-Fi. You join it, open
the railway website and check the departure time. The site recognizes
you. Under the time is an offer to book the same trip again next month.

A little earlier you read that GrapheneOS changes the address it uses on
Wi-Fi. You've certainly never been to this café.

How did they know?

## There are several addresses

Start with the short journey from the phone to the white plastic box on
the café ceiling. The Wi-Fi network needs to distinguish your phone from
the tablet at the till. One identifier used on this local link is called
a **MAC address**.

If a phone presents the same address every day, an operator with records
from several locations has a convenient way to recognize a returning
device. GrapheneOS normally generates a fresh random address for each
Wi-Fi connection. It also takes steps to avoid giving the game away
through other parts of network setup.

You can change this choice for a particular network. A home router that
remembers a device by address might work better with a stable random
address unique to that network. A café that makes you sign in again
after each reconnect may be remembering something similar.

Now look beyond the ceiling. Computers on the internet route data using
**IP addresses**. Many people at the café may share one public address
through the router. In other arrangements devices can have their own
public addresses. Changing a local Wi-Fi identifier doesn't tell you
which public address the railway will see.

And there's another address entirely. The railway has the email you used
when you bought the ticket.

## The browser remembers

The website gave your browser a small piece of data on a previous visit.
A **cookie** can carry a reference to a session. When your browser sends
it back, the service can recognize a series of visits. In this case the
session is still signed in.

The café never needed to know your name for the railway to greet you by
it. The identifier traveled inside an ordinary web request to the
railway.

A private browsing session can give you a fresh set of cookies for that
session. Signing in again identifies you again. Even without an account,
a site can observe characteristics of the browser and the connection.
Taken together, some combinations are distinctive. This is called
**fingerprinting**.

When evaluating a privacy feature, notice where its effect ends. Our
random MAC address has already served its purpose before the browser
asks for a departure time.

## Finding the railway

You know the name of the website. The phone needs an address to reach. A
**DNS resolver** is a service that looks up names. Unless the answer is
already known or the app has another arrangement, a lookup happens
before the connection.

With the ordinary network configuration the café may nominate the
resolver. Someone able to see an unencrypted lookup can learn the name
you asked about. There is a difference between knowing that you asked
for the railway site and knowing which ticket you bought.

Android's **Private DNS** can send system lookups over an encrypted
connection to a resolver. In Automatic mode it tries to use encryption
where available and can fall back. Setting a particular provider by
hostname asks the system to authenticate that provider and require the
encrypted service for its normal lookups. Getting started can still
involve looking up the provider's own name.

A resolver you choose now has an important view of your queries. An app
can also make its own arrangements for looking up names. And even a
beautifully private lookup leaves the phone needing to connect to an IP
address.

## What HTTPS covers

The browser uses **HTTPS** to make a protected connection to the site.
An underlying protocol called TLS checks that the server can present
credentials valid for the requested name and protects the data exchanged
over that connection.

Under normal conditions the operator of the café network can't read the
page path, your password or the seat number in the response. It can see
connections, addresses, times and approximate volumes. It may learn a
site name from a lookup or from details of the start of a connection.
Several sites can share an address, so the inferences vary.

The railway can read the request. It's at the other end.

This is also why you should pay attention to the site name. A perfectly
good protected connection to a convincing imitation gives the operator
of that imitation a perfectly good view of whatever you type. If a café
sign-in asks you to install a certificate so you can browse the railway
site, leave the network and use another connection.

## Adding a tunnel

A **VPN** gives selected traffic a different first destination. The
phone makes an encrypted tunnel to a VPN server. Inside that tunnel your
browser can still have its own HTTPS conversation with the railway.

![Without a VPN the café sees a connection toward the railway. With a VPN it sees a tunnel to the VPN server. The browser and railway remain the HTTPS endpoints.](books/learn-grapheneos/figures/network.png)

What changes for the three observers?

- The **café** can see a connection to the VPN and the pattern of
  traffic. For traffic carried inside it, the café has a less direct
  view of destinations.
- The **VPN operator** can associate an incoming connection with
  outgoing destinations. It may handle name lookups. HTTPS still
  protects the web content on its journey through the server.
- The **railway** normally sees an address belonging to the VPN exit. It
  still receives the browser's cookie and knows whose ticket this is.

You've changed which intermediary gets an interesting view. That's a
good reason to choose a VPN operator carefully if the local network is
your concern. If your concern is a signed-in travel history, the work
lies elsewhere.

## The gap between two networks

You leave the café and the phone switches to mobile data. A VPN app has
to reestablish its connection. If it matters that ordinary app traffic
wait for the tunnel, inspect both **Always-on VPN** and **Block
connections without VPN** in that user's VPN settings. The first
concerns keeping the service running. The second concerns what other
apps can do while it isn't ready.

A blocked connection may look like a broken map when you're hurrying.
Check the arrangement during an unimportant network change first. Allow
for system operations that establish and check the underlying network.
Avoid making promises about every packet the device will ever send.

There is a wrinkle on our two-user phone. VPN configuration belongs to a
user or profile. A tunnel in Owner doesn't automatically cover Club.
Private DNS is a system-wide setting. The [GrapheneOS
FAQ](https://grapheneos.org/faq) advises against combining a separately
configured Private DNS provider with a VPN and recommends turning
Private DNS off for VPN use in secondary profiles. Check that advice
against the current release before designing a complicated arrangement.

## A phone on a moving train

The train leaves. Every few miles the phone needs service from a
different set of radio equipment. To deliver calls and data, the
cellular network knows which subscriber is connected and has information
about that subscriber's location. The accuracy available to the network
varies.

Denying Location to the messenger changes what that app can request from
the OS. Turning off the phone's location services affects other software
too. Neither prevents a serving mobile network from knowing it's
handling the connection.

Conversely, the phone can listen to navigation satellites to calculate
its position. A map may then send that position to a route service. One
part is reception. The other is a disclosure to a particular company. A
single moving blue dot can involve both.

You look out the window at the river. The railway knows you're
interested in the 8:40. The café knew a device was using Wi-Fi. The
carrier has seen your phone move down the valley. None of those
observations depends on access to the club's address book.

## Summary

- MAC addresses, public IP addresses and account identifiers operate at
  different points.
- Private DNS protects a lookup on its way to a resolver. HTTPS protects
  a conversation with a site.
- A VPN changes the view of intermediaries and needs separate
  consideration for each user.
- A mobile network can locate a connected subscriber independently of
  app location permissions.

## Exercises

1. A railway website recognizes you after a Wi-Fi reconnect with a fresh
   MAC address. What's a likely explanation?
2. With working HTTPS, name one thing the café might see and one thing
   normally hidden from it.
3. A VPN is active in Owner. What would you check before using the club
   browser through a tunnel?
4. Can disabling Location for every installed map keep a mobile carrier
   from knowing which cells serve the phone? Explain.
