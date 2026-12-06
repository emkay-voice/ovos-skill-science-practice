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
"""What the screen shows - and that a quiz works the same without one."""
import random
from unittest.mock import MagicMock, patch

import pytest

from ovos_skill_science_practice import pictures as P
from ovos_skill_science_practice import science as S
from ovos_skill_science_practice.screen import svg
import xml.etree.ElementTree as ET
from conftest import msg


def test_element_quiz_on_screen(skill, gui):
    skill.listen_for_answer = MagicMock(return_value="gold")
    with patch.object(S, "unique_questions", return_value=[S.element_question(79, "element_by_symbol")]):
        skill.handle_quiz_elements(msg())
    pics = gui.pictures()
    assert len(pics) == 3                    # question, answer, score
    assert ">?<" in pics[0] and ">Au<" in pics[0]
    assert ">Gold<" in pics[1]               # the answer shows the name
    gui.show_page.assert_called_once_with("SYSTEM_ImageFrame", override_idle=True)


def test_teaching_shows_each_item(skill, gui):
    skill.listen_for_answer = MagicMock(return_value=None)
    skill.handle_teach_planets(msg())
    pics = gui.pictures()
    assert len(pics) == 8
    assert ">Mercury<" in pics[0] and ">Neptune<" in pics[7]


def test_facts_are_shown(skill, gui):
    skill.handle_constant_value(msg(constant="absolute zero"))
    assert "−273.15 °C" in gui.pictures()[-1]


def test_no_screen_is_the_same_quiz(skill, monkeypatch):
    gui = MagicMock()
    gui.connected = False
    monkeypatch.setattr(type(skill), "gui", gui, raising=False)
    monkeypatch.setattr(type(skill), "settings", {}, raising=False)
    skill.listen_for_answer = MagicMock(return_value="no idea")
    skill.handle_quiz_planets(msg())
    gui.show_page.assert_not_called()
    assert skill.listen_for_answer.call_count == 5


def test_pictures_off_in_settings(skill, monkeypatch):
    gui = MagicMock()
    gui.connected = True
    monkeypatch.setattr(type(skill), "gui", gui, raising=False)
    monkeypatch.setattr(type(skill), "settings", {"show_pictures": False}, raising=False)
    skill.listen_for_answer = MagicMock(return_value="no idea")
    skill.handle_quiz_planets(msg())
    gui.show_page.assert_not_called()


@pytest.mark.parametrize("lang", S.LANGS)
def test_every_picture_is_well_formed_in_every_language(lang):
    random.seed(5)
    bodies = [P.periodic_table((26,)), P.element_picture(79, lang), P.element_picture(79, lang, False, False, True),
              P.element_symbol_picture(26, lang, ["Fe", "F", "Fr"], 0, 0)]
    bodies += [P.planet_teach_picture(i, lang, i + 1, 8) for i in range(8)]
    for kind in ["planet_at_position", "planet_position", "planet_bigger", "planet_closer"]:
        q = S.planet_question(kind=kind)
        bodies += [P.planet_question_picture(q, lang), P.planet_question_picture(q, lang, True)]
    for cid in S.CONSTANTS:
        q = S.constant_question(cid)
        bodies += [P.constant_picture(cid, lang, q["options"]), P.constant_picture(cid, lang, value_shown=True)]
    for body in bodies:
        ET.fromstring(svg(body))


@pytest.mark.parametrize("lang", S.LANGS)
def test_topic_pictures_are_well_formed(lang):
    from ovos_skill_science_practice import topics as TP
    bodies = [P.topic_picture(t, lang) for t in TP.TOPICS]
    bodies += [P.formula_picture(k, {"r": 1, "i": 2, "u": 3, "m": 4, "v": 5, "s": 6, "t": 7, "f": 8, "p": 9, "c": 10, "k": 11}, a, True)
               for k in P.FORMULA_PARTS for a in (None, 9)]
    bodies += [P.atom_picture(n, lang, c) for n in (1, 6, 11, 20, 26, 79) for c in (None, "protons", "electrons")]
    bodies += [P.float_picture("gold", 19.3, lang, a, True) for a in (False, True)]
    bodies += [P.fact_picture("Which particle has no charge at all?", ["a", "b", "c"], 0, 1)]
    for body in bodies:
        ET.fromstring(svg(body))
