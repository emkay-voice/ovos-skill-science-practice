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

"""Writes docs/screens.svg: what the skill looks like on a screen, for the
README. Needs the skill installed (pip install -e .).

    python tools/screens.py [lang]
"""
import sys
from pathlib import Path

from ovos_skill_science_practice import pictures as P
from ovos_skill_science_practice import screen as S

ROOT = Path(__file__).resolve().parents[1]


def screens(lang):
    symbol_q = {"options": ["Ag", "Au", "Al"]}
    planet_q = {"kind": "planet_bigger", "planet": 2, "pair": [2, 5], "answer": 5}
    light = [{"n": 30000, "unit": "km_s"}, {"n": 300000, "unit": "km_s"}, {"n": 3000000, "unit": "km_s"}]
    return [
        S.progress([True], 5) + P.element_picture(26, lang, show_number=False),
        S.progress([True, True], 5) + P.element_symbol_picture(79, lang, symbol_q["options"], 1, 1) + S.verdict(True),
        S.progress([True, True, False], 5) + P.planet_question_picture(planet_q, lang, True) + S.verdict(True),
        P.planet_teach_picture(5, lang, 6, 8),
        S.progress([True, False], 5) + P.constant_picture("light", lang, light),
        P.constant_picture("G", lang, value_shown=True),
    ]


def main():
    lang = sys.argv[1] if len(sys.argv) > 1 else "en-US"
    size, gap = 260, 16
    bodies = screens(lang)
    cells = "".join(
        f'<svg x="{i * (size + gap)}" y="0" width="{size}" height="{size}" viewBox="0 0 400 400">'
        f'<rect width="400" height="400" rx="28" fill="#000" stroke="#333" stroke-width="4"/>{b}</svg>'
        for i, b in enumerate(bodies))
    width = len(bodies) * (size + gap) - gap
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'viewBox="0 0 {width} {size}" fill="none" '
           f'stroke-linecap="round" stroke-linejoin="round">{cells}</svg>\n')
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "screens.svg").write_text(out, encoding="utf-8")
    print("docs/screens.svg:", len(bodies), "screens,", len(out) // 1024, "kB")


if __name__ == "__main__":
    main()
