"""Vídeo de 40 s sin voz: guion -> palabras.json (tiempos sintéticos) + plan.json. Cifras reales medidas con reverse-video."""
import json, re
from pathlib import Path
D = Path(__file__).parent
NOTA = {"t": "Medido con reverse-video · 3 reels de la misma cuenta", "x": 110}
# (frase, escena, marcas {nombre: palabra}, estrellas [palabras])
G = [
 ("Medimos tres reels de la misma cuenta. El de datos sacó 973 likes.",
  {"tipo": "contador", "fondo": "claro", "p": {"app": "Medidor de reels", "pestanas": ["Todos", "Anuncios", "Datos"], "n": 973, "sep": ".",
   "etiqueta": "likes", "sub": "INSTAGRAM", "columnas": ["reel", "cortes/min", "coment.", "likes"],
   "filas": [["anuncio", "46,4", "344", "172"], ["problema", "51,7", "517", "518"], ["datos", "22,8", "197", "973"]],
   "pie": "3 reels · misma cuenta", "pie_der": "medido"}, "nota": dict(NOTA, y=1420)}, {"n": "973"}, ["973"]),
 ("Se llevó el 59 % de todos los likes.",
  {"tipo": "anillo", "fondo": "claro", "p": {"pct": 59, "titulo": "LIKES · 3 REELS", "sub": "de los likes", "badge": "datos",
   "leyenda": [["Reel de datos", 1], ["Los otros dos", 0]], "nota_barra": "973 de 1.663 likes",
   "clientes_t": "LIKES", "clientes_sub": "por reel", "clientes": [{"t": "Datos", "sub": "52 s", "v": "973", "pie": "likes"},
   {"t": "Problema", "sub": "72 s", "v": "518", "pie": "likes"}, {"t": "Anuncio", "sub": "55 s", "v": "172", "pie": "likes"}]},
   "nota": dict(NOTA, y=1490)}, {"n": "59"}, ["59"]),
 ("Y es el que menos corta: 23 veces por minuto.",
  {"tipo": "barras", "fondo": "claro", "p": {"titulo": "cortes por minuto", "cabecera": "Tres reels medidos",
   "barras": [{"et": "problema", "v": 51.7}, {"et": "anuncio", "v": 46.4}, {"et": "datos", "v": 22.8, "dest": 1}],
   "med_et": "el de datos", "med": "22,8", "pie": "medido con reverse-video"}, "nota": dict(NOTA, y=1560)}, {"med": "23"}, ["23"]),
 ("Son 21 planos de dos segundos y medio.",
  {"tipo": "esfera", "fondo": "claro", "p": {"n": 21, "etiqueta": "PLANOS EN 52 SEGUNDOS", "chip": "2,5 s cada uno",
   "minis": [["plano medio", "2,51 s"], ["más corto", "0,07 s"], ["primer corte", "3,2 s"]]},
   "chips": [{"t": "Reel de datos", "sub": "52,7 s", "estilo": "avatar", "x": 560, "y": 930, "at": 0.6}], "nota": dict(NOTA, y=1500)},
  {"n": "21"}, ["21"]),
 ("Uno: dice 13 cifras en 52 segundos.",
  {"tipo": "contador", "fondo": "claro", "p": {"app": "Cifras dichas", "n": 13, "etiqueta": "cifras", "sub": "EN 52 S",
   "columnas": ["segundo", "qué", "tipo"], "filas": [["0:03", "un contador", "#cifra"], ["0:11", "un porcentaje", "#cifra"],
   ["0:21", "un precio", "#cifra"], ["0:29", "otro porcentaje", "#cifra"]], "pie": "una cada 4 segundos"},
   "pasos": {"etapas": ["CIFRAS", "VOZ", "RECUADRO"], "activo": 0, "y": 430}}, {"n": "13"}, ["13"]),
 ("Dos: la voz no para, 238 palabras por minuto.",
  {"tipo": "barras", "fondo": "claro", "p": {"titulo": "palabras por minuto", "cabecera": "Velocidad de la voz",
   "barras": [{"et": "anuncio", "v": 262}, {"et": "datos", "v": 238, "dest": 1}, {"et": "charla (aprox.)", "v": 150}],
   "med_et": "el de datos", "med": "238", "pie": "charla normal: valor aproximado"},
   "pasos": {"etapas": ["CIFRAS", "VOZ", "RECUADRO"], "activo": 1, "y": 470}}, {"med": "238"}, ["238"]),
 ("Tres: la cifra no se agranda, se marca con un recuadro.",
  {"tipo": "portatil", "fondo": "claro", "p": {"app": "Titular", "titulo": "Palabra estrella", "filas": ["recuadro rosa", "borde del acento",
   "tiradores en las esquinas", "sin agrandar"], "boton": "Marcar", "chip": "3 · recuadro"}}, {"boton": "recuadro."}, ["recuadro."]),
 ("Y la música suena todo el rato, 24 decibelios por debajo.",
  {"tipo": "suelo", "fondo": "oscuro", "p": {"valor": 24.4, "decimales": 1, "sufijo": " dB", "chip": "bajo la voz", "izq": "MÚSICA · 100 % DEL TIEMPO"}},
  {"n": "24"}, ["24"]),
 ("Curioso: fue el que menos comentarios tuvo. 197 frente a 517.",
  {"tipo": "posts", "fondo": "claro", "p": {"y": 560, "pildora": "más likes", "pildora_y": 1330,
   "a": {"nombre": "Reel de datos", "usuario": "52 s · estudio", "texto": "Un dato que no esperabas", "cab": "Lo que enseña",
         "filas": [["0:03", "contador", 0], ["0:11", "porcentaje", 0], ["0:21", "precio", 0], ["0:39", "verdad incómoda", 0]], "likes": "973", "resp": "197 coment."},
   "b": {"nombre": "Reel problema", "usuario": "72 s · anuncio", "texto": "La máquina que lo hace por ti", "cab": "Lo que enseña",
         "chips": ["Promesa", "Dolor", "Máquina", "Precio", "Consejo", "Comenta"], "likes": "518", "resp": "517 coment."}},
   "nota": dict(NOTA, y=1460)}, {"pildora": "197"}, ["197"]),
 ("Comenta DATOS y te paso la plantilla.",
  {"tipo": "final", "fondo": "claro", "p": {"palabra": "DATOS", "sub": "vídeos hechos con código"}}, {"palabra": "DATOS"}, ["DATOS"]),
]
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
        "tema": {"acento": "#B842AC", "claro": "#F2F3EF", "oscuro": "#0F0E0F"}, "duracion": fin, "estrellas": estrellas, "escenas": escenas}
json.dump(words, open(D / "palabras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(plan, open(D / "plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(words), "palabras ·", fin, "s ·", [(e["tipo"], words[e["desde"]]["s"]) for e in escenas])
