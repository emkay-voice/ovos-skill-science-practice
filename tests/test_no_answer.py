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
"""A question nobody answers ends the quiz: listen_for_answer() is bounded and
None ends it instead of asking the next question."""
from unittest.mock import MagicMock

import ovos_skill_science_practice as skill_module
from conftest import msg, said


def test_no_answer_ends_the_quiz(skill):
    skill.listen_for_answer = MagicMock(return_value=None)
    skill.handle_quiz_science(msg())
    assert skill.listen_for_answer.call_count == 1
    assert said(skill).count("quiz_no_answer") == 1
    assert "quiz_finished" not in said(skill)
    assert skill.listen_for_answer.call_args[1]["num_retries"] == skill_module.ASK_RETRIES >= 1
    assert not skill.can_stop(msg())
