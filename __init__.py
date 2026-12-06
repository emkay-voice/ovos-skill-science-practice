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

"""
Science practice: the periodic table, the solar system and the best known
physical constants - facts when asked, teaching one at a time, and quizzes,
including a quiz on exactly what was just taught. And topics that are
explained rather than looked up (topics.py): atoms, electricity and
magnetism, density, sound and light, motion and force, energy, temperature
and states of matter - each taught as a
short story and quizzed with small sums and A/B/C facts.

The same pattern as ovos-skill-math-practice and ovos-skill-geography-practice
(teach-then-practice, ovos-skill-math-practice#1): the same stop and
no-answer handling, and the same screen (screen.py). The science lives in
science.py, the pictures in pictures.py. Fully offline - see README.md for
where the data comes from.
"""

import functools
import random
import threading

from ovos_bus_client.message import Message
from ovos_bus_client.session import SessionManager
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills.converse import ConversationalSkill
from ovos_workshop.skills import OVOSSkill
from numtag import Reason, UnsupportedLanguageError, tag_numbers

from .asking import Asking
from . import pictures as P
from . import science as S
from . import topics as TP
from .screen import QuizScreen, RELEASE_AFTER

NUM_QUIZ_QUESTIONS = 5
# How many constants one "teach me the physical constants" goes through.
TEACH_MAX_CONSTANTS = 6
LETTERS = "ABC"


class QuizStopped(Exception):
    """Raised inside a quiz or lesson once "stop" was requested for its
    session, so the question loop ends instead of asking the next one."""


class QuizAbandoned(Exception):
    """Raised when a question gets no answer (silence, timeout or
    "cancel"), so the quiz ends instead of asking the next question."""


# How many silent listening windows get_response() allows before it gives
# up and returns None. ovos-workshop's default, -1, never gives up on 7.x
# (fixed in 9.x by ovos-workshop#514). 2 = one extra chance for a slow answer.
ASK_RETRIES = 2


def _session_id(message):
    try:
        return SessionManager.get(message).session_id
    except Exception:  # no usable session in the message
        return "default"


def stoppable(handler):
    """Marks an intent handler as stoppable: while it runs, can_stop()
    answers True for its session, and a stop for that session makes the
    next (or current) question end the handler quietly."""
    @functools.wraps(handler)
    def wrapper(self, message):
        sid = _session_id(message)
        state = self._stop_state()
        state["active"].add(sid)
        state["requested"].discard(sid)
        state["local"].sid = sid
        state["local"].message = message
        try:
            return handler(self, message)
        except QuizStopped:
            self.log.info(f"stopped in session {sid}")
        except QuizAbandoned:
            self.log.info(f"no answer, ending in session {sid}")
            self.speak_dialog("quiz_no_answer")
        finally:
            screen = self.__dict__.get("_screen")
            if screen is not None:
                screen.end()
            state["active"].discard(sid)
            state["requested"].discard(sid)
            state["local"].sid = None
            state["local"].message = None
            self.leave()
    return wrapper


def read_number(text, lang):
    """The last whole number in a spoken answer ('twenty six', 'the third',
    'nummer 3'), or None. The last one wins, so 'eight, no, nine' is 9."""
    if not text:
        return None
    try:
        mentions = tag_numbers(str(text), lang)
    except UnsupportedLanguageError:
        return None
    mentions = [m for m in mentions if Reason.ARTICLE not in m.reasons] or mentions
    for m in reversed(mentions):
        try:
            value = float(m.value)
        except (TypeError, ValueError):
            continue
        if value == int(value):
            return int(value)
    return None


class SciencePractice(Asking, ConversationalSkill):

    # ------------------------------------------------------------------
    # Stop support (session-scoped) - as in the other *-practice skills
    # ------------------------------------------------------------------

    def _stop_state(self):
        state = self.__dict__.get("_stop_state_data")
        if state is None:
            state = {"active": set(), "requested": set(), "local": threading.local()}
            self.__dict__["_stop_state_data"] = state
        return state

    def _raise_if_stopped(self):
        state = self._stop_state()
        sid = getattr(state["local"], "sid", None)
        if sid is not None and sid in state["requested"]:
            raise QuizStopped()

    def _ask(self, dialog="", data=None, num_retries=ASK_RETRIES, end_on_no_answer=True, **_):
        """Ask and wait for the answer through converse (asking.py), and end
        the quiz/lesson once stop was requested - before asking, and after
        the (then woken) wait.

        Listens at most num_retries more times for an answer, and when there
        is still none (or the user said "cancel"), ends the quiz via
        QuizAbandoned instead of asking the next question.
        end_on_no_answer=False is for prompts where silence means "go on"."""
        self._raise_if_stopped()
        message = getattr(self._stop_state()["local"], "message", None) or Message("")
        response = self.listen_for_answer(dialog=dialog, data=data, num_retries=num_retries, message=message)
        self._raise_if_stopped()
        if response:
            try:
                if self.voc_match(response, "cancel"):
                    response = None
            except Exception:  # no cancel words for this language
                pass
        if response is None and end_on_no_answer:
            raise QuizAbandoned()
        return response

    def can_stop(self, message) -> bool:
        return _session_id(message) in self._stop_state()["active"]

    def stop_session(self, session) -> bool:
        state = self._stop_state()
        if session.session_id in state["active"]:
            state["requested"].add(session.session_id)
            self.wake(session.session_id)   # a question waiting right now ends at once
            return True
        return False

    def initialize(self):
        # What was taught in this session: ("element", n), ("planet", i),
        # ("constant", id). Session-only, as in the sibling skills.
        self._taught = []

    # ------------------------------------------------------------------
    # The screen
    # ------------------------------------------------------------------

    @property
    def screen(self):
        return self.__dict__.get("_screen") or QuizScreen()

    def _start_screen(self, total=None):
        self._screen = QuizScreen(self, total)
        return self._screen

    def _show_fact(self, body):
        """A fact's picture, shown while it is said and a little after."""
        screen = self._start_screen()
        screen.show(body, dots=False)
        screen.end(RELEASE_AFTER)

    # ------------------------------------------------------------------
    # Words
    # ------------------------------------------------------------------

    def _dialog(self, name, data=None):
        """A dialog's text, rendered (to build a sentence from several)."""
        return self.resources.load_dialog_file(name, data or {})[0]

    def _list(self, items):
        """'a, b and c' in the current language."""
        items = [str(i) for i in items]
        if len(items) < 2:
            return "".join(items)
        return self._dialog("list_and", {"items": ", ".join(items[:-1]), "last": items[-1]})

    def _year(self, days):
        if days < 1000:
            return self._dialog("year_days", {"count": days})
        years = round(days / 365.25, 1)
        years = round(years) if years >= 20 else years
        return self._dialog("year_years", {"count": S.say_number(years, self.lang)})

    def _choices_data(self, options):
        return {f"choice_{letter.lower()}": option for letter, option in zip(LETTERS, options)}

    def _picked(self, response, spoken_options):
        """Which of A/B/C was picked: the letter (choice_a/b/c.voc), or the
        option itself said back. None when neither."""
        said = S.normalize(response)
        for i, option in enumerate(spoken_options):
            if S.normalize(option) and S.normalize(option) in said:
                return i
        for i, letter in enumerate(LETTERS):
            if len(said.split()) <= 3 and self.voc_match(response, f"choice_{letter.lower()}"):
                return i
        return None

    # ------------------------------------------------------------------
    # The questions: each asks, grades, shows and says whether it was right
    # ------------------------------------------------------------------

    def _right(self):
        self.speak_dialog("quiz_correct", wait=True)
        return True

    def _ask_question(self, q):
        kind = q["kind"]
        if q.get("topic"):
            return self._ask_topic(q)
        if kind.startswith("element"):
            return self._ask_element(q)
        if kind.startswith("planet"):
            return self._ask_planet(q)
        return self._ask_constant(q)

    def _ask_element(self, q):
        n, kind = q["element"], q["kind"]
        name = S.element_name(n, self.lang)
        symbol = S.ELEMENTS[n]["symbol"]
        if kind == "element_symbol":
            spoken = [S.spoken_symbol(o) for o in q["options"]]
            self.screen.question(P.element_symbol_picture(n, self.lang, q["options"]))
            response = self._ask(dialog="q_element_symbol", data={"element": name, **self._choices_data(spoken)})
            picked = self._picked(response, spoken)
            if picked is None:
                picked = next((i for i, o in enumerate(q["options"]) if S.resolve_symbol(response) == S.resolve_symbol(o)), None)
            ok = picked == q["correct"]
            self.screen.answered(P.element_symbol_picture(n, self.lang, q["options"], picked, q["correct"]), ok)
            if ok:
                return self._right()
            self.speak_dialog("wrong_symbol", {"element": name, "letter": LETTERS[q["correct"]],
                                               "symbol": S.spoken_symbol(symbol)}, wait=True)
            return False
        if kind == "element_by_symbol":
            self.screen.question(P.element_picture(n, self.lang, show_name=False, show_number=False))
            response = self._ask(dialog="q_element_by_symbol", data={"symbol": S.spoken_symbol(symbol)})
            ok = S.resolve_element(response, self.lang) == n
            self.screen.answered(P.element_picture(n, self.lang), ok)
            if ok:
                return self._right()
            self.speak_dialog("wrong_element", {"element": name}, wait=True)
            return False
        # element_number
        self.screen.question(P.element_picture(n, self.lang, show_number=False))
        response = self._ask(dialog="q_element_number", data={"element": name})
        ok = read_number(response, self.lang) == n
        self.screen.answered(P.element_picture(n, self.lang), ok)
        if ok:
            return self._right()
        self.speak_dialog("wrong_number", {"element": name, "number": n}, wait=True)
        return False

    def _ask_planet(self, q):
        kind, i = q["kind"], q["planet"]
        self.screen.question(P.planet_question_picture(q, self.lang))
        if kind == "planet_at_position":
            response = self._ask(dialog="q_planet_at_position", data={"position": i + 1})
            ok = S.resolve_planet(response, self.lang) == i
        elif kind == "planet_position":
            response = self._ask(dialog="q_planet_position", data={"planet": S.planet_name(i, self.lang)})
            ok = read_number(response, self.lang) == i + 1
        else:
            a, b = q["pair"]
            dialog = "q_planet_bigger" if kind == "planet_bigger" else "q_planet_closer"
            response = self._ask(dialog=dialog, data={"a": S.planet_name(a, self.lang),
                                                      "b": S.planet_name(b, self.lang)})
            ok = S.resolve_planet(response, self.lang) == q["answer"]
        self.screen.answered(P.planet_question_picture(q, self.lang, answered=True), ok)
        if ok:
            return self._right()
        if kind == "planet_position":
            self.speak_dialog("wrong_planet_position", {"planet": S.planet_name(i, self.lang),
                                                        "position": i + 1}, wait=True)
        else:
            self.speak_dialog("wrong_planet", {"planet": S.planet_name(q["answer"], self.lang)}, wait=True)
        return False

    def _ask_constant(self, q):
        cid = q["constant"]
        spoken = [S.say_value(v, self.lang) for v in q["options"]]
        self.screen.question(P.constant_picture(cid, self.lang, q["options"]))
        response = self._ask(dialog="q_constant", data={"name": S.constant_name(cid, self.lang),
                                                        **self._choices_data(spoken)})
        picked = self._picked(response, spoken)
        ok = picked == q["correct"]
        self.screen.answered(P.constant_picture(cid, self.lang, q["options"], picked, q["correct"]), ok)
        if ok:
            return self._right()
        self.speak_dialog("wrong_constant", {"letter": LETTERS[q["correct"]],
                                             "value": spoken[q["correct"]]}, wait=True)
        return False

    def _ask_topic(self, q):
        """A question from topics.py: an A/B/C fact, float or sink, or a sum."""
        kind, values = q["kind"], q.get("values", {})
        if kind == "fact":
            self.screen.question(P.fact_picture(q["text"], q["options"]))
            response = self._ask(dialog="ask_choices", data={"question": q["text"], **self._choices_data(q["options"])})
            picked = self._picked(response, q["options"])
            ok = picked == q["correct"]
            self.screen.answered(P.fact_picture(q["text"], q["options"], picked, q["correct"]), ok)
            if ok:
                return self._right()
            self.speak_dialog("wrong_constant", {"letter": LETTERS[q["correct"]],
                                                 "value": q["options"][q["correct"]]}, wait=True)
            return False
        if kind == "float":
            name = self._material_name(values)
            self.screen.question(P.float_picture(name, values["rho"], self.lang))
            response = self._ask(dialog="q_float", data={"what": name})
            floats = self.voc_match(response, "floats")
            sinks = self.voc_match(response, "sinks")
            said = True if floats and not sinks else (False if sinks and not floats else None)
            ok = said == q["answer"]
            self.screen.answered(P.float_picture(name, values["rho"], self.lang, True, ok), ok)
            if ok:
                return self._right()
            self.speak_dialog("wrong_floats" if q["answer"] else "wrong_sinks", {"what": name}, wait=True)
            return False
        data = dict(values)
        if kind in ("protons", "electrons"):
            n = values["n"]
            data = {"element": S.element_name(n, self.lang)}
            self.screen.question(P.atom_picture(n, self.lang, kind))
        else:
            self.screen.question(P.formula_picture(kind, values))
        response = self._ask(dialog=f"q_{kind}", data=data)
        ok = read_number(response, self.lang) == q["answer"]
        if kind in ("protons", "electrons"):
            self.screen.answered(P.atom_picture(values["n"], self.lang), ok)
        else:
            self.screen.answered(P.formula_picture(kind, values, q["answer"], ok), ok)
        if ok:
            return self._right()
        self.speak_dialog("wrong_worked", {"answer": self._dialog(f"a_{kind}", {"answer": q["answer"]})}, wait=True)
        return False

    def _material_name(self, values):
        if values["what"] == "element":
            return S.element_name(values["key"], self.lang)
        return TP.MATERIALS[values["key"]]["names"][S.lang_key(self.lang)]

    def _run_quiz(self, questions):
        self._start_screen(len(questions))
        correct = sum(1 for q in questions if self._ask_question(q))
        self.screen.finish(correct, len(questions))
        self.speak_dialog("quiz_finished", {"correct": correct, "total": len(questions)})

    @intent_handler("quiz_elements.intent")
    @stoppable
    def handle_quiz_elements(self, message):
        self._run_quiz(S.unique_questions(S.element_question, NUM_QUIZ_QUESTIONS, "element"))

    @intent_handler("quiz_planets.intent")
    @stoppable
    def handle_quiz_planets(self, message):
        self._run_quiz(S.unique_questions(S.planet_question, NUM_QUIZ_QUESTIONS, "planet"))

    @intent_handler("quiz_constants.intent")
    @stoppable
    def handle_quiz_constants(self, message):
        self._run_quiz(S.unique_questions(S.constant_question, NUM_QUIZ_QUESTIONS, "constant"))

    @intent_handler("quiz_science.intent")
    @stoppable
    def handle_quiz_science(self, message):
        """A bit of everything: two from the periodic table, the planets and
        the constants, three from different explained topics."""
        questions = S.mixed_questions(2)
        for topic in random.sample(TP.TOPICS, NUM_QUIZ_QUESTIONS - 2):
            questions += TP.topic_questions(topic, 1, self.lang)
        random.shuffle(questions)
        self._run_quiz(questions)

    def _quiz_topic(self, topic):
        self._run_quiz(TP.topic_questions(topic, NUM_QUIZ_QUESTIONS, self.lang))

    @intent_handler("quiz_atoms.intent")
    @stoppable
    def handle_quiz_atoms(self, message):
        self._quiz_topic("atoms")

    @intent_handler("quiz_electricity.intent")
    @stoppable
    def handle_quiz_electricity(self, message):
        self._quiz_topic("electricity")

    @intent_handler("quiz_density.intent")
    @stoppable
    def handle_quiz_density(self, message):
        self._quiz_topic("density")

    @intent_handler("quiz_waves.intent")
    @stoppable
    def handle_quiz_waves(self, message):
        self._quiz_topic("waves")

    @intent_handler("quiz_motion.intent")
    @stoppable
    def handle_quiz_motion(self, message):
        self._quiz_topic("motion")

    @intent_handler("quiz_energy.intent")
    @stoppable
    def handle_quiz_energy(self, message):
        self._quiz_topic("energy")

    @intent_handler("quiz_heat.intent")
    @stoppable
    def handle_quiz_heat(self, message):
        self._quiz_topic("heat")

    # ------------------------------------------------------------------
    # Teach-then-practice
    # ------------------------------------------------------------------

    def _teach(self, items, intro=None):
        """Says and shows each item in turn, offering "repeat" before the
        next, and remembers exactly what was taught for the quiz after.
        `items` is [(("element", n), sentence, picture), ...]."""
        self._taught = []
        self._start_screen()
        if intro:
            self.speak(intro, wait=True)
        for idx, (key, sentence, picture) in enumerate(items):
            self.screen.show(picture, dots=False)
            self.speak(sentence, wait=True)
            self._taught.append(key)
            if idx == len(items) - 1:
                break
            response = self._ask(dialog="continue_teaching_prompt", end_on_no_answer=False)
            if response and self.voc_match(response, "repeat"):
                self.speak(sentence, wait=True)
        self.speak_dialog("teaching_finished", {"count": len(self._taught)}, wait=True)

    def _element_sentence(self, n):
        e = S.ELEMENTS[n]
        return self._dialog("teach_element", {"element": S.element_name(n, self.lang),
                                              "symbol": S.spoken_symbol(e["symbol"]), "number": n})

    def _planet_sentence(self, i):
        p = S.PLANETS[i]
        distance = round(p["distance_mkm"])
        return self._dialog("teach_planet", {
            "planet": S.planet_name(i, self.lang), "position": i + 1,
            "diameter": p["diameter_km"], "distance": distance, "year": self._year(p["year_days"])})

    def _constant_sentence(self, cid):
        value = S.CONSTANTS[cid]["teach"]
        dialog = "teach_constant_about" if value.get("about") else "teach_constant"
        return self._dialog(dialog, {"name": S.constant_name(cid, self.lang),
                                     "value": S.say_value(value, self.lang)})

    def _group(self, text):
        for group in S.GROUPS:
            if group != "first_ten" and text and self.voc_match(text, f"group_{group}"):
                return group
        return "first_ten"

    @intent_handler("teach_elements.intent")
    @stoppable
    def handle_teach_elements(self, message):
        group = self._group(message.data.get("group") or message.data.get("utterance", ""))
        numbers = S.GROUPS[group]
        items = [(("element", n), self._element_sentence(n),
                  P.element_picture(n, self.lang)) for n in numbers]
        self._teach(items, self._dialog("teach_elements_intro", {"group": self._dialog(f"group_{group}"),
                                                                 "count": len(numbers)}))

    @intent_handler("teach_planets.intent")
    @stoppable
    def handle_teach_planets(self, message):
        items = [(("planet", i), self._planet_sentence(i),
                  P.planet_teach_picture(i, self.lang, i + 1, len(S.PLANETS))) for i in range(len(S.PLANETS))]
        self._teach(items, self._dialog("teach_planets_intro"))

    @intent_handler("teach_constants.intent")
    @stoppable
    def handle_teach_constants(self, message):
        ids = random.sample(list(S.CONSTANTS), TEACH_MAX_CONSTANTS)
        items = [(("constant", c), self._constant_sentence(c),
                  P.constant_picture(c, self.lang, value_shown=True)) for c in ids]
        self._teach(items, self._dialog("teach_constants_intro", {"count": len(ids)}))

    def _teach_topic(self, topic):
        """The topic's story, sentence by sentence, with its picture; then
        "repeat" to hear it all again. Remembered for the quiz after."""
        self._taught = []
        screen = self._start_screen()
        screen.show(P.topic_picture(topic, self.lang), dots=False)
        story = self.resources.load_dialog_file(f"topic_{topic}", {})
        while True:
            for sentence in story:
                self._raise_if_stopped()
                self.speak(sentence, wait=True)
            response = self._ask(dialog="repeat_topic_prompt", end_on_no_answer=False)
            if not (response and self.voc_match(response, "repeat")):
                break
        self._taught = [("topic", topic)]
        self.speak_dialog("topic_finished", wait=True)

    @intent_handler("teach_atoms.intent")
    @stoppable
    def handle_teach_atoms(self, message):
        self._teach_topic("atoms")

    @intent_handler("teach_electricity.intent")
    @stoppable
    def handle_teach_electricity(self, message):
        self._teach_topic("electricity")

    @intent_handler("teach_density.intent")
    @stoppable
    def handle_teach_density(self, message):
        self._teach_topic("density")

    @intent_handler("teach_waves.intent")
    @stoppable
    def handle_teach_waves(self, message):
        self._teach_topic("waves")

    @intent_handler("teach_motion.intent")
    @stoppable
    def handle_teach_motion(self, message):
        self._teach_topic("motion")

    @intent_handler("teach_energy.intent")
    @stoppable
    def handle_teach_energy(self, message):
        self._teach_topic("energy")

    @intent_handler("teach_heat.intent")
    @stoppable
    def handle_teach_heat(self, message):
        self._teach_topic("heat")

    @intent_handler("quiz_taught.intent")
    @stoppable
    def handle_quiz_taught(self, message):
        """A question about each thing taught - and only those."""
        if not self._taught:
            self.speak_dialog("nothing_taught_yet")
            return
        questions = []
        for what, key in self._taught:
            if what == "element":
                questions.append(S.element_question(key))
            elif what == "planet":
                questions.append(S.planet_question(key, random.choice(["planet_at_position", "planet_position"])))
            elif what == "topic":
                questions += TP.topic_questions(key, NUM_QUIZ_QUESTIONS, self.lang)
            else:
                questions.append(S.constant_question(key))
        self._run_quiz(questions)

    # ------------------------------------------------------------------
    # Facts
    # ------------------------------------------------------------------

    def _say_element(self, n):
        e = S.ELEMENTS[n]
        self._show_fact(P.element_picture(n, self.lang))
        self.speak_dialog("element_info", {"element": S.element_name(n, self.lang),
                                           "symbol": S.spoken_symbol(e["symbol"]), "number": n})

    @intent_handler("element_info.intent")
    def handle_element_info(self, message):
        said = message.data.get("element") or ""
        n = S.resolve_element(said, self.lang)
        if n is None:
            self.speak_dialog("element_not_understood", {"element": said})
            return
        self._say_element(n)

    @intent_handler("element_by_number.intent")
    def handle_element_by_number(self, message):
        number = read_number(message.data.get("number"), self.lang)
        if number is None or number not in S.ELEMENTS:
            self.speak_dialog("no_such_element_number", {"number": message.data.get("number") or ""})
            return
        self._say_element(number)

    @intent_handler("element_by_symbol.intent")
    def handle_element_by_symbol(self, message):
        said = message.data.get("symbol") or ""
        n = S.resolve_symbol(said)
        if n is None:
            self.speak_dialog("symbol_not_understood", {"symbol": said})
            return
        self._say_element(n)

    @intent_handler("planets_in_order.intent")
    def handle_planets_in_order(self, message):
        names = [S.planet_name(i, self.lang) for i in range(len(S.PLANETS))]
        self._show_fact(P.planet_numbers() + P.solar_system(range(len(S.PLANETS)), False, self.lang))
        self.speak_dialog("planets_in_order", {"planets": self._list(names)})

    @intent_handler("planet_at_position.intent")
    def handle_planet_at_position(self, message):
        number = read_number(message.data.get("number"), self.lang)
        if number is None or not 1 <= number <= len(S.PLANETS):
            self.speak_dialog("no_such_planet")
            return
        i = number - 1
        self._show_fact(P.planet_numbers() + P.solar_system((i,), True, self.lang))
        self.speak_dialog("planet_at_position", {"planet": S.planet_name(i, self.lang), "position": number})

    @intent_handler("constant_value.intent")
    def handle_constant_value(self, message):
        cid = (S.resolve_constant(message.data.get("constant") or "", self.lang)
               or S.resolve_constant(message.data.get("utterance") or "", self.lang))
        if cid is None:
            self.speak_dialog("constant_not_understood")
            return
        self._show_fact(P.constant_picture(cid, self.lang, value_shown=True))
        self.speak(self._constant_sentence(cid))
