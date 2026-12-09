"""Acelera la voz sin cambiar el tono (ffmpeg atempo) para llegar al ritmo del original (~250 ppm) y escala los
tiempos de palabras.json igual. Guarda vo_original.wav y palabras_original.json la primera vez.
uso: python acelerar.py <carpeta> [factor=1.3]"""
import json, shutil, subprocess, sys
from pathlib import Path

d = Path(sys.argv[1]); f = float(sys.argv[2]) if len(sys.argv) > 2 else 1.3
if not (d / "vo_original.wav").exists():
    shutil.copy(d / "vo.wav", d / "vo_original.wav")
    shutil.copy(d / "palabras.json", d / "palabras_original.json")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(d / "vo_original.wav"), "-af", f"atempo={f}", "-ar", "48000", "-ac", "1",
                str(d / "vo.wav")], check=True)
W = json.load(open(d / "palabras_original.json", encoding="utf-8"))
for w in W:
    w["s"] = round(w["s"] / f, 3); w["e"] = round(w["e"] / f, 3)
json.dump(W, open(d / "palabras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
talk = W[-1]["e"] - W[0]["s"]
print(f"voz ×{f}: {len(W)} palabras en {talk:.1f} s → {len(W) / talk * 60:.0f} ppm")
