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
"""Facts: an element, the planets, a constant."""
from conftest import msg, said


def spoken_dialog(skill):
    return skill.speak_dialog.call_args_list[-1][0][:2]


def test_element_info(skill):
    skill.handle_element_info(msg(element="gold"))
    assert spoken_dialog(skill) == ("element_info", {"element": "gold", "symbol": "A U", "number": 79})


def test_unknown_element(skill):
    skill.handle_element_info(msg(element="cheese"))
    assert spoken_dialog(skill) == ("element_not_understood", {"element": "cheese"})


def test_element_by_number(skill):
    skill.handle_element_by_number(msg(number="twenty six"))
    assert spoken_dialog(skill)[1]["element"] == "iron"
    skill.handle_element_by_number(msg(number="200"))
    assert said(skill)[-1] == "no_such_element_number"


def test_element_by_symbol(skill):
    skill.handle_element_by_symbol(msg(symbol="f e"))
    assert spoken_dialog(skill)[1]["element"] == "iron"
    skill.handle_element_by_symbol(msg(symbol="q q"))
    assert said(skill)[-1] == "symbol_not_understood"


def test_planets_in_order(skill):
    skill.handle_planets_in_order(msg())
    assert spoken_dialog(skill) == ("planets_in_order", {
        "planets": "Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus and Neptune"})


def test_planets_in_order_danish(danish):
    danish.handle_planets_in_order(msg())
    assert spoken_dialog(danish)[1]["planets"].endswith("Uranus og Neptun")


def test_planet_at_position(skill):
    skill.handle_planet_at_position(msg(number="third"))
    assert spoken_dialog(skill) == ("planet_at_position", {"planet": "Earth", "position": 3})
    skill.handle_planet_at_position(msg(number="nine"))
    assert said(skill)[-1] == "no_such_planet"


def test_constant_from_the_slot_or_the_whole_utterance(skill):
    skill.handle_constant_value(msg(constant="the planck constant"))
    assert skill.speak.call_args[0][0] == ("the Planck constant is 6.626 times ten to the power of minus 34 joule seconds.")
    skill.handle_constant_value(msg(utterance="how fast is light"))
    assert skill.speak.call_args[0][0] == "the speed of light is about 300000 kilometres per second."
    skill.handle_constant_value(msg(utterance="what is the meaning of life"))
    assert said(skill)[-1] == "constant_not_understood"
