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
"""Teaching one at a time with "repeat", and the quiz on exactly what was
taught."""
from unittest.mock import MagicMock

from ovos_skill_science_practice import science as S
from conftest import msg, said


def test_teach_planets_says_all_eight_in_order(skill):
    skill.listen_for_answer = MagicMock(return_value="next")
    skill.handle_teach_planets(msg())
    spoken = [c[0][0] for c in skill.speak.call_args_list]
    assert spoken[0] == "here are the eight planets, from the sun and out."
    assert spoken[1].startswith("Mercury is number 1 from the sun. It is 4879 kilometres across")
    assert "88 days" in spoken[1]
    assert "11.9 years" in spoken[5] and "165 years" in spoken[8]
    assert len(spoken) == 9
    assert skill.listen_for_answer.call_count == 7      # not after the last one
    assert skill._taught == [("planet", i) for i in range(8)]
    assert said(skill)[-1] == "teaching_finished"


def test_repeat_says_it_again(skill):
    skill.listen_for_answer = MagicMock(side_effect=["repeat", None, None, None, None, None, None])
    skill.handle_teach_planets(msg())
    spoken = [c[0][0] for c in skill.speak.call_args_list]
    assert spoken[1] == spoken[2]


def test_silence_during_teaching_means_go_on(skill):
    skill.listen_for_answer = MagicMock(return_value=None)
    skill.handle_teach_elements(msg(utterance="teach me the elements"))
    assert len(skill._taught) == 10
    assert "quiz_no_answer" not in said(skill)


def test_teach_a_group(skill):
    skill.listen_for_answer = MagicMock(return_value=None)
    skill.handle_teach_elements(msg(group="noble gases", utterance="teach me the noble gases"))
    assert skill._taught == [("element", n) for n in S.GROUPS["noble"]]
    spoken = [c[0][0] for c in skill.speak.call_args_list]
    assert spoken[0] == "here are the noble gases, 6 of them, one at a time."
    assert spoken[1] == "helium: symbol H E, atomic number 2."


def test_teach_a_group_in_danish(danish):
    danish.listen_for_answer = MagicMock(return_value=None)
    danish.handle_teach_elements(msg(group="ædelgasserne", utterance="lær mig ædelgasserne"))
    assert danish._taught == [("element", n) for n in S.GROUPS["noble"]]


def test_teach_constants(skill):
    skill.listen_for_answer = MagicMock(return_value=None)
    skill.handle_teach_constants(msg())
    assert len(skill._taught) == 6
    spoken = " ".join(c[0][0] for c in skill.speak.call_args_list)
    assert " is " in spoken


def test_quiz_on_what_was_taught_asks_about_each_and_only_those(skill):
    skill.listen_for_answer = MagicMock(return_value=None)
    skill.handle_teach_elements(msg(group="halogens", utterance="teach me the halogens"))
    skill.speak_dialog.reset_mock()
    skill.listen_for_answer = MagicMock(return_value="no idea")
    skill.handle_quiz_taught(msg())
    assert skill.listen_for_answer.call_count == len(S.GROUPS["halogens"])
    finished = [c[0][1] for c in skill.speak_dialog.call_args_list if c[0][0] == "quiz_finished"][0]
    assert finished["total"] == len(S.GROUPS["halogens"])


def test_quiz_taught_planets_asks_about_their_places(skill):
    skill._taught = [("planet", 2), ("planet", 5)]
    skill.listen_for_answer = MagicMock(return_value="no idea")
    skill.handle_quiz_taught(msg())
    dialogs = [c[1]["dialog"] for c in skill.listen_for_answer.call_args_list]
    assert set(dialogs) <= {"q_planet_at_position", "q_planet_position"} and len(dialogs) == 2


def test_nothing_taught_yet(skill):
    skill.handle_quiz_taught(msg())
    assert said(skill) == ["nothing_taught_yet"]
