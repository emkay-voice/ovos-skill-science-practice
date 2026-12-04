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
"""The quizzes, with get_response() mocked: what is asked, how answers are
graded, and the score."""
import random
from unittest.mock import MagicMock, patch

import pytest

from ovos_skill_science_practice import science as S
from conftest import msg, said


def answers(skill, *replies):
    skill.get_response = MagicMock(side_effect=list(replies))


def asked(skill):
    return [c[1]["dialog"] for c in skill.get_response.call_args_list]


def finished(skill):
    c = [c for c in skill.speak_dialog.call_args_list if c[0][0] == "quiz_finished"]
    return c[0][0][1] if c else None


def run(skill, questions):
    with patch.object(S, "unique_questions", return_value=questions),          patch.object(S, "mixed_questions", return_value=questions):
        skill.handle_quiz_science(msg())


def test_element_by_symbol_graded_by_the_name(skill):
    answers(skill, "it's gold", "silver")
    run(skill, [S.element_question(79, "element_by_symbol"), S.element_question(26, "element_by_symbol")])
    assert asked(skill) == ["q_element_by_symbol"] * 2
    assert skill.get_response.call_args_list[0][1]["data"] == {"symbol": "A U"}
    assert finished(skill) == {"correct": 1, "total": 2}
    wrong = [c for c in skill.speak_dialog.call_args_list if c[0][0] == "wrong_element"][0]
    assert wrong[0][1] == {"element": "iron"}


def test_atomic_number_graded_as_a_spoken_number(skill):
    answers(skill, "twenty six", "it's 8", "seven")
    run(skill, [S.element_question(26, "element_number"), S.element_question(8, "element_number"),
                S.element_question(1, "element_number")])
    assert finished(skill) == {"correct": 2, "total": 3}
    assert ("wrong_number", {"element": "hydrogen", "number": 1}) in [c[0][:2] for c in skill.speak_dialog.call_args_list]


def test_symbol_choice_by_letter_or_by_the_letters_of_the_symbol(skill):
    q1 = {"kind": "element_symbol", "element": 79, "answer": 79, "options": ["Ag", "Au", "Al"], "correct": 1}
    q2 = dict(q1)
    q3 = dict(q1)
    answers(skill, "b", "a u", "c")
    run(skill, [q1, q2, q3])
    data = skill.get_response.call_args_list[0][1]["data"]
    assert data == {"element": "gold", "choice_a": "A G", "choice_b": "A U", "choice_c": "A L"}
    assert finished(skill) == {"correct": 2, "total": 3}


def test_planets(skill):
    answers(skill, "Mars", "the third", "Jupiter", "Venus")
    run(skill, [S.planet_question(3, "planet_at_position"), S.planet_question(2, "planet_position"),
                {"kind": "planet_bigger", "planet": 2, "pair": [2, 4], "answer": 4},
                {"kind": "planet_closer", "planet": 0, "pair": [1, 0], "answer": 0}])
    assert asked(skill) == ["q_planet_at_position", "q_planet_position", "q_planet_bigger", "q_planet_closer"]
    assert skill.get_response.call_args_list[0][1]["data"] == {"position": 4}
    assert finished(skill) == {"correct": 3, "total": 4}
    assert ("wrong_planet", {"planet": "Mercury"}) in [c[0][:2] for c in skill.speak_dialog.call_args_list]


def test_constant_choice(skill):
    random.seed(4)
    q = S.constant_question("light")
    right = "ABC"[q["correct"]]
    wrong = next(l for l in "ABC" if l != right)
    answers(skill, right.lower(), f"I think {wrong.lower()}")
    run(skill, [q, S.constant_question("light")])
    data = skill.get_response.call_args_list[0][1]["data"]
    assert data["name"] == "the speed of light"
    assert data[f"choice_{right.lower()}"] == "300000 kilometres per second"
    assert finished(skill)["correct"] >= 1


def test_saying_the_value_back_counts(skill):
    q = {"kind": "constant", "constant": "boiling_water", "answer": "boiling_water", "correct": 2,
         "options": [{"n": 50, "unit": "celsius"}, {"n": 150, "unit": "celsius"}, {"n": 100, "unit": "celsius"}]}
    answers(skill, "100 degrees celsius")
    run(skill, [q])
    assert finished(skill) == {"correct": 1, "total": 1}


def test_a_long_answer_with_an_a_in_it_is_not_letter_a(skill):
    q = {"kind": "constant", "constant": "boiling_water", "answer": "boiling_water", "correct": 2,
         "options": [{"n": 50, "unit": "celsius"}, {"n": 150, "unit": "celsius"}, {"n": 100, "unit": "celsius"}]}
    answers(skill, "it is a very hot number I think")
    run(skill, [q])
    assert finished(skill) == {"correct": 0, "total": 1}


def test_danish_quiz(danish):
    answers(danish, "guld", "seksogtyve", "Jorden")
    run(danish, [S.element_question(79, "element_by_symbol"), S.element_question(26, "element_number"),
                 S.planet_question(2, "planet_at_position")])
    assert finished(danish) == {"correct": 3, "total": 3}


@pytest.mark.parametrize("handler,about", [("handle_quiz_elements", "element"), ("handle_quiz_planets", "planet"),
                                           ("handle_quiz_constants", "constant")])
def test_each_topic_quiz_asks_five_about_its_topic(skill, handler, about):
    skill.get_response = MagicMock(return_value="no idea")
    getattr(skill, handler)(msg())
    assert skill.get_response.call_count == 5
    assert finished(skill) == {"correct": 0, "total": 5}
