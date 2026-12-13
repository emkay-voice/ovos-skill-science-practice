# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-science-practice/main/icon.png' card_color='#27AE60' width='50' height='50' style='vertical-align:bottom'/> Science Practice

Practice science by voice: the periodic table, the eight planets and the
best known physical constants - and atoms, electricity and magnetism,
density, sound and light, motion and force, energy, temperature and states
of matter. Ask a fact, let Emkay teach you,
then get a quiz on exactly what you were just taught. Fully offline, in all
of Emkay's languages.

Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

[![Build](https://github.com/emkay-voice/ovos-skill-science-practice/actions/workflows/publish.yml/badge.svg)](https://github.com/emkay-voice/ovos-skill-science-practice/actions/workflows/publish.yml)
[![PyPI version](https://img.shields.io/pypi/v/ovos-skill-science-practice.svg)](https://pypi.org/project/ovos-skill-science-practice/)

<p align="center"><img src="https://raw.githubusercontent.com/emkay-voice/ovos-skill-science-practice/main/docs/screens.svg" width="900" alt="Six screens: the periodic table with iron's card and its atomic number hidden; Earth and Saturn next to the Sun; the speed of light as A, B, C; Ohm's law with R and I given and U asked; a carbon atom with its protons asked; lithium floating in a tank of water."></p>

## Examples

```
"what is the symbol for gold"
"which element has atomic number 26"
"list the planets"
"what is the speed of light"
"teach me the noble gases"
"teach me the planets"
"teach me the physical constants"
"teach me about atoms"
"explain ohm's law"
"why do things float"
"teach me about sound and light"
"teach me about force and motion"
"teach me about energy"
"teach me about temperature"
"quiz me on the periodic table"
"quiz me on the planets"
"quiz me on physical constants"
"quiz me on electricity"
"quiz me on density"
"quiz me on science"                    (a bit of everything)
"quiz me on what you taught me"
"lær mig ædelgasserne"                  (Danish)
"quiz mig i planeterne"                 (Danish)
"hvad er lysets hastighed"              (Danish)
"lær mig ohms lov"                      (Danish)
"quiz mig i massefylde"                 (Danish)
```

## What it knows

- **The periodic table** - all 118 elements with symbol and atomic number.
  Teaching goes through a group: the first ten, the alkali metals, the
  alkaline earth metals, the halogens, the noble gases, or ten everyday
  metals. Quizzes stick to the elements people meet in school and daily life.
- **The solar system** - the eight planets in order, their size, their
  distance from the Sun and how long a year lasts there.
- **Numbers of nature** - eleven well known constants, from the speed of
  light and absolute zero to the Planck and Avogadro constants. They are
  taught the way they are usually said ("about 300 000 kilometres per
  second"), and quizzed as A, B or C, since nobody says 6.674 × 10⁻¹¹ out
  loud to be graded.

- **Explained topics** - seven topics told as a short story, a sentence at a
  time, with a picture: **atoms** (nucleus, protons, neutrons, electrons),
  **electricity and magnetism** (current, voltage, resistance, Ohm's law,
  power, magnets), **density** (mass and volume, what floats and why),
  **sound and light** (waves, frequency, wavelength, the thunderstorm
  trick), **motion and force** (speed, newton, gravity, friction),
  **energy** (forms of energy, joule and kilowatt-hours, renewable sources)
  and **temperature** (solid, liquid and gas, melting and boiling, kelvin).
  Say "repeat" to hear it all again.

## Quizzes

Five questions, a mix of kinds:

- *Which element has the symbol F E?* - say the element.
- *What is the atomic number of iron?* - say the number.
- *What is the symbol for gold? A: A G, B: A U or C: A L?* - say the letter.
- *Which planet is number 4 from the sun? / What number is Mars? / Which is
  bigger, Earth or Saturn?* - say the planet or the number.
- *Which of these is the speed of light? A, B or C?* - say the letter.
- *A resistor of 10 ohm has 2 ampere running through it. How many volt is
  that?* - small sums with the topic's formula and friendly numbers (Ohm's
  law, power, density, speed, weight, wavelength, how far away the storm
  is, kilowatt-hours, Celsius and kelvin), always with a whole-number answer.
- *Does lithium float or sink in water?* - and it floats.
- *Which particle has no charge at all? A, B or C?* - facts about each topic.

`"quiz me on what you taught me"` asks one question about each thing just
taught - and only those. The teach-then-practice pattern is shared with
[math-practice](https://github.com/emkay-voice/ovos-skill-math-practice)
([issue #1](https://github.com/emkay-voice/ovos-skill-math-practice/issues/1))
and [geography-practice](https://github.com/emkay-voice/ovos-skill-geography-practice).
Say "stop" to end a quiz; a question nobody answers ends it too.

## On a screen

On a device with a screen - Emkay, a Mark II, any OVOS with a GUI - you see
what is asked: the periodic table with the element's card (the asked part is
a question mark), the planets next to the Sun, the constant's symbol and the
A/B/C choices. A dot per question turns green or red, and the score comes at
the end. Without a screen it is the same quiz by voice.

## Settings

| Setting | Default | |
|---|---|---|
| `show_pictures` | on | Show the pictures on the screen |

**Time to think** (`answer_seconds`, 30 seconds): an answer is heard without the wake word,
however long you think – the listener's hybrid mode, through [ovos-patient-listening](https://github.com/emkay-voice/ovos-patient-listening). After a quiet while it says "take your time", then "are you
still there?".

## Languages

English, Danish, German, Spanish, French, Italian, Dutch, Portuguese (Brazil
and Portugal), Catalan, Galician and Basque. The element and planet names
come from Wikidata in every language; the rest is translated by hand or
machine-assisted - corrections are welcome.

## Where the data comes from

Nothing is fetched while the skill runs - it all ships with the skill.

- **Elements and planet names**: [Wikidata](https://www.wikidata.org) (CC0),
  saved in `data/elements.json` and `data/planets.json` by
  `tools/build_data.py`. Run it again to refresh.
- **Planet sizes, distances and years**: NASA/JPL (public domain), in
  `tools/build_data.py`.
- **Constants**: written for this skill, from CODATA and NASA values, in
  `data/constants.json`.
- **The explained topics**: written for this skill - the stories are
  `topic_*.dialog` in each language, the A/B/C facts `data/facts.json`, the
  float-or-sink materials `data/materials.json`, the sums `topics.py`.

See [DEVELOPMENT.md](https://github.com/emkay-voice/ovos-skill-science-practice/blob/main/DEVELOPMENT.md) for how it is built.

## Install

```
pip install ovos-skill-science-practice
```

## Category
**Education**

## Tags
#science #education #chemistry #astronomy #physics #quiz #kids

## Questions and ideas

Ask, share an idea or show what you made in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-science-practice/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.

Element and planet names from Wikidata (CC0). Planet figures from NASA/JPL (public domain).
