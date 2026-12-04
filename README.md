# <img src='icon.png' card_color='#27AE60' width='50' height='50' style='vertical-align:bottom'/> Science Practice — a design document, not a working skill yet

**Status: idea and data-sourcing investigation stage.** Same pattern
as [ovos-skill-math-practice](https://github.com/emkay-voice/ovos-skill-math-practice):
facts/recitation mode plus an interactive quiz mode. Much less
technical uncertainty than [ovos-skill-language-practice](https://github.com/andlo/ovos-skill-language-practice)
(no cross-language listening problem here) - the open question is
purely "where does the data come from, offline."

## The idea

- **Facts/recitation** - "what is the speed of light", "recite the
  planets in order" - a direct answer or an ordered list, no
  interaction.
- **Quiz** - "quiz me on the periodic table", "quiz me on the solar
  system" - same `get_response()`-based interactive scoring loop
  already built and tested in `ovos-skill-math-practice`.

Candidate topics: the periodic table (element names, symbols, atomic
numbers), the solar system (planet order, relative sizes, distances),
physical constants (speed of light, gravitational constant, Planck's
constant, etc), and other well-defined, stable science trivia -
scoped to things with ONE unambiguous correct answer, same principle
as `ovos-skill-math-practice`'s division always dividing evenly
rather than needing fuzzy grading.

## Where the data comes from - investigated, not guessed at

| Topic | Source | Offline? | License / notes |
|---|---|---|---|
| **Periodic table** | [Bowserinator/Periodic-Table-JSON](https://github.com/Bowserinator/Periodic-Table-JSON) | Yes, bundle a static JSON | Widely used/forked, "feel free to use it" stated informally in the README - **the actual LICENSE file needs a direct check before bundling**, not assumed permissive from that phrasing alone. |
| **Solar system (planet order, sizes, distances)** | Hand-curated | Yes | Small, stable, uncontroversial dataset (8 planets, a handful of facts each) - no external dependency needed, same reasoning as NATO alphabet's fixed internal table. Worth curating directly rather than pulling in an astronomy package for ~8 rows of data. |
| **Physical constants** | Hand-curated, NOT `scipy.constants` | Yes | `scipy.constants` genuinely bundles CODATA physical constants, but pulling in all of scipy (many MB, needs numpy) just for a few dozen constant values is a heavy dependency for what this needs - hand-curating the ~20-30 most commonly-taught constants keeps this in line with the project's minimal-dependency pattern (metronome/morse-code/etc all generate or hand-curate their own small datasets rather than pulling in heavy libraries). |

## A realistic v1 scope

1. Periodic table + solar system + a curated physical-constants list -
   three well-scoped, stable topics rather than an open-ended
   "general science facts" scope that would need constant upkeep.
2. Facts mode: direct lookups and ordered recitations, same
   `self.resources.load_dialog_file()`-per-row pattern
   `ovos-skill-math-practice` already uses for table recitation.
3. Quiz mode: reuse the exact same `generate_problem()` /
   `_run_quiz()` architecture from `ovos-skill-math-practice` - the
   scoring/question-loop logic doesn't need reinventing, just new
   question-generation functions per topic.
4. **Before bundling the periodic table data specifically**: check
   Bowserinator/Periodic-Table-JSON's actual LICENSE file directly (not
   assumed from README wording) - same diligence
   `ovos-skill-sound-like`'s `CREDITS.md` applied to its bundled audio.

## Category
**Education**

## Tags
#science #education #trivia #quiz #idea #design-doc

## Shared pattern: teach-then-practice

Once proven, this skill should adopt the "teach, then quiz on what was
taught" pattern being designed on `ovos-skill-math-practice`
(see [issue #1](https://github.com/emkay-voice/ovos-skill-math-practice/issues/1))
rather than only quizzing on arbitrary generated facts the user was
never actually taught. Not re-designed here to avoid the same
architecture being derived slightly differently in every `*-practice`
README - the shared design lives in one place and every sibling skill
points back to it.

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
