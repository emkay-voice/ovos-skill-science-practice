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
"""Stop support: a quiz ends when stop is requested for its session,
instead of asking the next question until ovos-core times it out."""
from unittest.mock import MagicMock

from ovos_bus_client.message import Message
from ovos_bus_client.session import Session


def _msg(session_id, **data):
    return Message("test", data, {"session": Session(session_id).serialize()})


def test_stop_ends_the_quiz_in_that_session(skill):
    asked = []

    def answer(*args, **kwargs):
        asked.append(args)
        if len(asked) == 2:
            assert skill.can_stop(_msg("s1"))
            assert not skill.can_stop(_msg("other"))
            assert skill.stop_session(Session("s1")) is True
            return None
        return "gold"

    skill.get_response = MagicMock(side_effect=answer)
    skill.handle_quiz_elements(_msg("s1"))
    assert len(asked) == 2
    said = [c[0][0] for c in skill.speak_dialog.call_args_list]
    assert "quiz_finished" not in said and "quiz_no_answer" not in said
    assert not skill.can_stop(_msg("s1"))
    aborts = [c[0][0] for c in skill.bus.emit.call_args_list
              if c[0][0].msg_type == "mycroft.skills.abort_question"]
    assert len(aborts) == 1 and aborts[0].context["session"]["session_id"] == "s1"


def test_stop_during_teaching(skill):
    def answer(*args, **kwargs):
        skill.stop_session(Session("s1"))
        return None

    skill.get_response = MagicMock(side_effect=answer)
    skill.handle_teach_planets(_msg("s1"))
    assert skill.get_response.call_count == 1
    assert len(skill._taught) == 1
    assert "teaching_finished" not in [c[0][0] for c in skill.speak_dialog.call_args_list]


def test_nothing_to_stop_when_idle(skill):
    assert not skill.can_stop(_msg("s1"))
    assert skill.stop_session(Session("s1")) is False
