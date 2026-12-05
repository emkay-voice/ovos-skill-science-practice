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

"""Writes data/elements.json and data/planets.json: the 118 elements and the
eight planets with their names in every Emkay language, from Wikidata (CC0).

The skill never calls Wikidata itself - this script is run by hand when the
data should be refreshed, and the result is committed.

    python tools/build_data.py

Names are Wikidata's labels; aliases (Danish "ilt" next to "oxygen") are kept
as other accepted answers. Where a language has no label, the English one is
used and the build says so, so it can be added on Wikidata.
"""
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UA = "emkay-voice science-practice data build (https://github.com/emkay-voice/ovos-skill-science-practice)"

# Emkay's languages -> Wikidata's language codes (pt-BR falls back to pt)
LANGS = {"ca-ES": ["ca"], "da-DK": ["da"], "de-DE": ["de"], "en-US": ["en"], "es-ES": ["es"],
         "eu-ES": ["eu"], "fr-FR": ["fr"], "gl-ES": ["gl"], "it-IT": ["it"], "nl-NL": ["nl"],
         "pt-BR": ["pt-br", "pt"], "pt-PT": ["pt"],
         "sv-SE": ["sv"], "nb-NO": ["nb", "no"]}
WD_LANGS = sorted({c for codes in LANGS.values() for c in codes})

# Mercury .. Neptune with NASA's and JPL's numbers (rounded):
# mean diameter in km, mean distance from the Sun in million km, and the
# length of its year in Earth days. Names come from Wikidata, these don't.
PLANETS = [
    ("Q308", 4879, 57.9, 88),
    ("Q313", 12104, 108.2, 225),
    ("Q2", 12756, 149.6, 365),
    ("Q111", 6792, 228.0, 687),
    ("Q319", 142984, 778.5, 4331),
    ("Q193", 120536, 1432.0, 10747),
    ("Q324", 51118, 2867.0, 30589),
    ("Q332", 49528, 4515.0, 60190),
]
SUN = "Q525"


def sparql(query):
    url = "https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(query)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)["results"]["bindings"]
        except Exception:
            if attempt == 3:
                raise
            time.sleep(10 * (attempt + 1))


def names(qids):
    """{qid: {wikidata lang: {"label": str, "aliases": [str]}}}"""
    values = " ".join(f"wd:{q}" for q in qids)
    langs = ", ".join(f'"{c}"' for c in WD_LANGS)
    rows = sparql(f"""
        SELECT ?item ?kind ?text WHERE {{
          VALUES ?item {{ {values} }}
          {{ ?item rdfs:label ?text BIND("label" AS ?kind) }}
          UNION {{ ?item skos:altLabel ?text BIND("alias" AS ?kind) }}
          FILTER(lang(?text) IN ({langs}))
        }}""")
    out = {}
    for r in rows:
        qid = r["item"]["value"].rsplit("/", 1)[1]
        lang = r["text"]["xml:lang"]
        entry = out.setdefault(qid, {}).setdefault(lang, {"label": None, "aliases": []})
        if r["kind"]["value"] == "label":
            entry["label"] = r["text"]["value"]
        else:
            entry["aliases"].append(r["text"]["value"])
    return out


GOOD_ALIAS = re.compile(r"^[^\W\d_]+(?:[ '\-][^\W\d_]+){0,2}$")


def localized(qid, found, symbol=None):
    """{emkay lang: {"name": str, "aliases": [str]}} - aliases only when they
    are plain words (no "element 26", no symbols, no formulas)."""
    out = {}
    for lang, codes in LANGS.items():
        entry = None
        for code in codes:
            entry = found.get(qid, {}).get(code)
            if entry and entry["label"]:
                break
        if not entry or not entry["label"]:
            print(f"  {qid}: no {lang} label - using English")
            entry = found[qid]["en"]
        label = entry["label"]
        aliases = []
        for a in entry["aliases"]:
            a = a.strip()
            if (GOOD_ALIAS.match(a) and len(a) > 2 and a.casefold() != label.casefold()
                    and (symbol is None or a.casefold() != symbol.casefold())
                    and a.casefold() not in [x.casefold() for x in aliases]):
                aliases.append(a)
        out[lang] = {"name": label, "aliases": aliases[:4]}
    return out


def build_elements():
    rows = sparql("""
        SELECT ?el ?n ?sym WHERE {
          ?el wdt:P31 wd:Q11344; wdt:P1086 ?n; wdt:P246 ?sym.
          FILTER(?n >= 1 && ?n <= 118)
        }""")
    by_number = {}
    for r in rows:
        n = int(float(r["n"]["value"]))
        sym = r["sym"]["value"]
        # an element can carry old symbols too; the current one is the shortest
        # capitalised one-or-two letter symbol
        if not re.fullmatch(r"[A-Z][a-z]?", sym):
            continue
        qid = r["el"]["value"].rsplit("/", 1)[1]
        if n in by_number and by_number[n]["qid"] != qid:
            raise SystemExit(f"two items for element {n}: {by_number[n]['qid']} and {qid}")
        by_number.setdefault(n, {"qid": qid, "symbols": set()})["symbols"].add(sym)
    missing = [n for n in range(1, 119) if n not in by_number]
    if missing:
        raise SystemExit(f"elements missing from Wikidata answer: {missing}")
    found = {}
    qids = [by_number[n]["qid"] for n in range(1, 119)]
    for i in range(0, len(qids), 40):
        found.update(names(qids[i:i + 40]))
    elements = []
    for n in range(1, 119):
        info = by_number[n]
        if len(info["symbols"]) != 1:
            raise SystemExit(f"element {n} has several symbols on Wikidata: {sorted(info['symbols'])}")
        sym = next(iter(info["symbols"]))
        elements.append({"number": n, "symbol": sym, "qid": info["qid"],
                         "names": localized(info["qid"], found, sym)})
    return elements


def build_planets():
    found = names([p[0] for p in PLANETS] + [SUN])
    return {"sun": localized(SUN, found),
            "planets": [{"qid": q, "diameter_km": d, "distance_mkm": a, "year_days": y,
                         "names": localized(q, found)} for q, d, a, y in PLANETS]}


def main():
    (ROOT / "data").mkdir(exist_ok=True)
    elements = build_elements()
    (ROOT / "data" / "elements.json").write_text(
        json.dumps({"source": "Wikidata (CC0), https://www.wikidata.org", "elements": elements},
                   ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("data/elements.json:", len(elements), "elements")
    planets = build_planets()
    (ROOT / "data" / "planets.json").write_text(
        json.dumps({"source": "Wikidata (CC0), https://www.wikidata.org", **planets},
                   ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("data/planets.json:", len(planets["planets"]), "planets")


if __name__ == "__main__":
    main()
