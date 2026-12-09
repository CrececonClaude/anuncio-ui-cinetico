"""Vídeo de 40 s sin voz, 16 planos de ~2,5 s, la mayoría en 3D (three.js). Tema: cómo está hecho el propio vídeo.
Cifras reales: 40 s a 30 fps = 1.200 fotogramas; esfera de 1.600 puntos; cortes/min y % de likes medidos con reverse-video."""
import json, re
from pathlib import Path
D = Path(__file__).parent
G = [
 ("Este vídeo no lo grabó nadie.", {"tipo": "mapa3d", "fondo": "claro", "p": {"forma": "play", "columnas": 22, "alto": 1.0, "y": 0, "relieve": 140},
   "chips": [{"t": "0 cámaras", "estilo": "oscuro", "x": 120, "y": 1440, "at": 0.5}, {"t": "100 % código", "estilo": "acento", "x": 560, "y": 1440, "at": 0.8}]}, {}, ["nadie."]),
 ("Son 1.200 fotogramas hechos con código.", {"tipo": "suelo", "fondo": "oscuro", "p": {"valor": 1200, "decimales": 0, "sufijo": "", "chip": "30 por segundo", "izq": "FOTOGRAMAS · 40 S"}}, {"n": "1.200"}, ["1.200"]),
 ("Se dibujan uno a uno en el navegador.", {"tipo": "portatil", "fondo": "claro", "p": {"app": "HyperFrames", "titulo": "render · 1.200 fotogramas",
   "filas": ["fotograma 0001", "fotograma 0002", "fotograma 0003", "fotograma 0004", "…"], "boton": "Renderizar", "chip": "uno a uno"}}, {"boton": "navegador."}, ["uno"]),
 ("Esta esfera tiene 1.600 puntos.", {"tipo": "esfera", "fondo": "oscuro", "p": {"n": 1600, "etiqueta": "PUNTOS EN 3D", "chip": "three.js"}}, {"n": "1.600"}, ["1.600"]),
 ("Estas barras crecen en 3D.", {"tipo": "barras3d", "fondo": "claro", "p": {"titulo": "CORTES POR MINUTO · 3 REELS", "dec": 1,
   "barras": [{"et": "problema", "v": 51.7}, {"et": "anuncio", "v": 46.4}, {"et": "datos", "v": 22.8, "dest": 1}]}}, {"barras": "barras"}, ["3D."]),
 ("Este anillo se llena hasta el 59 %.", {"tipo": "anillo3d", "fondo": "oscuro", "p": {"pct": 59, "sub": "DE LOS LIKES · REEL DE DATOS", "badge": "datos"}}, {"n": "59"}, ["59"]),
 ("El móvil gira con luz de verdad.", {"tipo": "movil", "fondo": "claro", "p": {"app": "mensajes", "titulo": "Crece con Claude",
   "filas": ["¿Esto es 3D?", "Sí, con three.js", "¿Y la luz?", "Calculada"]},
   "chips": [{"t": "luz real", "estilo": "suave", "x": 110, "y": 600, "at": 0.4}, {"t": "reflejos", "estilo": "suave", "x": 760, "y": 1460, "at": 0.7}]}, {}, ["luz"]),
 ("Los cubos suben del suelo en ola.", {"tipo": "mapa3d", "fondo": "oscuro", "p": {"columnas": 30, "relieve": 160}}, {}, ["ola."]),
 ("El texto va en HTML: {N} palabras.", {"tipo": "contador", "fondo": "claro", "p": {"app": "Titular", "pestanas": ["Texto", "3D", "Audio"], "n": "{N}", "sep": ".",
   "etiqueta": "palabras", "sub": "HTML NÍTIDO", "columnas": ["pieza", "hecha con", "tipo"],
   "filas": [["titular", "HTML", "#texto"], ["tarjetas", "HTML", "#texto"], ["esfera", "three.js", "#3D"], ["suelo", "three.js", "#3D"]], "pie": "el texto siempre en HTML"}}, {"n": "{N}"}, ["{N}"]),
 ("Las cifras salen de reels medidos.", {"tipo": "barras3d", "fondo": "oscuro", "p": {"titulo": "LIKES · 3 REELS MEDIDOS",
   "barras": [{"et": "anuncio", "v": 172}, {"et": "problema", "v": 518}, {"et": "datos", "v": 973, "dest": 1}]}}, {"barras": "cifras"}, ["medidos."]),
 ("Hay 16 planos en 40 segundos.", {"tipo": "esfera", "fondo": "claro", "p": {"n": 16, "etiqueta": "PLANOS EN 40 SEGUNDOS", "chip": "uno cada 2,5 s",
   "minis": [["fotogramas", "1.200"], ["piezas 3D", "11"], ["coste", "0 €"]]}}, {"n": "16"}, ["16"]),
 ("Uno nuevo cada 2,5 segundos.", {"tipo": "suelo", "fondo": "oscuro", "p": {"valor": 2.5, "decimales": 1, "sufijo": " s", "chip": "por plano", "izq": "RITMO DE CORTE"}}, {"n": "2,5"}, ["2,5"]),
 ("Nada se graba: todo se calcula.", {"tipo": "posts", "fondo": "claro", "p": {"y": 560, "pildora": "calculado", "pildora_y": 1330,
   "a": {"nombre": "Con código", "usuario": "este vídeo", "texto": "Cada fotograma se calcula", "cab": "Lo que hace falta",
         "filas": [["1", "un guion", 0], ["2", "un plan", 0], ["3", "un render", 0]], "likes": "0 €", "resp": "sale idéntico"},
   "b": {"nombre": "Con cámara", "usuario": "lo de siempre", "texto": "Grabar, editar, repetir", "cab": "Lo que hace falta",
         "chips": ["Cámara", "Luz", "Trípode", "Edición", "Tomas", "Horas"], "likes": "—", "resp": "cada vez distinto"}}}, {"pildora": "calcula."}, ["calcula."]),
 ("Y cada render sale idéntico.", {"tipo": "anillo3d", "fondo": "claro", "p": {"pct": 100, "sub": "IGUAL EN CADA RENDER", "badge": "idéntico"}}, {"n": "idéntico."}, ["idéntico."]),
 ("Coste total: cero euros.", {"tipo": "factura", "fondo": "claro", "p": {"de": "Crece con Claude", "de_sub": "vídeos hechos con código", "numero": "nº 0003",
   "para": "Este vídeo", "para_sub": "40 s · 16 planos", "lineas": [["three.js", "0 €"], ["HyperFrames", "0 €"], ["Música en código", "0 €"]],
   "total": "0 €", "sello": "GRATIS", "estado": "Gratis", "pie": "Sin licencias de pago"}}, {"sello": "cero"}, ["cero"]),
 ("Comenta 3D y te paso la plantilla.", {"tipo": "final", "fondo": "claro", "p": {"palabra": "3D", "sub": "vídeos hechos con código"}}, {"palabra": "3D"}, ["3D"]),
]
nw = sum(len(f.split()) for f, *_ in G)
G = [(f.replace("{N}", str(nw)), json.loads(json.dumps(e).replace('"{N}"', str(nw))), {k: v.replace("{N}", str(nw)) for k, v in m.items()}, [x.replace("{N}", str(nw)) for x in s]) for f, e, m, s in G]
words, escenas, estrellas = [], [], []
t = 0.35
for frase, esc, marcas, est in G:
    toks = frase.split(); i0 = len(words)
    for w in toks:
        dur = 0.17 + 0.042 * len(re.sub(r"\W", "", w))
        words.append({"w": w, "s": round(t, 3), "e": round(t + dur, 3)})
        t += dur + (0.42 if re.search(r"[.:!?]$", w) else 0.07)
    t += 0.15
    idx = {}
    for k, w in enumerate(toks):
        idx.setdefault(re.sub(r"[^\w%]", "", w), i0 + k)
    esc["desde"] = i0
    esc["marcas"] = {m: idx[re.sub(r"[^\w%]", "", w)] for m, w in marcas.items()}
    estrellas += [idx[re.sub(r"[^\w%]", "", w)] for w in est]
    escenas.append(esc)
k = 39.1 / t  # encaja el guion en 40 s
for w in words:
    w["s"], w["e"] = round(w["s"] * k, 3), round(w["e"] * k, 3)
fin = 40.0
plan = {"marca": "Crece con Claude", "motor": "three", "variante": "dato", "estrella": "caja", "titular_px": 68, "titular_y": 260,
        "tema": {"acento": "#B842AC", "claro": "#F2F3EF", "oscuro": "#0F0E0F"}, "duracion": fin, "palabras_por_bloque": 3, "estrellas": estrellas, "escenas": escenas}
json.dump(words, open(D / "palabras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(plan, open(D / "plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(words), "palabras ·", fin, "s ·", [(e["tipo"], words[e["desde"]]["s"]) for e in escenas])
