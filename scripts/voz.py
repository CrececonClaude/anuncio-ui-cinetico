"""Voz para un episodio: una toma por frase en Voicebox (local, gratis), unidas con pausas, más tiempos por palabra.
uso: python voz.py <carpeta> --perfil "<tu voz en Voicebox>" [--instruct "..."] [--pausa 0.5] [--solo-unir]
En <carpeta>: lineas.json = ["frase 1", "frase 2", ...]. Escribe voz/lNN.wav, vo.wav, lineas_t.json y palabras.json."""
import json, sys, time, urllib.request
from pathlib import Path
import numpy as np
import soundfile as sf

B = "http://127.0.0.1:8765"; SR = 48000


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def post(u, d):
    r = urllib.request.Request(B + u, json.dumps(d).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r))


def generar(folder, lines, perfil, instruct):
    profs = json.load(urllib.request.urlopen(B + "/profiles"))
    if not perfil: sys.exit("Falta --perfil: el nombre de una voz de Voicebox. Tienes: " + ", ".join(p["name"] for p in profs))
    pid = next(p["id"] for p in profs if p["name"] == perfil)
    for i, t in enumerate(lines, 1):
        g = post("/generate", {"profile_id": pid, "text": t, "language": "es", "engine": "qwen", "model_size": "1.7B", "seed": 7, "instruct": instruct})
        while True:
            time.sleep(3)
            s = urllib.request.urlopen(B + f"/generate/{g['id']}/status", timeout=30).read().decode()
            st = [json.loads(x[5:]).get("status") for x in s.splitlines() if x.startswith("data:")]
            if st and st[-1] in ("completed", "failed", "error"): break
        print(i, st[-1], flush=True)
        (folder / "voz" / f"l{i:02d}.wav").write_bytes(urllib.request.urlopen(B + f"/audio/{g['id']}").read())


def unir(folder, n, pausa, lead=0.4, tail=1.6):
    from scipy.signal import resample_poly
    out = [np.zeros(int(lead * SR))]; t = lead; lines = []
    for i in range(1, n + 1):
        a, sr = sf.read(folder / "voz" / f"l{i:02d}.wav")
        if a.ndim > 1: a = a.mean(1)
        if sr != SR: a = resample_poly(a, SR, sr)
        nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - 480):nz[-1] + 2400]
        lines.append({"i": i, "start": round(t, 3), "end": round(t + len(a) / SR, 3)})
        gap = 0 if i == n else pausa; out += [a, np.zeros(int(gap * SR))]; t += len(a) / SR + gap
    out.append(np.zeros(int(tail * SR))); v = np.concatenate(out)
    sf.write(folder / "vo.wav", v, SR, subtype="PCM_16")
    json.dump({"lines": lines, "duration": round(len(v) / SR, 3)}, open(folder / "lineas_t.json", "w"), indent=1)
    print("vo.wav", round(len(v) / SR, 2), "s")


def palabras(folder):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("faster-whisper no está: sin tiempos por palabra (los subtítulos se reparten por frase)"); return
    m = WhisperModel("medium", device="cpu", compute_type="int8")
    seg, _ = m.transcribe(str(folder / "vo.wav"), language="es", word_timestamps=True)
    W = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in seg for w in s.words]
    json.dump(W, open(folder / "palabras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("palabras", len(W))


if __name__ == "__main__":
    folder = Path(sys.argv[1]); (folder / "voz").mkdir(exist_ok=True)
    lines = json.load(open(folder / "lineas.json", encoding="utf-8"))
    if "--solo-unir" not in sys.argv:
        generar(folder, lines, arg("--perfil"),
                arg("--instruct", "Cool, friendly and self-assured. Natural pauses before key words, calm control, conversational, never rushed."))
    unir(folder, len(lines), float(arg("--pausa", 0.5)))
    palabras(folder)
