# Appendix C: Glossary and further reading {.unnumbered}

## The words in the menus {.unnumbered}

**AOSP.** Android Open Source Project. The public operating system
platform that GrapheneOS builds on.

**APK.** Android application package. A file containing installable app
components. A single installation can use several APKs.

**Attestation.** Evidence one device supplies to another party about its
identity or state. Auditor is a tool for checking such evidence.

**Attack surface.** All the ways an outside party can get the system to
process something. A network service and a USB connector both count.

**Auto reboot.** In the security settings, a timer that restarts a phone
after it remains locked for a chosen interval. The updater has a
separate option for restarting after an update.

**Binder.** A facility for communication between Android processes that
lets a service check the identity of a caller.

**Bootloader.** Early software that prepares and starts the operating
system. When locked it enforces checks on the system it loads.

**Carrier.** The company providing mobile service. Its restrictions on a
handset can affect the owner's ability to replace the original OS.

**Contact Scopes.** A GrapheneOS control for presenting an app with a
limited view of the address book.

**Credential.** Proof used to authenticate someone. In the context of
unlocking the Pixel, the primary credential is the secret you must enter
after a restart.

**Direct Boot.** The period and facilities that allow selected functions
to operate before a user's first unlock.

**DNS.** Domain Name System. A resolver can answer questions such as
which IP addresses serve a particular name.

**End session.** On a secondary GrapheneOS user, an action that stops
the user and removes active keys for protected files until the next
login.

**End-to-end encryption.** Protection arranged so that intended
endpoints can read the content while services carrying it can't. The
choice of endpoints is crucial.

**eSIM.** A way to provision a mobile subscription electronically on
compatible hardware.

**FCM.** Firebase Cloud Messaging. A Google service that apps can use to
deliver notifications or data.

**Firmware.** Low-level software for hardware components, including
parts of the radio system.

**IP address.** An address used in routing network traffic. A server may
see a router's or VPN server's address for your connection.

**Kernel.** The core of the running system. It manages hardware
resources and enforces many access rules.

**MAC address.** A local network identifier. A randomized Wi-Fi address
can reduce recognition based on that identifier.

**Memory tagging.** A way to check that a reference to memory and the
memory it reaches carry matching marks.

**Owner.** The primary Android user, responsible for important
system-wide functions. Owner unlocks first after a restart.

**Permission.** Authority for an app to perform a particular class of
operations. Some permissions apply only while an app is in use.

**Private Space.** A separate app environment attached to a user. Its
apps stop while the space is locked.

**Push.** A delivery mechanism that lets a service signal the arrival of
new material without every app repeatedly asking for it.

**Rollback protection.** A check that limits returning protected
components to older versions even if those versions have valid
signatures.

**Sandbox.** The enforced limits around an app or component. A sandbox
can include permitted ways to communicate with others.

**Secure element.** A separate hardware component with limited
responsibilities involving secrets, such as helping to enforce delays
between credential attempts.

**Seedvault.** The optional backup software included on the phone. Check
the result for each app and keep its recovery material accessible
independently.

**Signature.** A way to check that data was authorized by the holder of
a particular signing key and hasn't been changed since.

**Storage Scopes.** A GrapheneOS control for limiting the shared files
visible to an app that expects storage permissions.

**TLS.** Transport Layer Security. A protocol used by HTTPS to protect
traffic and authenticate the server.

**User profile.** In this book, an Android user's environment with
separate application data and permission decisions.

**Vanadium.** The hardened Chromium-based browser and WebView
implementation supplied by GrapheneOS.

**Verified boot.** Checks that protected system software matches the
authorized installation as it starts and is read.

**VPN.** Virtual private network. A tunnel can carry traffic to another
network or an exit server, changing what the local network sees.

**WebView.** A component used by apps to display web content within
their own interface.

## Where to look when something changes {.unnumbered}

**Before buying or installing**, compare the [recommended
devices](https://grapheneos.org/faq#recommended-devices), [support
windows](https://grapheneos.org/faq#device-lifetime) and [release
channels](https://grapheneos.org/releases). Use the [web
installer](https://grapheneos.org/install/web) when you are ready. Read
the [Auditor tutorial](https://attestation.app/tutorial) for an
independent check.

**For a setting you can see**, begin with the [GrapheneOS usage
guide](https://grapheneos.org/usage). Three useful starting points are
[Contact Scopes](https://grapheneos.org/usage#contact-scopes), [Storage
Scopes](https://grapheneos.org/usage#storage-scopes) and [sandboxed
Google Play](https://grapheneos.org/usage#sandboxed-google-play).
Android Help explains [Private
Space](https://support.google.com/android/answer/15341885?hl=en).

**For a mechanism beneath the screen**, read the [GrapheneOS features
overview](https://grapheneos.org/features) alongside Android's
explanations of the [app
sandbox](https://source.android.com/docs/security/app-sandbox), [content
providers](https://developer.android.com/guide/topics/providers/content-provider-basics),
[app
signing](https://source.android.com/docs/security/features/apksigning)
and [multiple
users](https://source.android.com/docs/devices/admin/multi-user).
Compare the [GrapheneOS encryption
FAQ](https://grapheneos.org/faq#encryption) with Android's [file-based
encryption
guide](https://source.android.com/docs/security/features/encryption/file-based).

**For traffic leaving the phone**, see [Wi-Fi
privacy](https://grapheneos.org/usage#wifi-privacy), the [VPN
FAQ](https://grapheneos.org/faq#vpn-support), Android's [network
security
guide](https://developer.android.com/privacy-and-security/security-ssl)
and the Firebase notes on [message types and
encryption](https://firebase.google.com/docs/cloud-messaging/customize-messages/set-message-type).

**For the day you lose the device**, read the [Seedvault
FAQ](https://github.com/seedvault-app/seedvault/wiki/FAQ) and each
important app's own restore instructions. Google's guides to [backup
codes](https://support.google.com/accounts/answer/1187538?hl=en) and
[account
recovery](https://support.google.com/accounts/answer/6294825?hl=en) are
examples for one provider. Look up the corresponding instructions for
yours before the day comes.
