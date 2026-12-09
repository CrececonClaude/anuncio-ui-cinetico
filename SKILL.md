---
name: anuncio-ui-cinetico
description: Make vertical faceless Reels in the "kinetic UI ad" style reverse-engineered from getripping (Ripping) - a fast voice-over, a word-by-word headline at the top with oversized accent "hero words", one animated UI card per sentence on alternating light/dark grounds, pixel-grid transitions, a tense code-made music bed and a "comment WORD" CTA. Spanish by default, free local voice (Voicebox 17c), rendered with HyperFrames. Use when the user asks for "un vídeo como los de getripping/Ripping", "anuncio con tarjetas de interfaz", "vídeo estilo producto SaaS", "hazme otro como el de anima-codigo", or to promote a tool, skill, app or product with this look; also for the stat-explainer variant ("vídeo de datos como el del 2,9 %").
---

# Anuncio UI cinético

Recrea el **estilo** (no el contenido, ni la marca, ni el logo) de tres reels de getripping analizados con
`reverse-video` el 2026-12-08: `E:\VIDEOS INSTA\reverse-DgbXfmGq7Pv\teardown.md` (anuncio),
`reverse-DgDxUhSDFwc` (problema → solución) y `reverse-Df2sT31ibFh` (dato). Las cifras de cada uno están en
`references/style-*.json`. El primer vídeo hecho con esto está en
`E:\VIDEOS INSTA\estilo-ripping\video01-anima-codigo\` (plan en `examples/`).

`SK` = la carpeta de esta skill. Python: `E:/claude-skills/anima-codigo/.venv/Scripts/python.exe -I -X utf8`
(tiene numpy, scipy, soundfile). Whisper: el venv de reverse-video (`E:/claude-skills/reverse-video/.venv`).
Variables siempre: `TEMP=E:/tmp TMP=E:/tmp npm_config_cache=E:/cache/npm NODE_OPTIONS=--use-system-ca`
(C: casi lleno; HTTPS interceptado).

## Cómo lo quiere el usuario (por defecto, aprobado el 2026-12-09)

Así es como debe salir, salvo que pida otra cosa (modelo: `examples/video03-3d-40s/`, su `planos.jpg`):
- **Cambio de plano cada 2-3 s** (16 planos en 40 s). Un plano por frase corta de 5-7 palabras.
- **Mucho 3D**: unos 2 de cada 3 planos con piezas three.js (`mapa3d`, `barras3d`, `anillo3d`, `suelo`, `esfera`,
  `portatil`, `movil`); el texto largo (tablas, factura, posts) en HTML.
- **Planos densos**: tarjeta + `chips`/avatares/`pasos`/`nota` alrededor, como el original.
- Variante `dato`: recuadro con tiradores, fundido con desenfoque, papel milimetrado, alterna claro/oscuro.
- Cifras reales (o marcadas como aproximadas o ilustrativas). Sin voz si lo pide: tiempos inventados + música.

## Lo que define el estilo (no lo pierdas)

1. Titular cinético arriba (y≈250 px de 1920), palabra a palabra, en bloques de ≤3 palabras. Las palabras que vienen
   se ven en gris fantasma (opacidad 0,16) y se encienden al decirlas. Las **palabras estrella** (producto, cifra,
   remate) saltan a 2,3x en el color de acento y en ~0,33 s se encogen a su sitio, con el resto del bloque atenuado.
2. Una **tarjeta de interfaz por frase**, que ilustra literalmente lo que dice la voz y anima sus partes en la palabra
   que toca (checks, agujas, contadores, barras).
3. Fondo **claro ↔ oscuro** que alterna entre escenas: claro con cuadrícula suave; oscuro con resplandor del acento.
   Un solo color de acento por vídeo, todo lo demás gris.
4. **Transición de píxeles** (cuadros de 90 px, ~0,3 s) en cada cambio de fondo, más cuadritos flotando siempre.
5. Cortes **al empezar una palabra** (el plan los fija por índice de palabra), push-in lento de cámara (≈1,5 %/s)
   y algún punch-in ×1,08 en una palabra clave.
6. Voz rápida y continua, música electrónica tensa a ~−25 dB bajo la voz (sin ducking), un hueco de música de
   ~0,8 s en el giro del guion, «pops» suaves en algunas palabras estrella. Mezcla a −14 LUFS.
7. Cierre: logo + marca + caja de comentario que escribe la PALABRA del CTA.

## Pasos

1. **Guion** (en español, del usuario o redactado con una de las fórmulas de abajo). Enséñalo y **confírmalo antes
   de la voz**. Si el usuario da el texto, va palabra por palabra.
2. **Carpeta** `E:\VIDEOS INSTA\estilo-ripping\videoNN-<tema>\` con `lineas.json` (una frase por elemento).
3. **Voz** (Voicebox 17c, gratis, GPU). No uses la GPU si ComfyUI tiene cola (`curl -s 127.0.0.1:8188/queue`).
   Arranca el servidor con `bash E:/Apps/voicebox/arrancar-servidor.sh` (en segundo plano) y luego:
   `PY $SK/scripts/voz.py <carpeta> --perfil "17c VOZ DEL VIDEO" --instruct "Cool, confident and self-assured product announcement. Brisk, energetic pace, crisp delivery, short pauses only, never slow." --pausa 0.12`
   (unas 14 frases tardan ~15 min). **Para el servidor al acabar** (proceso `voicebox-server-cuda`) para liberar la GPU.
4. **Tiempos por palabra** en CPU con faster-whisper medium (`language="es"`, `word_timestamps=True`) → `palabras.json`.
   Después `PY $SK/scripts/alinear.py <carpeta>` pone el texto exacto del guion sobre esos tiempos y avisa si la
   voz se comió alguna palabra. Si se la comió, regenera esa frase o quita la palabra del titular, y díselo al usuario.
5. **Plan** `plan.json` (mira `examples/video01-anima-codigo/plan.json`): `marca`, `tema.acento`, `estrellas`
   (índices de palabra), `pops_s`, `huecos_s`, `assets` y `escenas`. Cada escena tiene `tipo`, `fondo`
   (claro/oscuro), `desde` (índice de palabra donde corta), `marcas` (nombre → índice de palabra para las
   animaciones internas), `punch` opcional y `p` (textos de la tarjeta). Las escenas alternan fondo casi siempre.
   Tipos de tarjeta: `producto`, `telefono` (vídeo real dentro de un móvil: la prueba), `ceros`, `codigo`,
   `lista`, `gauges`, `capas`, `ojos`, `onda`, `voz`, `formatos`, `precio`, `trato`, `final`. Para un tipo nuevo,
   añade una función `c_<tipo>(p, t, d, P)` en `construir.py` que devuelva (html, css, js).
6. **Música + mezcla**: `PY $SK/scripts/musica.py <carpeta>` y luego
   `ffmpeg -i mezcla_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=7 -ar 48000 mezcla.wav`.
7. **Construir**: `PY $SK/scripts/construir.py <carpeta>` → `<carpeta>/comp/` (HyperFrames: una sub-composición
   por escena + `titular` + `pixeles`).
8. **Comprobar**: en `comp/`, `npx --yes hyperframes@latest check --json` (sin errores; los avisos de zona segura y
   contraste se valoran) y `snapshot --at <tiempos>` para mirar fotogramas antes de renderizar.
9. **Renderizar**: `npx --yes hyperframes@latest render -f 30 -o <carpeta>/<nombre>.mp4` (unos minutos).
10. (Opcional) Mide el resultado con `reverse-video` y compáralo con `references/style-anuncio.json`.

## Fórmulas de guion (palabras nuevas, nunca las suyas)

**Anuncio** (50-60 s): Gancho «Esta [herramienta] hace [tarea] por ti, y [esto que ves] lo hizo ella» → Prueba
(cifra o demostración real, antes de 5 s) → Alcance «[paso], [paso], [paso]. Todo.» → Giro «[lo obvio] no es lo
difícil; lo difícil es [el problema real]» → Mecanismo → Objeciones «¿No quieres [miedo]? No hace falta» →
Coste/extra → CTA «Tú pones [X], ella pone [Y]. Comenta [PALABRA] y te la mando.»

**Problema → solución** (60-70 s): promesa → dolor del público → «pero [creencia] no funciona; [verdad], sí» →
«aquí está la máquina» → mecanismo → nombre del producto tarde → un consejo gratis → CTA.

**Dato** (50 s, el de más likes): pregunta escéptica → «analizamos [N]; solo [n] lo lograron: un [x] %» → «todos
tenían 3 cosas en común» → uno, dos, tres con cifra → «lo que nadie quiere oír: [dato contraintuitivo]» →
«no es [X], es [Y]» → CTA. Variante visual: menos cortes (~2,5 s por plano), la palabra clave se resalta con
un recuadro en vez de agrandarse, y fondo de papel milimetrado. Las cifras tienen que ser reales o ir marcadas
como ilustrativas.

## Reglas

- Nunca copies su marca, su logo, sus frases ni su producto. El acento, la marca y el logo son los del usuario.
- No inventes pruebas: la «prueba» es una cifra real del usuario o un vídeo real suyo dentro del móvil.
- Voz y textos en español, tal cual los aprueba el usuario. Una sola toma de voz; nada de créditos de pago sin
  preguntar.
- Entrega primero el vídeo; las mejoras menores de QA, después.

## Diferencias conocidas con el original (v1, 2026-12-08)

- Ritmo: el original hace ~46 cortes/min con planos de 1 s. La v1 hace ~15 escenas por minuto más punch-ins y
  cambios de titular, porque la voz 17c es más lenta (~150 ppm frente a 260). Para acercarse, parte cada escena
  en dos encuadres o acelera la voz.
- Fuente: Outfit 700 con tracking −0,035 em (va incluida en HyperFrames). El original parece Satoshi o General Sans,
  pero es un parecido, no está confirmado.
- La transición de píxeles cubre ~60 % de la pantalla durante ~0,3 s. La del original además «monta» la tarjeta
  nueva por cuadros.


## Variante «dato» (como el reel del 2,9 %): tarjetas de datos
`scripts/tarjetas_dato.py` y `scripts/extras_dato.py` (se cargan solos en construir.py). En el plan:
`"variante": "dato"` (o `"estrella": "caja"`). Con eso, construir.py hace lo que mide el original:
- las palabras estrella llevan un **recuadro con tiradores** en dos esquinas, que se dibuja de izquierda a derecha;
- titular más pequeño (`"titular_px": 68`) y palabras por decir en gris medio (`"fantasma"`, 0,34);
- papel milimetrado fino (`"cuadricula"`, 45 px), acento `#B842AC` sobre `#F2F3EF` / `#0F0E0F`;
- **fundido con desenfoque** en cada corte en vez de píxeles, y **sin cubos flotando**;
- sombra de tarjeta con un toque del acento.

**Densidad (lo que más lo acerca al original):** cada plano lleva la tarjeta principal y, además, 2 o 3 piezas
sueltas. Se ponen en la escena, al lado de `tipo` (no dentro de `p`):
- `"pasos": {"etapas": ["GUION","VOZ","MONTAJE"], "activo": 2, "y": 470, "num": true}`: línea con puntos y el
  número grande del paso («uno, dos, tres» del guion).
- `"chips": [{"t": "solo creadores", "estilo": "oscuro|acento|claro|suave|avatar", "sub": "Madrid", "x": 120,
  "y": 560, "at": "marca o segundos", "grande": false}]`: píldoras y avatares con nombre alrededor de la tarjeta.
- `"nota": "Valores ilustrativos"` (o `{"t", "x", "y"}`): obligatoria si las cifras son de ejemplo.
Hoja de planos de la demo medida con reverse-video: `examples/demo-dato/planos.jpg` (10 planos, ~2,6 s cada uno; el
original hace 21 planos de 2,5 s). Para comparar el tuyo, copia el render como `video.mp4` en una carpeta y pasa
`measure.py <carpeta> --stems off --ocr off` de reverse-video: deja `img/shots_01.jpg`.

Tipos (parámetros en `p`):
- `mapa`: país hecho de cuadritos (península ibérica por defecto, `forma` = polígono 0..1) inclinado en 3D, se llena
  del centro afuera; `pines` [{x,y,ini,et}], `leyenda`, `fuente`.
- `contador`: app con pestañas (`pestanas`), cifra que sube (`n`, `sep`) con recuadro y barra, y tabla (`columnas`,
  `filas`; en una celda `@Nombre` pone avatar y `#B2B` una etiqueta); `pie`, `pie_der`.
- `posts`: dos publicaciones lado a lado, la buena resaltada (`a`, `b`: `nombre`, `usuario`, `texto`, `filas`
  [[hora, texto, mal]] o `chips`, `likes`, `resp`) y `pildora` debajo («problema» frente a «funciones»).
- `barras`: barras que crecen, una `dest` con etiqueta `med` resaltada.
- `anillo`: anillo a la izquierda (`pct`, `sub`) y a la derecha píldora grande (`badge`), `leyenda` [[texto, 1|0]] y
  barra (`nota_barra`); debajo, `clientes` [{t, sub, v, pie}] (los vacíos salen como «esperando»).
- `factura`: logo y `de`/`de_sub`, `numero`, bloque «facturar a» resaltado (`para`, `para_sub`), `lineas`, `total`,
  `sello`, `estado`, y `flujo` [[estado, detalle]] (enviada → abierta → pagada) debajo.

**Piezas three.js** (3D de verdad, con luz, niebla y profundidad; cada una pinta su propio canvas WebGL desde el
tiempo del vídeo, así que cada render sale idéntico; `construir.py` copia `scripts/three/` a `comp/lib/` solo si
el plan usa alguna):
- `suelo`: cifra gigante (`valor`, `decimales`, `sufijo`) sobre miles de puntos en 3D con la cámara volando por
  encima, cuadritos de acento que se encienden con halo y niebla al fondo; `chip`, `izq`.
- `esfera`: cifra con recuadro a la izquierda (`n`, `sep`, `etiqueta`, `chip`) y una bola de puntos que gira
  (`puntos`, `radio`, `x`, `y`), como la del «13,000»; `minis` [[etiqueta, valor]] opcionales debajo.
- `portatil`: portátil 3D que se abre, con la app dibujada en la pantalla como textura (`app`, `titulo`, `filas`,
  `boton`); `chip` debajo (`chip_y` para moverlo). Marcas `f0`, `f1`… y `boton`.
- `movil`: móvil 3D que gira un poco, con mensajes de chat que aparecen (`filas`, alternando ellos/tú).
- `mapa3d`: cubos 3D que suben del suelo en ola y forman una figura (`forma`: polígono 0..1, la península por
  defecto, o `"play"`); `columnas`, `relieve`, `inclina`; opcional `cifra` grande con recuadro.
- `barras3d`: barras 3D con luz que crecen, la `dest` en acento, con valor y nombre en HTML que siguen a cada barra
  mientras la cámara gira (`barras` [{et, v, dest}], `titulo`, `dec`, `sufijo`).
- `anillo3d`: anillo (toro) 3D que se llena hasta `pct`, inclinado y girando, con la cifra en el centro, `sub` y `badge`.
Ejemplos sin voz de 40 s: `examples/video02-datos-40s/` (10 planos, cifras reales de los 3 reels) y
`examples/video03-3d-40s/` (16 planos de ~2,5 s, 11 en 3D). Cada uno trae `hacer_plan.py`, que escribe el guion,
unos tiempos de palabra inventados (sin voz) y el plan; música: `musica.base()` normalizada a −16 LUFS.
Las tarjetas con mucho texto (contador, factura, tablas, chat plano, código) siguen en HTML: el texto sale nítido y
se cambia fácil; en el original también son planas.
Marcas de tiempo opcionales por tarjeta (`n`, `caja`, `pin0`, `med`, `badge`, `sello`…). Ejemplo y fotogramas en
`examples/demo-dato/`. Las cifras de un vídeo de datos tienen que ser reales y con fuente.
