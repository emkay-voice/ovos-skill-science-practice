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

"""The topics that are explained rather than looked up: atoms, electricity
and magnetism, density, sound and light, motion and force, energy, and
temperature and states of matter.

Each topic is taught as a short story (topic_<name>.dialog, one sentence per
line, said in order) and quizzed with questions of two sorts:

- worked out: small sums with the topic's formula and friendly numbers -
  Ohm's law, density, speed, the distance to a thunderstorm - always with a
  whole-number answer, so it can be said and graded;
- facts: A/B/C questions written for the skill in every language
  (data/facts.json), like which particle is negative.

Plain functions, no OVOS - like science.py.
"""
import json
import random
from pathlib import Path

from . import science as S

DATA = Path(__file__).resolve().parent / "data"
FACTS = json.loads((DATA / "facts.json").read_text(encoding="utf-8"))["facts"]
TOPICS = ["atoms", "electricity", "density", "waves", "motion", "energy", "heat"]

# The formula each topic's sums use, as shown on the screen.
FORMULAS = {
    "ohm_u": "U = R · I", "ohm_i": "I = U / R", "ohm_r": "R = U / I", "power": "P = U · I",
    "density": "ρ = m / V", "speed": "v = s / t", "distance": "s = v · t", "weight": "F = m · g",
    "wavelength": "λ = v / f", "thunder": "s = v · t",
    "kwh": "E = P · t", "kelvin": "K = °C + 273", "celsius": "°C = K − 273",
}

# How dense things are, in g/cm³: elements by atomic number, and a few
# everyday materials (their names are in materials.json, every language).
ELEMENT_DENSITY = {79: 19.3, 26: 7.87, 13: 2.70, 29: 8.96, 82: 11.34, 47: 10.49, 78: 21.45,
                   50: 7.29, 30: 7.14, 12: 1.74, 3: 0.534}
MATERIALS = json.loads((DATA / "materials.json").read_text(encoding="utf-8"))["materials"]

# Elements whose atoms are drawn (shells by the simple 2-8-8 rule, true up to 20).
ATOM_MAX = 20


def shells(n):
    """Electrons per shell for element n (n <= 20): 2, 8, 8, 2."""
    out, left = [], n
    for size in (2, 8, 8, 2):
        if left <= 0:
            break
        out.append(min(size, left))
        left -= size
    return out


def fact_questions(topic, lang):
    """The topic's A/B/C facts in `lang`, options shuffled."""
    key = S.lang_key(lang)
    out = []
    for f in FACTS:
        if f["topic"] != topic:
            continue
        options = list(f["options"][key])
        right = options[0]
        random.shuffle(options)
        out.append({"kind": "fact", "topic": topic, "id": f["id"], "text": f["question"][key],
                    "options": options, "correct": options.index(right)})
    return out


# ----------------------------------------------------------------------
# Worked-out questions. Each gives the values to say and show, and a whole
# number answer.
# ----------------------------------------------------------------------

def _ohm():
    kind = random.choice(["ohm_u", "ohm_i", "ohm_r", "power"])
    if kind == "power":
        u, i = random.choice([(230, 1), (230, 2), (230, 10), (12, 2), (12, 5), (9, 2), (6, 3), (230, 4)])
        return {"kind": kind, "values": {"u": u, "i": i}, "answer": u * i}
    r = random.choice([2, 3, 4, 5, 6, 10, 20, 50, 100])
    i = random.choice([1, 2, 3, 4, 5])
    u = r * i
    if kind == "ohm_u":
        return {"kind": kind, "values": {"r": r, "i": i}, "answer": u}
    if kind == "ohm_i":
        return {"kind": kind, "values": {"u": u, "r": r}, "answer": i}
    return {"kind": kind, "values": {"u": u, "i": i}, "answer": r}


def _density():
    if random.random() < 0.5:
        rho = random.choice([1, 2, 3, 5, 7, 8, 10, 11, 19])
        v = random.choice([2, 4, 5, 10, 20])
        return {"kind": "density", "values": {"m": rho * v, "v": v}, "answer": rho}
    return float_question()


def float_question(item=None):
    """Does it float or sink in water? An element or an everyday material."""
    if item is None:
        item = random.choice([("element", n) for n in ELEMENT_DENSITY] + [("material", m) for m in MATERIALS])
    what, key = item
    rho = ELEMENT_DENSITY[key] if what == "element" else MATERIALS[key]["density"]
    return {"kind": "float", "values": {"what": what, "key": key, "rho": rho}, "answer": rho < 1}


def _motion():
    kind = random.choice(["speed", "distance", "weight"])
    if kind == "weight":
        m = random.choice([1, 2, 5, 10, 20, 30, 50])
        return {"kind": kind, "values": {"m": m}, "answer": m * 10}
    v = random.choice([4, 5, 10, 20, 50, 60, 80, 100])
    t = random.choice([2, 3, 4, 5])
    if kind == "speed":
        return {"kind": kind, "values": {"s": v * t, "t": t}, "answer": v}
    return {"kind": kind, "values": {"v": v, "t": t}, "answer": v * t}


def _waves():
    if random.random() < 0.5:
        f, lam = random.choice([(34, 10), (68, 5), (85, 4), (170, 2), (340, 1)])
        return {"kind": "wavelength", "values": {"f": f}, "answer": lam}
    t = random.choice([1, 2, 3, 5, 10])
    return {"kind": "thunder", "values": {"t": t}, "answer": 340 * t}


def _atoms():
    n = random.choice([n for n in S.COMMON_ELEMENTS if n <= 30])
    return {"kind": random.choice(["protons", "electrons"]), "values": {"n": n}, "answer": n}


def _energy():
    """Watt for hours -> kilowatt-hours, always whole."""
    p, t = random.choice([(1000, 1), (1000, 3), (2000, 1), (2000, 2), (2000, 3), (3000, 2), (500, 2),
                          (500, 4), (100, 10), (250, 4), (1500, 2)])
    return {"kind": "kwh", "values": {"p": p, "t": t}, "answer": p * t // 1000}


def _heat():
    if random.random() < 0.5:
        c = random.choice([0, 20, 25, 37, 100, -73, -173])
        return {"kind": "kelvin", "values": {"c": c}, "answer": c + 273}
    k = random.choice([273, 293, 300, 373, 200, 100])
    return {"kind": "celsius", "values": {"k": k}, "answer": k - 273}


WORKED = {"atoms": _atoms, "electricity": _ohm, "density": _density, "waves": _waves, "motion": _motion,
          "energy": _energy, "heat": _heat}


def topic_questions(topic, count, lang):
    """`count` questions on a topic: worked-out ones and facts mixed, no fact
    twice, no sum twice."""
    facts = fact_questions(topic, lang)
    random.shuffle(facts)
    n_facts = min(len(facts), count // 2)
    out = facts[:n_facts]
    seen = set()
    while len(out) < count:
        q = WORKED[topic]()
        key = (q["kind"], tuple(sorted(q["values"].items())))
        if key in seen:
            continue
        seen.add(key)
        q["topic"] = topic
        out.append(q)
    random.shuffle(out)
    return out
