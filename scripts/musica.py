"""Base musical tensa hecha en código (estilo getripping: electrónica tensa ~120 BPM, muy por debajo de la voz)
y mezcla final con la voz y los «pops» de las palabras estrella.

uso: python musica.py <carpeta> [--bpm 120] [--bed-db -24.5] [--seed 3]
Lee <carpeta>/vo.wav y <carpeta>/plan.json (si existe: pops_s, huecos_s). Escribe musica.wav, sfx.wav y mezcla.wav.
"""
import json, sys
from pathlib import Path
import numpy as np
import soundfile as sf

SR = 48000


def arg(name, default):
    return type(default)(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)


def nota(f):
    return 440 * 2 ** ((f - 69) / 12)


def base(dur, bpm, seed, huecos):
    rng = np.random.default_rng(seed)
    n = int(dur * SR); out = np.zeros((n, 2))
    beat = 60 / bpm; t = np.arange(n) / SR
    # progresión menor tensa: Am - F - Dm - E (graves), 2 compases cada una
    prog = [45, 41, 38, 40]
    bar = beat * 4
    # pad: dos osciladores desafinados con filtro lento (suma de senos bajos)
    root_idx = (t // (bar * 2)).astype(int) % len(prog)
    roots = np.array(prog)[root_idx]
    f0 = 440 * 2 ** ((roots + 12 - 69) / 12)
    ph = np.cumsum(f0 / SR) * 2 * np.pi
    pad = 0.18 * (np.sin(ph) + 0.6 * np.sin(ph * 1.5 * 1.003) + 0.4 * np.sin(ph * 2.0 * 0.997))
    pad *= 0.6 + 0.4 * np.sin(2 * np.pi * t / (bar * 2))
    out += np.stack([pad * 0.9, pad], 1)
    # bajo pulsante en corcheas
    step = beat / 2
    k = 0
    while k * step < dur:
        s = int(k * step * SR); L = int(step * 0.9 * SR)
        r = prog[int((k * step) // (bar * 2)) % len(prog)]
        f = nota(r)
        tt = np.arange(L) / SR
        w = np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sin(2 * np.pi * f * tt)
        w *= env(L, 0.003, 0.09) * (0.32 if k % 2 == 0 else 0.22)
        e = min(n, s + L); out[s:e] += np.stack([w[:e - s]] * 2, 1)
        k += 1
    # bombo suave en 1 y 3, charles en contratiempo, clap en 2 y 4
    for b in range(int(dur / beat) + 1):
        s = int(b * beat * SR)
        if s >= n: break
        if b % 2 == 0:
            L = int(0.25 * SR); tt = np.arange(L) / SR
            kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 40)) * tt) * env(L, 0.001, 0.12) * 0.55
            e = min(n, s + L); out[s:e] += np.stack([kick[:e - s]] * 2, 1)
        else:
            L = int(0.12 * SR)
            clap = rng.standard_normal(L) * env(L, 0.001, 0.035) * 0.16
            e = min(n, s + L); out[s:e] += np.stack([clap[:e - s] * 0.9, clap[:e - s]], 1)
        s2 = int((b + 0.5) * beat * SR); L = int(0.05 * SR)
        if s2 + L < n:
            hat = np.diff(rng.standard_normal(L + 1)) * env(L, 0.0005, 0.012) * 0.09
            out[s2:s2 + L] += np.stack([hat * 0.7, hat], 1)
    # arpegio agudo tenso (semicorcheas, cada 2 compases), le da el «suspense»
    k = 0; step = beat / 4
    while k * step < dur:
        if (k // 16) % 2 == 1:
            s = int(k * step * SR); L = int(step * SR)
            r = prog[int((k * step) // (bar * 2)) % len(prog)] + 24 + [0, 3, 7, 10][k % 4]
            tt = np.arange(L) / SR
            w = np.sin(2 * np.pi * nota(r) * tt) * env(L, 0.002, 0.05) * 0.07
            e = min(n, s + L); out[s:e] += np.stack([w[:e - s] * (0.6 + 0.4 * (k % 2)), w[:e - s]], 1)
        k += 1
    # huecos: la música se corta (golpe de silencio) con fundidos de 30 ms
    g = np.ones(n)
    for a, b in huecos:
        sa, sb = int(a * SR), int(b * SR); f = int(0.03 * SR)
        g[sa:sb] = 0
        g[max(0, sa - f):sa] = np.linspace(1, 0, sa - max(0, sa - f))
        g[sb:sb + f] = np.linspace(0, 1, len(g[sb:sb + f]))
    out *= g[:, None]
    # fundido final
    f = int(1.2 * SR); out[-f:] *= np.linspace(1, 0, f)[:, None]
    return out


def pop(L=int(0.09 * SR)):
    tt = np.arange(L) / SR
    f = 900 * np.exp(-tt * 25) + 380
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, 0.001, 0.025)


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)


if __name__ == "__main__":
    d = Path(sys.argv[1])
    vo, sr = sf.read(d / "vo.wav")
    if vo.ndim > 1: vo = vo.mean(1)
    assert sr == SR
    plan = json.load(open(d / "plan.json", encoding="utf-8")) if (d / "plan.json").exists() else {}
    dur = len(vo) / SR
    m = base(dur, arg("--bpm", 120.0), arg("--seed", 3), plan.get("huecos_s", []))
    sfx = np.zeros((len(vo), 2))
    for t in plan.get("pops_s", []):
        s = int(t * SR); p = pop(); e = min(len(vo), s + len(p)); sfx[s:e] += np.stack([p[:e - s]] * 2, 1) * 0.5
    # nivel: música a bed_db bajo la voz (RMS de la voz hablando), pops ~ -10 dB bajo la voz
    speech = vo[np.abs(vo) > 0.02]
    v_db = rms_db(speech); target = v_db + arg("--bed-db", -24.5)
    m *= 10 ** ((target - rms_db(m[m[:, 0] != 0, 0])) / 20)
    if np.any(sfx): sfx *= 10 ** ((v_db - 10 - rms_db(sfx[np.abs(sfx[:, 0]) > 1e-4, 0])) / 20)
    sf.write(d / "musica.wav", m, SR, subtype="PCM_16")
    sf.write(d / "sfx.wav", sfx, SR, subtype="PCM_16")
    mix = np.stack([vo, vo], 1) + m + sfx
    mix /= max(1.0, np.abs(mix).max() / 0.98)
    sf.write(d / "mezcla_raw.wav", mix, SR, subtype="PCM_16")
    print("música", round(dur, 2), "s · voz", round(v_db, 1), "dB RMS · base", round(target, 1), "dB")
