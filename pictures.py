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



# ----------------------------------------------------------------------
# The explained topics (topics.py)
# ----------------------------------------------------------------------

# kind: (what is given, what is asked) as (symbol, unit) for the screen
FORMULA_PARTS = {
    "ohm_u": ([("R", "r", "Ω"), ("I", "i", "A")], ("U", "V")),
    "ohm_i": ([("U", "u", "V"), ("R", "r", "Ω")], ("I", "A")),
    "ohm_r": ([("U", "u", "V"), ("I", "i", "A")], ("R", "Ω")),
    "power": ([("U", "u", "V"), ("I", "i", "A")], ("P", "W")),
    "density": ([("m", "m", "g"), ("V", "v", "cm³")], ("ρ", "g/cm³")),
    "speed": ([("s", "s", "km"), ("t", "t", "h")], ("v", "km/h")),
    "distance": ([("v", "v", "km/h"), ("t", "t", "h")], ("s", "km")),
    "weight": ([("m", "m", "kg"), ("g", None, "≈ 10 N/kg")], ("F", "N")),
    "wavelength": ([("v", None, "340 m/s"), ("f", "f", "Hz")], ("λ", "m")),
    "thunder": ([("v", None, "340 m/s"), ("t", "t", "s")], ("s", "m")),
    "kwh": ([("P", "p", "W"), ("t", "t", "h")], ("E", "kWh")),
    "kelvin": ([("°C", "c", "")], ("K", "")),
    "celsius": ([("K", "k", "")], ("°C", "")),
}


def formula_picture(kind, values, answer=None, ok=None):
    """The formula big, the given values under it, and the asked one as a
    question mark - or, once answered, its value."""
    from .topics import FORMULAS
    given, (symbol, unit) = FORMULA_PARTS[kind]
    body = text(200, 104, FORMULAS[kind], 46, BLUE, weight="bold")
    y = 176
    for sym, key, u in given:
        shown = f"{sym} = {values[key]} {u}" if key else f"{sym} {u}" if u.startswith("≈") else f"{sym} = {u}"
        body += text(200, y, shown, 28, WHITE)
        y += 44
    result = "?" if answer is None else f"{answer} {unit}"
    return body + text(200, y + 30, f"{symbol} = {result}", 34, GREEN if ok else (BLUE if answer is None else WHITE),
                       weight="bold")


def atom_picture(n, lang, count=None):
    """An atom drawn the school way: the nucleus with its protons, the
    electrons on their shells. `count` ("protons" or "electrons") hides that
    number behind a question mark; None shows both."""
    from .topics import ATOM_MAX, shells
    cx, cy = 200, 214
    body = text(200, 62, science.element_display_name(n, lang), 26, BLUE, weight="bold")
    body += f'<circle cx="{cx}" cy="{cy}" r="30" fill="#e0675a"/>'
    body += text(cx, cy + 8, "?" if count == "protons" else f"{n}+", 22, WHITE, weight="bold")
    if n <= ATOM_MAX:
        for k, electrons in enumerate(shells(n)):
            r = 46 + k * 32
            body += f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{GREY}" stroke-width="2"/>'
            for e in range(electrons):
                a = 2 * math.pi * e / electrons - math.pi / 2 + k * 0.4
                body += (f'<circle cx="{cx + r * math.cos(a):.1f}" cy="{cy + r * math.sin(a):.1f}" r="7" '
                         f'fill="{"#666" if count == "electrons" else "#22a7f0"}"/>')
    protons = "?" if count == "protons" else n
    electrons = "?" if count == "electrons" else n
    return body + text(200, 390, f"p⁺ {protons}    e⁻ {electrons}", 22, WHITE)


def float_picture(name, rho, lang, answered=False, ok=None):
    """A tank of water and a block of the stuff: before the answer at the
    surface, after it floating or on the bottom, with its density."""
    body = text(200, 66, name[:1].upper() + name[1:], 28, BLUE, weight="bold")
    body += ('<rect x="60" y="140" width="280" height="220" rx="10" fill="#1d4f7a" fill-opacity="0.6" '
             'stroke="#6f6f6f" stroke-width="3"/>')
    body += '<path d="M60 160 Q 95 150 130 160 T 200 160 T 270 160 T 340 160" stroke="#8fd3e0" stroke-width="3"/>'
    if not answered:
        y, label = 92, "?"
    elif rho < 1:
        y, label = 130, None
    else:
        y, label = 300, None
    body += f'<rect x="170" y="{y}" width="60" height="50" rx="6" fill="#d8a66d" stroke="#fff" stroke-width="2"/>'
    if label:
        body += text(200, y + 36, label, 30, "#000", weight="bold")
    if answered:
        body += text(200, 392, f"ρ = {science.say_number(rho, lang)} g/cm³", 22, GREEN if ok else WHITE)
    return body


def fact_picture(question, options, picked=None, correct=None):
    """A fact question: the question and the options A/B/C."""
    return text_block(200, 70, question, 22, 32, WHITE, max_lines=5) + choices(
        options, top=200, picked=picked, correct=correct, size=21)


def wave_picture():
    """A wave with its wavelength marked."""
    pts = " ".join(f"{20 + x:.1f},{200 - 60 * math.sin(x / 360 * 4 * math.pi):.1f}" for x in range(0, 361, 6))
    body = f'<polyline points="{pts}" stroke="{BLUE}" stroke-width="5"/>'
    body += f'<path d="M110 290 L290 290" stroke="{WHITE}" stroke-width="2"/>'
    body += f'<path d="M110 280 L110 300 M290 280 L290 300" stroke="{WHITE}" stroke-width="2"/>'
    body += text(200, 330, "λ", 34, WHITE, weight="bold")
    return body + text(200, 90, "v = f · λ", 40, BLUE, weight="bold")


def magnet_picture():
    """A bar magnet, N red and S blue, and Ohm's law."""
    body = text(200, 100, "U = R · I", 46, BLUE, weight="bold")
    body += text(200, 150, "P = U · I", 34, WHITE)
    body += '<rect x="90" y="220" width="110" height="70" fill="#e0675a"/><rect x="200" y="220" width="110" height="70" fill="#4f9de0"/>'
    body += text(145, 268, "N", 40, WHITE, weight="bold") + text(255, 268, "S", 40, WHITE, weight="bold")
    return body


def topic_picture(topic, lang):
    """What is shown while a topic is taught."""
    if topic == "atoms":
        return atom_picture(6, lang)
    if topic == "electricity":
        return magnet_picture()
    if topic == "density":
        return text(200, 100, "ρ = m / V", 46, BLUE, weight="bold") + (
            '<rect x="60" y="160" width="280" height="200" rx="10" fill="#1d4f7a" fill-opacity="0.6" stroke="#6f6f6f" stroke-width="3"/>'
            '<rect x="100" y="150" width="60" height="40" rx="6" fill="#dff3ff"/>'
            '<rect x="240" y="310" width="60" height="40" rx="6" fill="#8aa1b1"/>')  # ice floats, stone sinks
    if topic == "waves":
        return wave_picture()
    if topic == "energy":
        return (text(200, 110, "E = P · t", 46, BLUE, weight="bold") + text(200, 180, "1 kWh = 1000 W · 1 h", 28, WHITE)
                + '<path d="M200 220 L170 290 L196 290 L180 350 L236 270 L208 270 L226 220 Z" fill="#f6c343"/>')
    if topic == "heat":
        return thermometer_picture()
    return (text(200, 120, "v = s / t", 46, BLUE, weight="bold") +
            text(200, 210, "F = m · a", 46, WHITE, weight="bold") + text(200, 290, "F = m · g", 34, GREY))


def thermometer_picture():
    """A thermometer with the three states of water beside it."""
    body = text(200, 80, "K = °C + 273", 40, BLUE, weight="bold")
    body += '<rect x="80" y="110" width="30" height="230" rx="15" stroke="#fff" stroke-width="3"/>'
    body += '<circle cx="95" cy="350" r="26" fill="#e0675a"/><rect x="88" y="220" width="14" height="130" fill="#e0675a"/>'
    for y, label, colour in ((150, "100 °C", "#dff3ff"), (330, "0 °C", "#8fd3e0")):
        body += f'<path d="M115 {y} L135 {y}" stroke="#fff" stroke-width="3"/>' + text(145, y + 8, label, 22, WHITE, "start")
    body += '<rect x="250" y="300" width="50" height="40" rx="6" fill="#dff3ff"/>'          # ice
    body += '<path d="M240 250 Q 275 235 310 250 L310 270 L240 270 Z" fill="#4f9de0"/>'   # water
    body += ''.join(f'<circle cx="{x}" cy="{y}" r="9" fill="#8aa1b1" fill-opacity="0.7"/>'
                    for x, y in ((255, 170), (285, 150), (300, 185), (270, 200)))       # steam
    return body
