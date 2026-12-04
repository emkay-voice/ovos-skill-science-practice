# Development

## Architecture at a glance

- `science.py` - the science without OVOS: the data, finding an element,
  planet or constant in what was said, saying numbers in each language, and
  making quiz questions. Plain functions, easy to test.
- `topics.py` - the explained topics (atoms, electricity, density, waves,
  motion, energy, heat): the sums with friendly numbers and whole-number answers, the
  A/B/C facts (`data/facts.json`) and float-or-sink (`data/materials.json`).
  A topic is taught from `topic_<name>.dialog`, every line in order.
- `pictures.py` - the SVG pictures: the periodic table, an element's card,
  the solar system, a constant's card, formulas, atoms, a tank of water.
- `screen.py` - the quiz on the screen, the same file in every `*-practice`
  skill. Change it in one, copy it to the others.
- `__init__.py` - the skill: intents, asking, grading, teaching. Stop and
  no-answer handling is the same as in the sibling skills.

## Data

`data/elements.json` and `data/planets.json` are a Wikidata snapshot:

```bash
python tools/build_data.py
```

It fetches the 118 elements (atomic number, symbol, names and aliases in
every Emkay language) and the planets' names, and stops if anything looks
wrong (a missing element, two symbols). Aliases are kept as other accepted
answers (Danish "oxygen" next to "ilt") when they are plain words. Planet
sizes, distances and years are written in the script.

`data/constants.json` is hand-written: per constant its symbol, the value
taught (`teach`), two wrong values for the quiz (`wrong`), and its names in
every language - the first as said in a sentence ("the speed of light"), the
second for the screen, the rest other ways of asking. Units and how numbers
are said ("6,674 gange ti i minus 11") are per language in the same file.

## Grading

- Names: the answer is searched for the element's or planet's name, whole
  words, accents ignored; the longest name wins. Basque adds endings to names
  (`urrearen`), so there a name may be followed by a few letters.
- Numbers: numtag reads cardinals and ordinals in every language ("twenty
  six", "the third", "seksogtyve"); the last number wins.
- A/B/C: the option said back counts first ("a u", "100 degrees"); a letter
  counts only in a short answer, so "it is a ..." isn't letter A.
- Symbols are said letter by letter ("F E") so TTS doesn't read "Fe" as a word.

## Setup and tests

```bash
pip install -e ".[test]"
pytest tests/
python tools/screens.py      # docs/screens.svg for the README
```

`tests/test_locale.py` checks every language has every text with the same
`{fields}`. `test/end2end/golden_utterances_*.jsonl` lists utterances and the
intent each should land on.

## Versioning and releasing

The version is `version` in `pyproject.toml`. Pushing a tag `vX.Y.Z` that
matches it runs the tests, publishes to PyPI (trusted publishing) and makes a
GitHub release - see `.github/workflows/publish.yml`.

```bash
git commit -am "0.1.0a2"
git tag v0.1.0a2
git push && git push --tags
```
