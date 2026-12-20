# License check for Learn GrapheneOS

Checked 2026-12-19 for the first personal edition. This is diligence,
not legal advice.

**Verdict** — No apparent barrier to this personal guide. Original
text, scenarios, diagrams and cover. No upstream code, UI captures,
logos, fonts or OS images are copied into the book.

## Sources

- The [GrapheneOS site](https://grapheneos.org/LICENSE.txt) has an
  MIT license. Consulted the [FAQ](https://grapheneos.org/faq),
  [features](https://grapheneos.org/features),
  [usage guide](https://grapheneos.org/usage),
  [installer](https://grapheneos.org/install/web),
  [release history](https://grapheneos.org/releases),
  [contact](https://grapheneos.org/contact) and
  [source guide](https://grapheneos.org/source).
  The [FAQ licensing section](https://grapheneos.org/faq#copyright-and-licensing)
  distinguishes upstream code licenses from standalone project licenses.
  No OS distribution. The [Auditor tutorial](https://attestation.app/tutorial)
  has [its own MIT notice](https://attestation.app/LICENSE.txt).
- Android Open Source Project [documentation terms](https://source.android.com/license)
  and Google [developer site policies](https://developers.google.com/terms/site-policies)
  generally apply [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode.en)
  to documentation and [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0.txt)
  to code samples where indicated. Checked [AOSP licensing](https://source.android.com/docs/setup/about/licenses),
  [app isolation](https://source.android.com/docs/security/app-sandbox),
  [signing](https://source.android.com/docs/security/features/apksigning),
  [encryption](https://source.android.com/docs/security/features/encryption/file-based),
  [multi-user support](https://source.android.com/docs/devices/admin/multi-user),
  [providers](https://developer.android.com/guide/topics/providers/content-provider-basics),
  [VPNs](https://developer.android.com/develop/connectivity/vpn),
  [TLS](https://developer.android.com/privacy-and-security/security-ssl)
  and [FCM](https://firebase.google.com/docs/cloud-messaging/customize-messages/set-message-type).
  Facts only.
- Google Help, [general terms](https://policies.google.com/terms?hl=en-US).
  [Private Space](https://support.google.com/android/answer/15341885?hl=en),
  [backup codes](https://support.google.com/accounts/answer/1187538?hl=en),
  [account recovery](https://support.google.com/accounts/answer/6294825?hl=en)
  and [Wallet](https://support.google.com/wallet/answer/12060043?hl=en)
  [requirements](https://support.google.com/wallet/answer/12200245?hl=en).
  Treat this material as proprietary. Used for facts only.
- [Seedvault](https://github.com/seedvault-app/seedvault) README and
  [FAQ](https://github.com/seedvault-app/seedvault/wiki/FAQ).
  [Project license](https://github.com/seedvault-app/seedvault/blob/HEAD/LICENSES/Apache-2.0.txt)
  Apache 2.0. No assumption that the code license extends to the wiki.
- [Pandoc 3.15](https://github.com/jgm/pandoc/blob/3.15/COPYRIGHT)
  GPL 2 or later with separate template terms and
  [resvg](https://github.com/linebender/resvg/blob/main/LICENSE-MIT)
  MIT option, used as tools. Rendered the vector artwork with
  resvg-py 0.5.0. Validated the EPUB with [EPUBCheck 5.4.0](https://github.com/w3c/epubcheck/releases/tag/v5.4.0)
  (BSD-style notice in the release archive). None of these tools is
  included in the book.

## Names

Read the [GrapheneOS FAQ on marks](https://grapheneos.org/faq#copyright-and-licensing).
Its guidance addresses forks and builds. This is independent writing
about the OS. No separate book policy located. The descriptive working
title uses ordinary type. Searched for “Learn GrapheneOS” and related
products and saw no obvious same-title conflict. Checked the project's
[logo](https://grapheneos.org/favicon.svg) to avoid it.
Checked [Google brand guidance](https://about.google/brand-resource-center/guidance/),
[books and media](https://about.google/brand-resource-center/guidance/media/)
and [Android branding](https://developer.android.com/distribute/marketing-tools/brand-guidelines).
Product names identify the things discussed. See the preface for attribution.

## Wording overlap

Ran `bin/overlap learn-grapheneos` against 37 downloaded text and HTML
files. Reviewed all six matches of nine or more words. They are five
documentation URLs and a Seedvault FAQ link in Appendix C. The longest
was twelve words. No sentence reached the 60% similarity threshold.
The comparison excludes the logo, viewed as a design exclusion, and
the validator, which supplied no book content.

## Not checked

Trademark registers, all other titles and countries, third-party
dependencies, font redistribution rights, individual OS source headers
and a separate license for the Seedvault wiki. Initial guesses for the
resvg and Seedvault license URLs failed. Retrieved their actual files
linked above instead.

## Before publishing

Recheck marks, terms, and the current features for the intended market.
Review rendered lettering rights and include the MIT notice for this
repository and any applicable template notices. Follow the publication
guidance in the make-epub skill.
