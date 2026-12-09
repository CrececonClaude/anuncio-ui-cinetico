"""Pone el texto exacto del guion (lineas.json) sobre los tiempos de Whisper (palabras.json), para que el titular
muestre las palabras del guion tal cual. Las palabras del guion que la voz no dijo se marcan y se avisan.
uso: python alinear.py <carpeta>   → reescribe palabras.json (guarda el original en palabras_whisper.json)"""
import difflib, json, re, sys, unicodedata
from pathlib import Path


def n(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


d = Path(sys.argv[1])
lines = json.load(open(d / "lineas.json", encoding="utf-8"))
src = d / "palabras_whisper.json"
if not src.exists():
    src.write_text((d / "palabras.json").read_text(encoding="utf-8"), encoding="utf-8")
wh = json.load(open(src, encoding="utf-8"))
sc = [w for l in lines for w in l.split()]
sm = difflib.SequenceMatcher(a=[n(w) for w in sc], b=[n(w["w"]) for w in wh], autojunk=False)
out, missing = [], []
for op, a0, a1, b0, b1 in sm.get_opcodes():
    if op == "equal" or (op == "replace" and a1 - a0 == b1 - b0):
        for k in range(a1 - a0):
            out.append({"w": sc[a0 + k], "s": wh[b0 + k]["s"], "e": wh[b0 + k]["e"]})
    elif op in ("replace", "delete"):
        # reparte el hueco de tiempo entre las palabras del guion
        s = wh[b0]["s"] if b0 < len(wh) and b1 > b0 else (out[-1]["e"] if out else 0)
        e = wh[b1 - 1]["e"] if b1 > b0 else s + 0.01
        for k in range(a1 - a0):
            out.append({"w": sc[a0 + k], "s": round(s + (e - s) * k / (a1 - a0), 3), "e": round(s + (e - s) * (k + 1) / (a1 - a0), 3)})
            if b1 == b0: missing.append(sc[a0 + k])
json.dump(out, open(d / "palabras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(out), "palabras del guion con tiempo")
if missing: print("AVISO, el guion dice pero la voz no se oye:", " ".join(missing))
print(" ".join(f"{i}:{w['w']}" for i, w in enumerate(out)))
