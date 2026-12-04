# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""The science itself, without OVOS: the data (data/*.json), finding an
element, planet or constant in what was said, saying numbers in each
language, and making quiz questions. The skill (__init__.py) asks and grades;
everything here is plain functions, so it is easy to test.

data/elements.json and data/planets.json are a Wikidata snapshot made by
tools/build_data.py; data/constants.json is hand-written. Nothing is fetched
while the skill runs.
"""
import json
import random
import re
import unicodedata
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def _load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


ELEMENTS = {e["number"]: e for e in _load("elements.json")["elements"]}
_PLANET_DATA = _load("planets.json")
PLANETS = _PLANET_DATA["planets"]          # in order from the Sun
SUN = _PLANET_DATA["sun"]
_CONSTANT_DATA = _load("constants.json")
CONSTANTS = {c["id"]: c for c in _CONSTANT_DATA["constants"]}
UNITS = _CONSTANT_DATA["units"]
NUMBERS = _CONSTANT_DATA["numbers"]
LANGS = sorted(UNITS)

# Elements a quiz asks about: the ones people meet in school and daily life.
# Teaching goes through any of the 118.
COMMON_ELEMENTS = [1, 2, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
                   26, 29, 30, 47, 50, 53, 78, 79, 80, 82, 92]

# The groups "teach me the ..." knows, in the order they are taught.
GROUPS = {
    "first_ten": list(range(1, 11)),
    "alkali": [3, 11, 19, 37, 55, 87],
    "alkaline": [4, 12, 20, 38, 56, 88],
    "halogens": [9, 17, 35, 53, 85],
    "noble": [2, 10, 18, 36, 54, 86],
    "metals": [13, 26, 29, 30, 47, 50, 78, 79, 80, 82],
}

# What kind of element each is - for the colours of the periodic table.
CATEGORY = {}
for _n in [3, 11, 19, 37, 55, 87]:
    CATEGORY[_n] = "alkali"
for _n in [4, 12, 20, 38, 56, 88]:
    CATEGORY[_n] = "alkaline"
for _n in [2, 10, 18, 36, 54, 86, 118]:
    CATEGORY[_n] = "noble"
for _n in [9, 17, 35, 53, 85, 117]:
    CATEGORY[_n] = "halogen"
for _n in [5, 14, 32, 33, 51, 52]:
    CATEGORY[_n] = "metalloid"
for _n in [1, 6, 7, 8, 15, 16, 34]:
    CATEGORY[_n] = "nonmetal"
for _n in list(range(57, 72)):
    CATEGORY[_n] = "lanthanide"
for _n in list(range(89, 104)):
    CATEGORY[_n] = "actinide"
for _n in list(range(21, 31)) + list(range(39, 49)) + list(range(72, 81)) + list(range(104, 113)):
    CATEGORY[_n] = "transition"
for _n in [13, 31, 49, 50, 81, 82, 83, 84, 113, 114, 115, 116]:
    CATEGORY[_n] = "post_transition"


def table_position(n):
    """(row, column) of element n in the periodic table, both from 1. The
    lanthanides and actinides are rows 9 and 10, under the table."""
    if 57 <= n <= 71:
        return 9, n - 57 + 3
    if 89 <= n <= 103:
        return 10, n - 89 + 3
    if n == 1:
        return 1, 1
    if n == 2:
        return 1, 18
    for period, (first, last) in enumerate([(3, 10), (11, 18)], start=2):
        if first <= n <= last:
            i = n - first
            return period, i + 1 if i < 2 else i + 11
    for period, first in [(4, 19), (5, 37)]:
        if first <= n <= first + 17:
            return period, n - first + 1
    for period, first in [(6, 55), (7, 87)]:
        if n in (first, first + 1):
            return period, n - first + 1
        if first + 17 <= n <= first + 31:
            return period, n - first - 13
    raise ValueError(n)


# ----------------------------------------------------------------------
# Languages and words
# ----------------------------------------------------------------------

def lang_key(lang):
    """Emkay's language code for `lang` ('en-us' -> 'en-US'); English when the
    language is not one of Emkay's, and the language's other country when only
    the language matches ('pt-ao' -> 'pt-PT')."""
    lang = (lang or "en-US").replace("_", "-").lower()
    for key in LANGS:
        if key.lower() == lang:
            return key
    base = lang.split("-")[0]
    for key in LANGS:
        if key.lower().split("-")[0] == base:
            return key
    return "en-US"


def normalize(text):
    """Lower case, no accents, no punctuation, single spaces - what spoken
    text and names are compared as."""
    text = unicodedata.normalize("NFKD", str(text or "").casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


def _find(text, candidates, lang="en-US"):
    """The key whose name is found in `text` as whole words; the longest name
    wins, so 'lysets hastighed i luft' is not just 'lysets hastighed'.
    `candidates` is [(key, name), ...]. Basque adds endings to names
    ('urrearen' is gold's), so there a name may be followed by a few letters."""
    said = normalize(text)
    tail = r"[a-z]{0,6}" if lang_key(lang).startswith("eu") else ""
    best, best_len = None, 0
    for key, name in candidates:
        n = normalize(name)
        if n and len(n) > best_len and re.search(rf"(?:^| ){re.escape(n)}{tail}(?= |$)", said):
            best, best_len = key, len(n)
    return best


def element_name(n, lang):
    return ELEMENTS[n]["names"][lang_key(lang)]["name"]


def element_display_name(n, lang):
    name = element_name(n, lang)
    return name[:1].upper() + name[1:]


def resolve_element(text, lang):
    """The atomic number of the element named in `text`, or None."""
    key = lang_key(lang)
    candidates = []
    for n, e in ELEMENTS.items():
        names = e["names"][key]
        candidates += [(n, names["name"])] + [(n, a) for a in names["aliases"]]
    return _find(text, candidates, lang)


def resolve_symbol(text):
    """The atomic number of the element whose symbol is spoken in `text` -
    'Fe', 'f e', 'F.E.' - or None."""
    letters = re.sub(r"[^a-z]", "", normalize(text))
    for n, e in ELEMENTS.items():
        if e["symbol"].lower() == letters:
            return n
    return None


def spoken_symbol(symbol):
    """A symbol said letter by letter ('Fe' -> 'F E'), so it isn't read as a
    word."""
    return " ".join(symbol.upper())


def planet_name(i, lang):
    """The name of planet i (0 = Mercury)."""
    return PLANETS[i]["names"][lang_key(lang)]["name"]


def resolve_planet(text, lang):
    """The index (0 = Mercury) of the planet named in `text`, or None."""
    key = lang_key(lang)
    candidates = []
    for i, p in enumerate(PLANETS):
        names = p["names"][key]
        candidates += [(i, names["name"])] + [(i, a) for a in names["aliases"]]
    return _find(text, candidates, lang)


def constant_name(cid, lang):
    """How the constant is named in a sentence ('the speed of light')."""
    return CONSTANTS[cid]["names"][lang_key(lang)][0]


def constant_title(cid, lang):
    """The constant's name for the screen ('Speed of light'): the second name
    in constants.json, which is the one without an article."""
    names = CONSTANTS[cid]["names"][lang_key(lang)]
    title = names[1] if len(names) > 1 else names[0]
    return title[:1].upper() + title[1:]


def resolve_constant(text, lang):
    """The id of the constant named in `text`, or None."""
    key = lang_key(lang)
    return _find(text, [(cid, name) for cid, c in CONSTANTS.items() for name in c["names"][key]], lang)


# ----------------------------------------------------------------------
# Numbers
# ----------------------------------------------------------------------

def _plain(x, lang, display):
    """x with the language's decimal sign; big whole numbers grouped by
    thin spaces on the screen (300 000), never when spoken (TTS reads
    300000 best)."""
    fmt = NUMBERS[lang_key(lang)]
    if float(x) == int(x):
        s = str(int(abs(x)))
        if display and len(s) > 4:
            s = f"{int(abs(x)):,}".replace(",", " ")
    else:
        s = f"{abs(x):g}".replace(".", fmt["decimal"])
    if x < 0:
        s = ("−" if display else fmt["minus"] + " ") + s
    return s


def say_number(x, lang):
    """A plain number as spoken in `lang` (11,9 in Danish)."""
    return _plain(x, lang, False)


_SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def say_value(value, lang):
    """A value ({"n": ...} or {"m": ..., "e": ...}) with its unit, as spoken."""
    key = lang_key(lang)
    unit = UNITS[key][value["unit"]][1]
    if "m" in value:
        e = value["e"]
        exponent = (NUMBERS[key]["minus"] + " " + str(-e)) if e < 0 else str(e)
        number = NUMBERS[key]["power"].format(m=_plain(value["m"], key, False), e=exponent)
    else:
        number = _plain(value["n"], key, False)
    return f"{number} {unit}"


def show_value(value, lang):
    """A value with its unit, for the screen (6,674 × 10⁻¹¹ N·m²/kg²)."""
    key = lang_key(lang)
    unit = UNITS[key][value["unit"]][0]
    if "m" in value:
        number = f"{_plain(value['m'], key, True)} × 10{str(value['e']).translate(_SUPERSCRIPT)}"
    else:
        number = _plain(value["n"], key, True)
    sep = "" if unit.startswith("/") else " "
    return f"{number}{sep}{unit}"


# ----------------------------------------------------------------------
# Questions
#
# A question is a dict: "kind", what it is about, and "answer". Multiple
# choice questions also have "options" (three values or symbols) and
# "correct" (the index of the right one).
# ----------------------------------------------------------------------

def _symbol_options(n):
    """The right symbol and two real, wrong ones - from elements whose symbol
    starts with the same letter where there are such, so it isn't too easy."""
    symbol = ELEMENTS[n]["symbol"]
    same = [e["symbol"] for m, e in ELEMENTS.items()
            if m != n and e["symbol"][0] == symbol[0] and m <= 92]
    others = [ELEMENTS[m]["symbol"] for m in COMMON_ELEMENTS if m != n]
    pool = same if len(same) >= 2 else same + [s for s in others if s not in same]
    options = random.sample(pool, 2) + [symbol]
    random.shuffle(options)
    return options, options.index(symbol)


def element_question(n=None, kind=None):
    """A question about element n (a common one when None): which element has
    this symbol, what is its atomic number, or which is its symbol (A/B/C)."""
    n = n if n is not None else random.choice(COMMON_ELEMENTS)
    kind = kind or random.choice(["element_by_symbol", "element_number", "element_symbol"])
    q = {"kind": kind, "element": n, "answer": n}
    if kind == "element_symbol":
        q["options"], q["correct"] = _symbol_options(n)
    return q


def planet_question(i=None, kind=None):
    """A question about planet i (0 = Mercury; a random one when None)."""
    i = i if i is not None else random.randrange(len(PLANETS))
    kind = kind or random.choice(["planet_at_position", "planet_position", "planet_bigger", "planet_closer"])
    q = {"kind": kind, "planet": i}
    if kind in ("planet_bigger", "planet_closer"):
        other = random.choice([j for j in range(len(PLANETS)) if j != i])
        pair = [i, other]
        random.shuffle(pair)
        q["pair"] = pair
        if kind == "planet_bigger":
            q["answer"] = max(pair, key=lambda j: PLANETS[j]["diameter_km"])
        else:
            q["answer"] = min(pair)
    else:
        q["answer"] = i
    return q


def constant_question(cid=None):
    """Which of these three values is the constant? (A/B/C)"""
    cid = cid or random.choice(list(CONSTANTS))
    c = CONSTANTS[cid]
    right = {k: v for k, v in c["teach"].items() if k != "about"}
    options = [right] + [dict(w) for w in c["wrong"]]
    random.shuffle(options)
    return {"kind": "constant", "constant": cid, "options": options,
            "correct": options.index(right), "answer": cid}


def mixed_questions(count):
    """`count` questions across elements, planets and constants, no two about
    the same thing."""
    makers = [element_question, planet_question, constant_question]
    out, seen = [], set()
    while len(out) < count:
        q = random.choice(makers)()
        about = (q["kind"].split("_")[0], q.get("element", q.get("planet", q.get("constant"))))
        if about not in seen:
            seen.add(about)
            out.append(q)
    return out


def unique_questions(make, count, about):
    """`count` questions from `make()`, no two about the same thing."""
    out, seen = [], set()
    while len(out) < count:
        q = make()
        if q[about] not in seen:
            seen.add(q[about])
            out.append(q)
    return out
