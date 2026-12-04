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

"""The science pictures, drawn as SVG on the 400 x 400 screen screen.py
shows: the periodic table with one element lit, an element's card, the solar
system with a planet lit, and a constant's card. Each function returns the
inside of the picture; screen.py adds the frame, the dots and the verdict.
"""
import math

from . import science
from .screen import choices, text, text_block, esc, BLUE, WHITE, GREY, GREEN, FONT

CATEGORY_COLOUR = {
    "alkali": "#e0675a", "alkaline": "#f0a64e", "transition": "#5b8def",
    "post_transition": "#8aa1b1", "metalloid": "#3fb7a0", "nonmetal": "#7ee0a0",
    "halogen": "#c58ef0", "noble": "#22a7f0", "lanthanide": "#e07bb5",
    "actinide": "#b0708f",
}


def periodic_table(lit=(), x0=20, y0=44, cell=20, show_symbols=True):
    """The whole table, small, every element in its category's colour; the
    `lit` elements white and a little bigger."""
    out = ""
    for n in range(1, 119):
        row, col = science.table_position(n)
        y = y0 + (row - 1) * cell + (cell * 0.4 if row > 7 else 0)
        x = x0 + (col - 1) * cell
        colour = CATEGORY_COLOUR.get(science.CATEGORY.get(n), GREY)
        if n in lit:
            out += (f'<rect x="{x - 2:.1f}" y="{y - 2:.1f}" width="{cell + 2:.1f}" height="{cell + 2:.1f}" '
                    f'rx="3" fill="#fff"/>')
        else:
            out += (f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell - 2:.1f}" height="{cell - 2:.1f}" '
                    f'rx="2" fill="{colour}" fill-opacity="0.45"/>')
            if show_symbols:
                out += (f'<text x="{x + (cell - 2) / 2:.1f}" y="{y + cell * 0.62:.1f}" fill="#fff" '
                        f'fill-opacity="0.8" font-size="{cell * 0.42:.1f}" font-family="{FONT}" '
                        f'text-anchor="middle">{esc(science.ELEMENTS[n]["symbol"])}</text>')
    for n in lit:
        row, col = science.table_position(n)
        y = y0 + (row - 1) * cell + (cell * 0.4 if row > 7 else 0)
        x = x0 + (col - 1) * cell
        out += (f'<text x="{x + (cell - 2) / 2:.1f}" y="{y + cell * 0.66:.1f}" fill="#000" '
                f'font-size="{cell * 0.5:.1f}" font-weight="bold" font-family="{FONT}" '
                f'text-anchor="middle">{esc(science.ELEMENTS[n]["symbol"])}</text>')
    return out


def element_card(n, lang, show_symbol=True, show_name=True, show_number=True, y=318):
    """A big square like the element's box in a classroom table: atomic
    number, symbol, name. What isn't shown is a question mark."""
    colour = CATEGORY_COLOUR.get(science.CATEGORY.get(n), GREY)
    e = science.ELEMENTS[n]
    out = (f'<rect x="130" y="{y - 70}" width="140" height="140" rx="14" fill="{colour}" '
           f'fill-opacity="0.25" stroke="{colour}" stroke-width="3"/>')
    out += text(144, y - 44, e["number"] if show_number else "?", 20, WHITE, "start", "bold")
    out += text(200, y + 18, e["symbol"] if show_symbol else "?", 58, WHITE, weight="bold")
    out += text(200, y + 56, science.element_display_name(n, lang) if show_name else "?", 18, WHITE)
    return out


def element_picture(n, lang, show_symbol=True, show_name=True, show_number=True):
    """The table with the element lit (unlit while its place would give the
    answer away) and its card under it."""
    lit = (n,) if (show_symbol and show_number) else ()
    return periodic_table(lit, show_symbols=show_symbol or show_number) + element_card(
        n, lang, show_symbol, show_name, show_number)


def element_symbol_picture(n, lang, options, picked=None, correct=None):
    """Which is the symbol? The name big, the three symbols as A/B/C."""
    body = text(200, 110, science.element_display_name(n, lang), 40, BLUE, weight="bold")
    if correct is not None:
        body += text(200, 160, science.ELEMENTS[n]["number"], 26, GREY)
    return body + choices(options, top=190, picked=picked, correct=correct, size=34)


def _planet_radius(i):
    """Drawn size: true order, squeezed so Mercury can be seen next to Jupiter."""
    return 4 + 22 * math.sqrt(science.PLANETS[i]["diameter_km"] / 142984)


PLANET_COLOUR = ["#b5a89a", "#e8c77a", "#4f9de0", "#d9673f",
                 "#d8a66d", "#e3cf8f", "#8fd3e0", "#4a6fe0"]


def solar_system(lit=(), names=None, lang="en-US", y=200, ask=None):
    """The Sun on the left and the eight planets in a row, each its size
    (squeezed); the `lit` ones ringed, with their name under them when
    `names` is true. `ask` puts a question mark under that planet instead."""
    out = (f'<circle cx="-60" cy="{y}" r="110" fill="#f6c343"/>'
           f'<circle cx="-60" cy="{y}" r="122" fill="#f6c343" fill-opacity="0.18"/>')
    xs = [74, 106, 142, 178, 228, 288, 340, 380]
    for i, x in enumerate(xs):
        r = _planet_radius(i)
        out += f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{PLANET_COLOUR[i]}"/>'
        if i == 5:  # Saturn's rings
            out += (f'<ellipse cx="{x}" cy="{y}" rx="{r * 1.9:.1f}" ry="{r * 0.45:.1f}" '
                    f'stroke="#e3cf8f" stroke-width="3" fill="none" transform="rotate(-18 {x} {y})"/>')
        if i in lit:
            out += f'<circle cx="{x}" cy="{y}" r="{r + 7:.1f}" stroke="{WHITE}" stroke-width="3"/>'
            if names:
                out += text(x, y + max(r, 10) + 40, science.planet_name(i, lang), 22, WHITE, weight="bold",
                            anchor="end" if x > 330 else ("start" if x < 90 else "middle"))
        if ask == i:
            out += text(x, y + max(r, 10) + 42, "?", 34, BLUE, weight="bold")
    return out


def planet_numbers(y=150):
    """1 to 8 over the planets."""
    xs = [74, 106, 142, 178, 228, 288, 340, 380]
    return "".join(text(x, y, i + 1, 16, GREY) for i, x in enumerate(xs))


def planet_question_picture(q, lang, answered=False):
    kind = q["kind"]
    if kind == "planet_at_position":
        body = planet_numbers()
        if answered:
            return body + solar_system((q["planet"],), True, lang)
        return body + solar_system((q["planet"],), False, lang, ask=q["planet"])
    if kind == "planet_position":
        body = text(200, 90, science.planet_name(q["planet"], lang), 34, BLUE, weight="bold")
        if answered:
            body += planet_numbers()
        return body + solar_system((q["planet"],), answered, lang)
    # which of two
    a, b = q["pair"]
    body = text(200, 90, f'{science.planet_name(a, lang)} · {science.planet_name(b, lang)}', 28, BLUE,
                weight="bold")
    return body + solar_system((a, b), True, lang) if answered else body + solar_system((a, b), False, lang)


def planet_teach_picture(i, lang, number=None, total=None):
    """A planet while it is taught: its place among the others, its name and
    its numbers."""
    p = science.PLANETS[i]
    body = planet_numbers(110) + solar_system((i,), True, lang, y=160)
    lines = [f'⌀ {science.show_value({"n": p["diameter_km"], "unit": "km"}, lang)}',
             f'☉ {science.show_value({"n": p["distance_mkm"], "unit": "million_km"}, lang)}']
    body += "".join(text(200, 300 + k * 36, s, 24, WHITE) for k, s in enumerate(lines))
    if number and total and total > 1:
        body += text(384, 60, f"{number}/{total}", 20, "#888", "end")
    return body


def constant_picture(cid, lang, options=None, picked=None, correct=None, value_shown=False):
    """The constant's symbol and name; with `options` the three values as
    A/B/C, else (when taught) its value."""
    body = text(200, 104, science.CONSTANTS[cid]["symbol"], 54, BLUE, weight="bold")
    body += text_block(200, 148, science.constant_title(cid, lang), 22, 30, WHITE, max_lines=2)
    if options is not None:
        shown = [science.show_value(v, lang) for v in options]
        return body + choices(shown, top=200, picked=picked, correct=correct, size=22)
    if value_shown:
        value = science.CONSTANTS[cid]["teach"]
        prefix = "≈ " if value.get("about") else ""
        body += text_block(200, 270, prefix + science.show_value(value, lang), 30, 22, GREEN, max_lines=2)
    return body


def list_screen(title, lines):
    """A title and a short list (the planets in order, a taught group)."""
    body = text(200, 70, title, 26, BLUE, weight="bold")
    size = 22 if len(lines) <= 8 else 18
    gap = min(34, 300 / max(len(lines), 1))
    return body + "".join(text(200, 112 + k * gap, s, size, WHITE) for k, s in enumerate(lines))

