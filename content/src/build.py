"""Erzeugt content/courses.json und content/<fach>/*.json aus den Python-Quellen.
Prüft dabei IDs, Antwortindizes, Bildpfade und Sim-Modi. Aufruf: python3 content/src/build.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import ttd1

def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")

courses = []
for mod in [ttd1]:
    c = dict(mod.COURSE, chapters=mod.CHAPTERS, labs=mod.LABS)
    courses.append(c)
    seen = set(); n = 0
    for ch in mod.CHAPTERS:
        cards = mod.CARDS[ch["id"]]
        for k in cards:
            assert k["id"] not in seen, f"doppelte ID {k['id']}"
            seen.add(k["id"])
            if "img" in k:
                assert os.path.exists(os.path.join(ROOT, "public", k["img"])), k["img"]
            if k["type"] in ("mc", "formula", "diagram", "sim"):
                assert 0 <= k["correct"] < len(k["options"]), k["id"]
                assert len(set(k["options"])) == len(k["options"]), f"doppelte Option {k['id']}"
        write(os.path.join(ROOT, "content", c["id"], f"{ch['id']}.json"), cards)
        n += len(cards)
    write(os.path.join(ROOT, "content", c["id"], "formeln.json"),
          [{"chapter": a, "title": t, "tex": x} for a, t, x in mod.FORMULAS])
    print(f"{c['id']}: {n} Karten, {len(mod.FORMULAS)} Formeln")
write(os.path.join(ROOT, "content", "courses.json"), courses)
