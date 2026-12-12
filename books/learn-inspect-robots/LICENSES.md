# License check: Learn Inspect Robots

Checked 2026-12-12, version 1. Not legal advice.

**Verdict:** no issues found for personal use. To publish, add a
non-affiliation line and mark NVIDIA's and Franka's names as theirs.

## Sources

| Source | License | Use |
|---|---|---|
| [Inspect Robots](https://github.com/robocurve/inspect-robots/blob/main/LICENSE), with its docs and plugins | MIT | runs the examples; facts |
| [inspect-robots-isaacsim](https://pypi.org/project/inspect-robots-isaacsim/) 0.1.1 | MIT | runs the examples; facts |
| [Isaac Lab](https://github.com/isaac-sim/IsaacLab/blob/main/LICENSE) 2.3.2 and 3.0.0, with its docs | BSD 3-clause | facts; API names in `.norun` code |
| Isaac Sim | NVIDIA Omniverse License Agreement | named only; never run |
| [Franka control-interface docs](https://frankarobotics.github.io/docs/control_parameters.html) | none stated | joint limits and top speeds, as facts |
| [Gymnasium](https://github.com/Farama-Foundation/Gymnasium/blob/main/LICENSE) 1.2.1, NumPy 1.26.4 | MIT; BSD 3-clause | run the examples |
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

The cover art is original. Its lettering is drawn into the image with
Iowan Old Style, a macOS font; the book includes no font files.
There are no other images.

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

`bin/overlap` against `robocurve/inspect-robots` (`f832625`, 1.0.0
plus 6 commits, with its plugins and docs) and `isaac-sim/IsaacLab`
(`37ddf62`, v2.3.2), 1,868 files:

- 15 runs of 9 or more identical words. The longest is 41, a block of
  Isaac Lab import lines. All are code, install commands, or the list
  of names in the Inspect AI mapping table.
- No sentences at least 60% alike, after rewriting four that were:
  the definitions of an embodiment, a scorer (twice) and per-rubric
  results, in chapters 1 and 6.

Isaac Lab 3.0.0 was read from its tag for chapter 14 but not included
in the overlap run; the book quotes only its import paths and a tuple.

No copied passages.

## Not checked

- NVIDIA's full trademark usage policy for word marks; only the logo
  and brand page and a search of trademark listings.
- Franka Robotics' trademark policy.
- Whether Inspect AI's name is a registered mark.
- Whether the macOS license allows Iowan Old Style on a published
  cover.
- USPTO records directly; only a web search.

## Before publishing

- Add: "An independent guide. Not affiliated with or endorsed by
  robocurve, the UK AI Security Institute, NVIDIA or Franka Robotics."
- Add: "NVIDIA, Isaac Sim, Isaac Lab, Omniverse and RTX are
  trademarks of NVIDIA Corporation. Franka and Panda are trademarks
  of Franka Robotics GmbH."
- No NVIDIA, Inspect or Franka logos.
- See "Before publishing" in the make-epub skill.
