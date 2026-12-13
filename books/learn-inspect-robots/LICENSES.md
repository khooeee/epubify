# License check: Learn Inspect Robots

Checked 2026-12-13, version 3. Not legal advice.

I found no issues for personal use under the accepted terms. Before
publication, review the remaining trademark questions below and add
the attribution and non-affiliation statements.

## Sources

| Source | License | Use |
|---|---|---|
| [Inspect Robots](https://github.com/robocurve/inspect-robots/blob/main/LICENSE), with its docs and plugins | MIT | runs the examples; facts |
| [inspect-robots-isaacsim](https://pypi.org/project/inspect-robots-isaacsim/) 0.1.1 | MIT | runs the examples; facts |
| [Isaac Lab](https://github.com/isaac-sim/IsaacLab/blob/v3.0.0/LICENSE) 3.0.0, with its docs | BSD 3-clause | task configuration and simulation checks |
| [Isaac Sim](https://docs.isaacsim.omniverse.nvidia.com/6.2.0/) 6.2.0 | [NVIDIA Omniverse licensing](https://docs.omniverse.nvidia.com/dev-guide/latest/common/NVIDIA_Omniverse_License_Agreement.html) | local simulation and camera checks, no assets or binaries bundled |
| [Franka control-interface docs](https://frankarobotics.github.io/docs/control_parameters.html) | none stated | joint limits and top speeds, as facts |
| [Gymnasium](https://github.com/Farama-Foundation/Gymnasium/blob/main/LICENSE) 1.3.0, NumPy 2.5.1 | MIT; BSD 3-clause | run the examples |
| [pandoc](https://github.com/jgm/pandoc/blob/main/COPYRIGHT) EPUB template | GPL or BSD 3-clause, our choice | in the EPUB |

Inspect Robots' docs live in its repo, so the MIT license covers them.
Isaac Lab's `LICENSE-mimic` (Apache 2.0) covers a package the book
doesn't use.

The book names Inspect AI, Rerun, XPolicyLab, PyTorch and Claude,
and describes Inspect AI's terms in a mapping table. It copies
nothing from any of them.

The nightshift benchmark, the Statue and Sleepy policies, the fitted
lift task and every other example are the book's own. The Isaac Lab
code uses Isaac Lab's public configuration API, as any user's code
must. The Franka joint limits are numbers, used as facts, and the
book tells readers to check them against their own arm.

The Isaac Sim wheel includes the Omniverse agreement and points to
the current terms linked above. Section 6.12 of the bundled text
restricts disclosure of certain Utility Tools output. The results
in this edition are policy scores, step counts and observations
from our own examples. The book includes no GPU benchmarks, utility
reports, simulator screenshots or NVIDIA assets. Chapter 9 flags
the separate agreement and data collection settings.

The cover art is original. On Ubuntu the renderer used Liberation
Serif, verified by reproducing the same PNG with the family named
explicitly. The Ubuntu package `fonts-liberation` records the SIL
Open Font License 1.1 in `/usr/share/doc/fonts-liberation/copyright`.
The EPUB includes the rasterised lettering and no font files.

## Names

- **Inspect Robots** (robocurve). No trademark or brand policy found
  in the repo or its docs. MIT grants no trademark rights. "Learn
  Inspect Robots" names the book's subject, so it is probably fine.
- **Inspect AI** (UK AI Security Institute). Inspect Robots borrows
  the name and design on purpose, and says so. The book describes
  the link and claims no tie to either. Not checked for marks.
- **NVIDIA, Isaac, Isaac Sim, Isaac Lab, Omniverse, RTX, PhysX.**
  NVIDIA's marks; USPTO listings show registrations for NVIDIA ISAAC
  SIM. NVIDIA's
  [logo and brand guidelines](https://www.nvidia.com/en-us/about-nvidia/legal-info/logo-brand-usage/)
  bar using its logos and artwork without written permission. The
  book uses the names only to say what they are, and the cover has
  no NVIDIA logo, eye or green swirl.
- **Franka, Panda.** Franka Robotics' names, used only to identify
  the arm.

Inspect AI's logo is a magnifying lens, so the cover has none.

## Wording overlap

I ran `bin/overlap` against 3,855 files. The sources were
`robocurve/inspect-robots` at `f832625` including plugins and docs,
`isaac-sim/IsaacLab` v3.0.0 at `e3f7d9f` (source, docs, apps,
scripts, tools, README and project metadata) and Isaac Sim 6.2.0's
bundled licence.

I reviewed all 16 matches of nine or more consecutive words. The
longest was 42 words around the Isaac Lab imports in chapter 12.
The rest were code, commands, a licence URL and the names in the
Inspect AI mapping table. No sentences met the 60% similarity
threshold. I found no copied passages.

## Not checked

- NVIDIA's full trademark usage policy for word marks; only the logo
  and brand page and a search of trademark listings.
- Franka Robotics' trademark policy.
- Whether Inspect AI's name is a registered mark.
- USPTO records directly; only a web search.

## Before publishing

- Add the statement "An independent guide. Not affiliated with or endorsed by
  robocurve, the UK AI Security Institute, NVIDIA or Franka Robotics."
- Add the statement "NVIDIA, Isaac Sim, Isaac Lab, Omniverse and RTX are
  trademarks of NVIDIA Corporation. Franka and Panda are trademarks
  of Franka Robotics GmbH."
- Keep NVIDIA, Inspect and Franka logos out of the book.
- Recheck the applicable NVIDIA terms before adding any performance
  reports or other simulator material.
- See "Before publishing" in the make-epub skill.
