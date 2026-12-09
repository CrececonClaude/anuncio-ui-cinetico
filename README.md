# anuncio-ui-cinetico

Una skill para Claude Code que hace **Reels verticales sin cara en estilo «anuncio de interfaz cinético»**: voz rápida,
titular palabra a palabra arriba con palabras clave gigantes en color, una tarjeta de interfaz animada por frase sobre
fondos claro/oscuro que se alternan, transiciones de **cubos 3D (three.js)**, música tensa hecha en código y un cierre
«comenta PALABRA». Todo gratis en tu ordenador y renderizado con [HyperFrames](https://hyperframes.dev).

El estilo se midió con [reverse-video](https://github.com/kelano86/reverse-video) sobre tres reels que funcionan
(46 cortes/min, 262 palabras/min, subtítulos de 3 palabras, música a −24,7 dB bajo la voz, −14 LUFS) y luego se
reconstruyó con código propio: ni sus vídeos, ni su música, ni sus textos.

## Instalar

1. Instala [HyperFrames](https://hyperframes.dev) (`npx hyperframes`), ffmpeg y Python con numpy, scipy y soundfile.
2. Voz gratis: [Voicebox](https://voicebox.sh). Para alinear palabras: faster-whisper (o la skill reverse-video).
3. Copia esta carpeta a `~/.claude/skills/anuncio-ui-cinetico`.
4. Pídele a Claude: *«hazme un vídeo como los de getripping para anunciar …»*.

## Contenido

- `SKILL.md`: los pasos, las fórmulas medidas y las trampas que encontramos.
- `scripts/construir.py`: genera el proyecto HyperFrames (14 tipos de tarjeta, titular cinético, cortes).
- `scripts/extras_dato.py`: piezas sueltas de cada plano dato (línea de pasos, chips y avatares, nota).
- `scripts/tarjetas_dato.py`: tarjetas de la variante dato (mapa de cuadritos, contador, barras, anillo, factura, posts en HTML; suelo de puntos, esfera de puntos, portátil y móvil en three.js).
- `scripts/voxeles.py`: la capa three.js (transición de cubos 3D, partículas, barrido glitch).
- `scripts/musica.py`: música y pops hechos en código. `scripts/voz.py`: voz con Voicebox.
- `scripts/alinear.py`: alinea el guion con los tiempos de Whisper. `scripts/acelerar.py`: sube el ritmo de la voz.
- `scripts/three/`: three.js r187 (MIT, © three.js authors).
- `references/`: el estilo medido de las tres variantes (anuncio, problema→solución, dato).
- `examples/video01-anima-codigo/`: guion y plan del vídeo de ejemplo.

Las rutas de `SKILL.md` son las de nuestro PC (Windows, disco E:); cámbialas por las tuyas.
