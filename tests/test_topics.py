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
"""The explained topics: the sums, the facts, float or sink, teaching and
the quiz on what was taught."""
import random
from unittest.mock import MagicMock, patch

import pytest

from ovos_skill_science_practice import science as S
from ovos_skill_science_practice import topics as TP
from conftest import msg, said


def finished(skill):
    return [c[0][1] for c in skill.speak_dialog.call_args_list if c[0][0] == "quiz_finished"][-1]


def run(skill, questions, *answers):
    skill.listen_for_answer = MagicMock(side_effect=list(answers))
    with patch.object(TP, "topic_questions", return_value=questions):
        skill.handle_quiz_electricity(msg())


# ------------------------------------------------------------- the data

def test_facts_are_complete_in_every_language():
    for f in TP.FACTS:
        assert f["topic"] in TP.TOPICS
        assert set(f["question"]) == set(S.LANGS) == set(f["options"]), f["id"]
        for lang in S.LANGS:
            assert len({o.casefold() for o in f["options"][lang]}) == 3, (f["id"], lang)


def test_every_topic_has_facts():
    for topic in TP.TOPICS:
        assert len([f for f in TP.FACTS if f["topic"] == topic]) >= 3


def test_materials_have_every_language():
    for key, m in TP.MATERIALS.items():
        assert set(m["names"]) == set(S.LANGS), key


def test_shells():
    assert TP.shells(1) == [1]
    assert TP.shells(6) == [2, 4]
    assert TP.shells(11) == [2, 8, 1]
    assert TP.shells(20) == [2, 8, 8, 2]


# ------------------------------------------------------- the sums are right

@pytest.mark.parametrize("seed", range(20))
def test_worked_answers_are_whole_and_right(seed):
    random.seed(seed)
    for topic in TP.TOPICS:
        for _ in range(20):
            q = TP.WORKED[topic]()
            v, kind, a = q["values"], q["kind"], q["answer"]
            if kind == "float":
                assert a == (v["rho"] < 1)
                continue
            assert isinstance(a, int) and (a > 0 or kind == "celsius")
            expected = {
                "ohm_u": lambda: v["r"] * v["i"], "ohm_i": lambda: v["u"] / v["r"], "ohm_r": lambda: v["u"] / v["i"],
                "power": lambda: v["u"] * v["i"], "density": lambda: v["m"] / v["v"], "speed": lambda: v["s"] / v["t"],
                "distance": lambda: v["v"] * v["t"], "weight": lambda: v["m"] * 10, "wavelength": lambda: 340 / v["f"],
                "thunder": lambda: 340 * v["t"], "protons": lambda: v["n"], "electrons": lambda: v["n"],
                "kwh": lambda: v["p"] * v["t"] / 1000, "kelvin": lambda: v["c"] + 273, "celsius": lambda: v["k"] - 273,
            }[kind]()
            assert a == expected, q


def test_lithium_floats_and_gold_sinks():
    assert TP.float_question(("element", 3))["answer"] is True
    assert TP.float_question(("element", 79))["answer"] is False
    assert TP.float_question(("material", "ice"))["answer"] is True


def test_topic_questions_mix_facts_and_sums_without_repeats():
    random.seed(7)
    for topic in TP.TOPICS:
        qs = TP.topic_questions(topic, 5, "en-us")
        assert len(qs) == 5
        assert any(q["kind"] == "fact" for q in qs) and any(q["kind"] != "fact" for q in qs)
        keys = [q.get("id") or (q["kind"], tuple(sorted(q["values"].items()))) for q in qs]
        assert len(set(keys)) == 5
        assert all(q["topic"] == topic for q in qs)


# --------------------------------------------------------------- asking

def test_ohms_law_question(skill):
    q = {"kind": "ohm_u", "topic": "electricity", "values": {"r": 10, "i": 2}, "answer": 20}
    run(skill, [q, dict(q)], "twenty volt", "thirty")
    first = skill.listen_for_answer.call_args_list[0][1]
    assert first["dialog"] == "q_ohm_u" and first["data"] == {"r": 10, "i": 2}
    assert finished(skill) == {"correct": 1, "total": 2}
    wrong = [c[0][1] for c in skill.speak_dialog.call_args_list if c[0][0] == "wrong_worked"][0]
    assert wrong == {"answer": "20 volt"}


def test_float_or_sink(skill):
    gold = {"kind": "float", "topic": "density", "values": {"what": "element", "key": 79, "rho": 19.3}, "answer": False}
    ice = {"kind": "float", "topic": "density", "values": {"what": "material", "key": "ice", "rho": 0.92}, "answer": True}
    run(skill, [gold, ice, dict(ice)], "it sinks", "it floats", "sinks")
    data = [c[1]["data"] for c in skill.listen_for_answer.call_args_list]
    assert data == [{"what": "gold"}, {"what": "ice"}, {"what": "ice"}]
    assert finished(skill) == {"correct": 2, "total": 3}
    assert ("wrong_floats", {"what": "ice"}) in [c[0][:2] for c in skill.speak_dialog.call_args_list]


def test_float_in_danish(danish):
    gold = {"kind": "float", "topic": "density", "values": {"what": "element", "key": 79, "rho": 19.3}, "answer": False}
    danish.listen_for_answer = MagicMock(return_value="den synker")
    with patch.object(TP, "topic_questions", return_value=[gold]):
        danish.handle_quiz_density(msg())
    assert danish.listen_for_answer.call_args[1]["data"] == {"what": "guld"}
    assert finished(danish) == {"correct": 1, "total": 1}


def test_fact_question(skill):
    random.seed(1)
    q = next(x for x in TP.fact_questions("atoms", "en-us") if x["id"] == "negative_particle")
    letter = "abc"[q["correct"]]
    run(skill, [q, dict(q)], letter, "the proton" if q["options"][q["correct"]] != "the proton" else "the neutron")
    assert skill.listen_for_answer.call_args_list[0][1]["dialog"] == "ask_choices"
    assert finished(skill) == {"correct": 1, "total": 2}


def test_protons(skill):
    q = {"kind": "protons", "topic": "atoms", "values": {"n": 6}, "answer": 6}
    run(skill, [q], "six")
    assert skill.listen_for_answer.call_args[1]["data"] == {"element": "carbon"}
    assert finished(skill) == {"correct": 1, "total": 1}


@pytest.mark.parametrize("handler", ["handle_quiz_atoms", "handle_quiz_electricity", "handle_quiz_density",
                                     "handle_quiz_waves", "handle_quiz_motion", "handle_quiz_energy",
                                     "handle_quiz_heat", "handle_quiz_science"])
def test_every_topic_quiz_runs_five_questions(skill, handler):
    skill.listen_for_answer = MagicMock(return_value="no idea")
    getattr(skill, handler)(msg())
    assert skill.listen_for_answer.call_count == 5
    assert finished(skill) == {"correct": 0, "total": 5}


@pytest.mark.parametrize("lang", S.LANGS)
def test_every_question_kind_has_its_words_in_every_language(monkeypatch, lang):
    from conftest import make_skill
    s = make_skill(monkeypatch, lang.lower())
    random.seed(3)
    for topic in TP.TOPICS:
        for q in TP.topic_questions(topic, 5, lang):
            if q["kind"] in ("fact", "float"):
                continue
            text = s._dialog(f"q_{q['kind']}", q["values"] if q["kind"] not in ("protons", "electrons") else {"element": "X"})
            assert "{" not in text
            assert "{" not in s._dialog(f"a_{q['kind']}", {"answer": q["answer"]})


# ------------------------------------------------------------- teaching

@pytest.mark.parametrize("topic", TP.TOPICS)
def test_teaching_a_topic_tells_the_whole_story(skill, topic):
    skill.listen_for_answer = MagicMock(return_value=None)
    getattr(skill, f"handle_teach_{topic}")(msg())
    spoken = [c[0][0] for c in skill.speak.call_args_list]
    assert len(spoken) >= 5
    assert skill._taught == [("topic", topic)]
    assert said(skill)[-1] == "topic_finished"


def test_teaching_electricity_says_ohms_law(skill):
    skill.listen_for_answer = MagicMock(return_value=None)
    skill.handle_teach_electricity(msg())
    assert any("U equals R times I" in c[0][0] for c in skill.speak.call_args_list)


def test_repeat_tells_it_again(skill):
    skill.listen_for_answer = MagicMock(side_effect=["repeat", None])
    skill.handle_teach_atoms(msg())
    assert skill.speak.call_count == 10


def test_quiz_on_a_taught_topic(skill):
    skill.listen_for_answer = MagicMock(return_value=None)
    skill.handle_teach_waves(msg())
    skill.speak_dialog.reset_mock()
    skill.listen_for_answer = MagicMock(return_value="no idea")
    with patch.object(TP, "topic_questions", wraps=TP.topic_questions) as made:
        skill.handle_quiz_taught(msg())
    assert made.call_args[0][0] == "waves"
    assert skill.listen_for_answer.call_count == 5


def test_topic_pictures(skill, gui):
    skill.listen_for_answer = MagicMock(return_value=None)
    skill.handle_teach_electricity(msg())
    assert "U = R · I" in gui.pictures()[0]
    q = {"kind": "ohm_u", "topic": "electricity", "values": {"r": 10, "i": 2}, "answer": 20}
    run(skill, [q], "twenty")
    pics = gui.pictures()
    assert "R = 10 Ω" in pics[-3] and "U = ?" in pics[-3]
    assert "U = 20 V" in pics[-2]


def test_negative_celsius_is_read(skill):
    q = {"kind": "celsius", "topic": "heat", "values": {"k": 200}, "answer": -73}
    skill.listen_for_answer = MagicMock(return_value="minus seventy three")
    with patch.object(TP, "topic_questions", return_value=[q]):
        skill.handle_quiz_heat(msg())
    assert finished(skill) == {"correct": 1, "total": 1}
