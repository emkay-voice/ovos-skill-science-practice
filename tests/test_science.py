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

"""The data and the plain functions in science.py."""
import random

import pytest

from ovos_skill_science_practice import science as S


def test_all_118_elements_with_a_name_in_every_language():
    assert sorted(S.ELEMENTS) == list(range(1, 119))
    for n, e in S.ELEMENTS.items():
        assert set(e["names"]) == set(S.LANGS), n
        assert all(v["name"] for v in e["names"].values()), n


def test_symbols_are_unique_and_well_formed():
    symbols = [e["symbol"] for e in S.ELEMENTS.values()]
    assert len(set(symbols)) == 118
    assert S.ELEMENTS[79]["symbol"] == "Au" and S.ELEMENTS[26]["symbol"] == "Fe"


def test_every_element_has_its_own_place_in_the_table():
    places = [S.table_position(n) for n in range(1, 119)]
    assert len(set(places)) == 118
    assert S.table_position(1) == (1, 1) and S.table_position(2) == (1, 18)
    assert S.table_position(26) == (4, 8)      # iron, group 8
    assert S.table_position(79) == (6, 11)     # gold, group 11
    assert S.table_position(86) == (6, 18)     # radon
    assert S.table_position(118) == (7, 18)
    assert S.table_position(57)[0] == 9 and S.table_position(103)[0] == 10


def test_every_element_has_a_category():
    assert set(S.CATEGORY) == set(range(1, 119))


def test_groups_hold_what_they_say():
    assert S.GROUPS["noble"] == [2, 10, 18, 36, 54, 86]
    assert all(S.CATEGORY[n] == "noble" for n in S.GROUPS["noble"])
    assert all(S.CATEGORY[n] == "alkali" for n in S.GROUPS["alkali"])
    assert all(S.CATEGORY[n] == "halogen" for n in S.GROUPS["halogens"])


def test_planets_in_order_with_their_numbers():
    assert len(S.PLANETS) == 8
    distances = [p["distance_mkm"] for p in S.PLANETS]
    assert distances == sorted(distances)
    assert max(range(8), key=lambda i: S.PLANETS[i]["diameter_km"]) == 4   # Jupiter
    assert S.planet_name(2, "en-us") == "Earth"
    for p in S.PLANETS:
        assert set(p["names"]) == set(S.LANGS)


def test_constants_have_names_units_and_numbers_in_every_language():
    for cid, c in S.CONSTANTS.items():
        assert set(c["names"]) == set(S.LANGS), cid
        assert all(len(v) >= 1 for v in c["names"].values()), cid
        for value in [c["teach"]] + c["wrong"]:
            assert value["unit"] in S.UNITS["en-US"], cid
        assert len(c["wrong"]) == 2
    for lang in S.LANGS:
        assert set(S.UNITS[lang]) == set(S.UNITS["en-US"]), lang
        assert "{m}" in S.NUMBERS[lang]["power"] and "{e}" in S.NUMBERS[lang]["power"], lang


@pytest.mark.parametrize("lang,expected", [("en-us", "en-US"), ("da_DK", "da-DK"), ("pt-ao", "pt-BR"),
                                           ("sv-se", "sv-SE"), ("nb-no", "nb-NO"), ("fi-fi", "en-US"), ("", "en-US")])
def test_lang_key(lang, expected):
    assert S.lang_key(lang) == expected


@pytest.mark.parametrize("said,lang,n", [
    ("gold", "en-us", 79), ("I think it's iron", "en-us", 26), ("det er ilt", "da-dk", 8),
    ("brint", "da-dk", 1), ("Sauerstoff", "de-de", 8), ("é o ouro", "pt-pt", 79),
    ("c'est le néon", "fr-fr", 10), ("urrearen ikurra", "eu-es", 79), ("banana", "en-us", None),
])
def test_resolve_element(said, lang, n):
    assert S.resolve_element(said, lang) == n


def test_longest_name_wins():
    # "speed of sound" must not be read as some shorter constant name inside it
    assert S.resolve_constant("what is the speed of sound in air", "en-us") == "sound"
    assert S.resolve_constant("hvad er lysets hastighed", "da-dk") == "light"
    assert S.resolve_constant("what is a pancake", "en-us") is None


@pytest.mark.parametrize("said,n", [("Fe", 26), ("f e", 26), ("A.U.", 79), ("h", 1), ("xyz", None)])
def test_resolve_symbol(said, n):
    assert S.resolve_symbol(said) == n


def test_spoken_symbol_is_letter_by_letter():
    assert S.spoken_symbol("Fe") == "F E"


def test_resolve_planet():
    assert S.resolve_planet("Mars", "en-us") == 3
    assert S.resolve_planet("jeg tror det er Jorden", "da-dk") == 2
    assert S.resolve_planet("Giove", "it-it") == 4


def test_values_said_and_shown_in_each_language():
    g = S.CONSTANTS["G"]["teach"]
    assert S.say_value(g, "en-us") == "6.674 times ten to the power of minus 11 newton square metres per kilogram squared"
    assert S.say_value(g, "da-dk").startswith("6,674 gange ti i minus 11")
    assert S.show_value(g, "en-us") == "6.674 × 10⁻¹¹ N·m²/kg²"
    zero = S.CONSTANTS["absolute_zero"]["teach"]
    assert S.say_value(zero, "fr-fr") == "moins 273,15 degrés Celsius"
    assert S.show_value(zero, "en-us") == "−273.15 °C"
    light = S.CONSTANTS["light"]["teach"]
    assert S.say_value(light, "en-us") == "300000 kilometres per second"   # TTS reads digits best
    assert S.show_value(light, "en-us") == "300 000 km/s"
    assert S.show_value(S.CONSTANTS["avogadro"]["teach"], "en-us") == "6.022 × 10²³/mol"


def test_element_symbol_options_are_real_distinct_symbols():
    random.seed(1)
    real = {e["symbol"] for e in S.ELEMENTS.values()}
    for _ in range(300):
        q = S.element_question(kind="element_symbol")
        assert len(set(q["options"])) == 3 and set(q["options"]) <= real
        assert q["options"][q["correct"]] == S.ELEMENTS[q["element"]]["symbol"]


def test_quiz_elements_are_common_ones():
    for _ in range(100):
        assert S.element_question()["element"] in S.COMMON_ELEMENTS


def test_planet_comparisons_have_the_right_answer():
    random.seed(2)
    for _ in range(300):
        q = S.planet_question(kind="planet_bigger")
        a, b = q["pair"]
        assert a != b
        assert S.PLANETS[q["answer"]]["diameter_km"] == max(S.PLANETS[a]["diameter_km"], S.PLANETS[b]["diameter_km"])
        q = S.planet_question(kind="planet_closer")
        assert q["answer"] == min(q["pair"])


def test_constant_questions_have_one_right_value():
    for cid in S.CONSTANTS:
        q = S.constant_question(cid)
        right = {k: v for k, v in S.CONSTANTS[cid]["teach"].items() if k != "about"}
        assert q["options"][q["correct"]] == right
        assert len({str(o) for o in q["options"]}) == 3


def test_quizzes_never_ask_twice_about_the_same_thing():
    random.seed(3)
    for _ in range(50):
        qs = S.mixed_questions(5)
        keys = [(q["kind"].split("_")[0], q.get("element", q.get("planet", q.get("constant")))) for q in qs]
        assert len(set(keys)) == 5
        assert len({q["planet"] for q in S.unique_questions(S.planet_question, 5, "planet")}) == 5
