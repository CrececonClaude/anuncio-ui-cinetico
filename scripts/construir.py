"""Construye un proyecto HyperFrames con el estilo «anuncio de interfaz cinética» (getripping) a partir de:
  <carpeta>/palabras.json  tiempos por palabra de la voz (de voz.py / Whisper)
  <carpeta>/plan.json      escenas, palabras estrella, colores y marca
  <carpeta>/mezcla.wav     audio final (voz + música + pops), y assets opcionales (vídeo de prueba)
Escribe <carpeta>/comp/ (index.html, compositions/*.html, assets/).

uso: python construir.py <carpeta>
"""
import json, re, shutil, sys, html
from pathlib import Path

W, H = 1080, 1920
FPS = 30


def esc(s):
    return html.escape(str(s), quote=True)


# ---------------------------------------------------------------- tarjetas
# Cada tarjeta devuelve (html, css, js). `t` = tiempos locales (s) de las marcas de la escena; `d` = duración.
# Las ids llevan el prefijo de la escena (p) para que sean únicas en la página montada.

CARD_CSS = """
.card{position:absolute;background:var(--card);border-radius:34px;box-shadow:0 30px 80px rgba(0,0,0,.14),0 2px 0 rgba(255,255,255,.6) inset;border:1.5px solid var(--line);color:var(--ink);font-family:Outfit,sans-serif}
.lab{font-family:'JetBrains Mono',monospace;font-size:24px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}
.chip{display:inline-block;padding:10px 22px;border-radius:999px;background:var(--chip);color:var(--ink);font-size:30px;font-weight:600;margin:6px}
.acc{color:var(--accent)}
.row{display:flex;align-items:center;gap:22px}
"""


def c_producto(p, t, d, P):
    chips = "".join(f'<span class="chip" id="{p}-ch{i}">{esc(c)}</span>' for i, c in enumerate(P.get("chips", [])))
    thumbs = "".join(f'<div class="thumb" id="{p}-th{i}"><div class="play">▶</div><div class="tl">{esc(x)}</div></div>' for i, x in enumerate(P.get("cola", ["Episodio 1", "Episodio 2", "Episodio 3"])))
    h = f"""
<div class="card" id="{p}-card" style="left:150px;top:640px;width:780px;padding:40px 40px">
  <div class="row"><div class="logo" id="{p}-logo">✦</div><div><div style="font-size:52px;font-weight:700">{esc(P.get('nombre','skill'))}</div>
  <div class="lab">{esc(P.get('sub','skill para Claude'))}</div></div><div class="badge" id="{p}-badge">GRATIS</div></div>
  <div style="margin-top:26px">{chips}</div>
</div>
<svg id="{p}-wire" style="position:absolute;left:0;top:0" width="{W}" height="{H}"><path id="{p}-path" d="M540 1030 L540 1110 L240 1110 L240 1170 M540 1110 L540 1170 M540 1110 L840 1110 L840 1170" stroke="var(--accent)" stroke-width="6" fill="none" stroke-linecap="round"/></svg>
<div style="position:absolute;left:110px;top:1170px;width:860px;display:flex;gap:30px">{thumbs}</div>"""
    css = f"""
#{p}-card .logo{{width:96px;height:96px;border-radius:26px;background:var(--accent);color:#fff;font-size:56px;display:flex;align-items:center;justify-content:center}}
#{p}-card .badge{{margin-left:auto;background:var(--accent);color:#fff;font-weight:700;font-size:26px;padding:8px 18px;border-radius:12px}}
.thumb{{flex:1;height:420px;border-radius:26px;background:var(--card);border:1.5px solid var(--line);box-shadow:0 20px 50px rgba(0,0,0,.1);position:relative;overflow:hidden}}
.thumb .play{{position:absolute;left:50%;top:42%;transform:translate(-50%,-50%);width:90px;height:90px;border-radius:50%;background:var(--chip);color:var(--accent);font-size:40px;display:flex;align-items:center;justify-content:center}}
.thumb .tl{{position:absolute;bottom:22px;left:0;right:0;text-align:center;font:600 26px Outfit;color:var(--muted)}}"""
    n = len(P.get("chips", []))
    js = f"""
tl.fromTo('#{p}-card',{{y:60,opacity:0}},{{y:0,opacity:1,duration:.35,ease:'power3.out'}},0.05);
tl.fromTo('#{p} .chip',{{scale:.6,opacity:0}},{{scale:1,opacity:1,duration:.25,ease:'back.out(2)',stagger:.08}},{t.get('chips',0.4)});
tl.fromTo('#{p}-path',{{strokeDasharray:1400,strokeDashoffset:1400}},{{strokeDashoffset:0,duration:.5,ease:'power2.inOut'}},{t.get('cola',0.9)});
tl.fromTo('#{p} .thumb',{{y:80,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out',stagger:.12}},{t.get('cola',0.9)}+.25);
tl.fromTo('#{p}-badge',{{scale:2,opacity:0}},{{scale:1,opacity:1,duration:.3,ease:'back.out(3)'}},{t.get('gratis',0.3)});"""
    return h, css, js


def c_telefono(p, t, d, P):
    h = f"""
<div id="{p}-phone" style="position:absolute;left:255px;top:560px;width:570px;height:1100px;border-radius:70px;background:#0c0c0d;box-shadow:0 40px 100px rgba(0,0,0,.45);padding:22px">
  <div style="position:absolute;inset:22px;border-radius:52px;overflow:hidden;background:#000">
    <video id="{p}-vid" class="clip" data-start="0" data-duration="{d:.3f}" data-media-start="{P.get('desde',0)}" muted playsinline src="assets/{esc(P['video'])}" style="width:100%;height:100%;object-fit:cover"></video>
  </div>
  <div style="position:absolute;top:40px;left:50%;transform:translateX(-50%);width:160px;height:40px;border-radius:20px;background:#0c0c0d"></div>
</div>
<div class="card" id="{p}-tag" style="left:620px;top:1500px;padding:22px 30px"><div class="lab">hecho con</div><div style="font:700 36px Outfit" class="acc">{esc(P.get('tag','código'))}</div></div>"""
    js = f"""
tl.fromTo('#{p}-phone',{{y:120,rotation:-4,opacity:0}},{{y:0,rotation:0,opacity:1,duration:.45,ease:'power3.out'}},0.02);
tl.fromTo('#{p}-tag',{{scale:.5,opacity:0}},{{scale:1,opacity:1,duration:.3,ease:'back.out(2.5)'}},{t.get('tag',0.6)});"""
    return h, "", js


def c_ceros(p, t, d, P):
    items = P.get("items", [])
    rows = "".join(f"""<div class="card zr" id="{p}-z{i}" style="left:150px;top:{660+i*220}px;width:780px;padding:34px 40px"><div class="row">
<div class="zico">{esc(ic)}</div><div style="font:600 44px Outfit">{esc(tx)}</div><div class="zx" id="{p}-x{i}">0</div></div>
<div class="strike" id="{p}-s{i}"></div></div>""" for i, (ic, tx) in enumerate(items))
    css = f""".zico{{width:84px;height:84px;border-radius:22px;background:var(--chip);display:flex;align-items:center;justify-content:center;font-size:44px}}
.zx{{margin-left:auto;font:800 64px Outfit;color:var(--accent)}}
.strike{{position:absolute;left:30px;right:30px;top:50%;height:8px;border-radius:4px;background:#E5484D;transform-origin:left center}}"""
    js = "".join(f"""
tl.fromTo('#{p}-z{i}',{{x:-80,opacity:0}},{{x:0,opacity:1,duration:.3,ease:'power3.out'}},{t.get(f'i{i}',0.2+i*0.6)});
tl.fromTo('#{p}-s{i}',{{scaleX:0}},{{scaleX:1,duration:.22,ease:'power2.in'}},{t.get(f'i{i}',0.2+i*0.6)}+.3);
tl.fromTo('#{p}-x{i}',{{scale:2.4}},{{scale:1,duration:.3,ease:'back.out(2)'}},{t.get(f'i{i}',0.2+i*0.6)}+.3);""" for i in range(len(items)))
    return rows, css, js


def c_codigo(p, t, d, P):
    lines = P.get("lineas", [])
    body = "".join(f'<div class="cl" id="{p}-l{i}"><span class="ln">{i+1:02d}</span>{ln}</div>' for i, ln in enumerate(lines))
    h = f"""<div class="card" id="{p}-ed" style="left:90px;top:620px;width:900px;padding:0;overflow:hidden;background:#1d1f22;border-color:#33363a">
<div style="padding:22px 30px;border-bottom:1.5px solid #33363a" class="row"><span class="dot" style="background:#ff5f57"></span><span class="dot" style="background:#febc2e"></span><span class="dot" style="background:#28c840"></span><span class="lab" style="margin-left:18px;color:#8a8f96">{esc(P.get('archivo','ep01.py'))}</span></div>
<div style="padding:26px 30px">{body}</div></div>
<div class="card" id="{p}-pct" style="left:560px;top:1430px;padding:26px 36px"><div class="lab">código</div><div style="font:800 96px Outfit" class="acc"><span id="{p}-n">0</span>%</div></div>"""
    css = f""".dot{{width:22px;height:22px;border-radius:50%;display:inline-block}}
.cl{{font:500 30px 'JetBrains Mono',monospace;color:#d7dae0;line-height:1.7;white-space:pre}}
.cl .ln{{color:#5c6370;margin-right:26px}} .cl .k{{color:var(--accent)}} .cl .s{{color:#98c379}} .cl .f{{color:#61afef}}"""
    js = f"""
tl.fromTo('#{p}-ed',{{y:60,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.02);
tl.fromTo('#{p} .cl',{{opacity:0,x:-20}},{{opacity:1,x:0,duration:.12,stagger:.11}},0.2);
tl.fromTo('#{p}-pct',{{scale:.5,opacity:0}},{{scale:1,opacity:1,duration:.3,ease:'back.out(2.5)'}},{t.get('pct',0.5)});
tl.fromTo('#{p}-n',{{innerText:0}},{{innerText:100,duration:.6,ease:'power2.out',snap:{{innerText:1}}}},{t.get('pct',0.5)});"""
    return h, css, js


def c_lista(p, t, d, P):
    items = P.get("items", [])
    rows = "".join(f'<div class="li" id="{p}-i{i}"><div class="ck" id="{p}-k{i}">✓</div><span>{esc(x)}</span><span class="st" id="{p}-st{i}">listo</span></div>' for i, x in enumerate(items))
    h = f"""<div class="card" id="{p}-c" style="left:130px;top:600px;width:820px;padding:36px 44px"><div class="lab">{esc(P.get('titulo','lo que hace'))}</div><div style="margin-top:18px">{rows}</div></div>"""
    css = f""".li{{display:flex;align-items:center;gap:26px;font:600 46px Outfit;padding:18px 0;border-bottom:1.5px solid var(--line);color:var(--muted)}}
.ck{{width:60px;height:60px;border-radius:50%;border:3px solid var(--line);display:flex;align-items:center;justify-content:center;font-size:34px;color:var(--line)}}
.st{{margin-left:auto;font:500 24px 'JetBrains Mono';text-transform:uppercase;letter-spacing:.1em;color:var(--accent);opacity:0}}"""
    js = f"tl.fromTo('#{p}-c',{{y:60,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.02);"
    for i in range(len(items)):
        at = t.get(f"i{i}", 0.3 + i * 0.4)
        js += f"""
tl.fromTo('#{p}-i{i}',{{color:'var(--muted)'}},{{color:'var(--ink)',duration:.12}},{at});
tl.fromTo('#{p}-k{i}',{{backgroundColor:'rgba(0,0,0,0)',color:'#9AA09E',scale:.7}},{{backgroundColor:'var(--accent)',color:'#fff',scale:1,duration:.25,ease:'back.out(3)'}},{at});
tl.fromTo('#{p}-st{i}',{{opacity:0,x:20}},{{opacity:1,x:0,duration:.2}},{at}+.05);"""
    return h, css, js


def c_gauges(p, t, d, P):
    gs = P.get("gauges", [])
    out = ""
    for i, g in enumerate(gs):
        x = 110 + i * 450
        out += f"""<div class="card" id="{p}-g{i}" style="left:{x}px;top:760px;width:410px;padding:30px 30px 36px;text-align:center">
<div class="lab">dificultad</div><div style="font:700 40px Outfit;margin:10px 0 6px">{esc(g['nombre'])}</div>
<svg width="350" height="200" viewBox="0 0 350 200"><path d="M30 180 A145 145 0 0 1 320 180" stroke="var(--line)" stroke-width="22" fill="none" stroke-linecap="round"/>
<path id="{p}-arc{i}" d="M30 180 A145 145 0 0 1 320 180" stroke="{'#E5484D' if g.get('rojo') else 'var(--accent)'}" stroke-width="22" fill="none" stroke-linecap="round" stroke-dasharray="456" stroke-dashoffset="456"/>
<g id="{p}-nd{i}" style="transform-origin:175px 180px"><line x1="175" y1="180" x2="175" y2="58" stroke="var(--ink)" stroke-width="9" stroke-linecap="round"/><circle cx="175" cy="180" r="16" fill="var(--ink)"/></g></svg>
<div class="row" style="justify-content:space-between;font:600 24px Outfit;color:var(--muted);padding:0 20px"><span>fácil</span><span>difícil</span></div>
<div class="gres" id="{p}-r{i}" style="{'background:#E5484D' if g.get('rojo') else ''}">{esc(g['resultado'])}</div></div>"""
    css = f""".gres{{margin-top:18px;display:inline-block;padding:10px 24px;border-radius:999px;background:var(--accent);color:#fff;font:700 28px Outfit;opacity:0}}"""
    js = ""
    for i, g in enumerate(gs):
        at = t.get(f"g{i}", 0.2 + i * 0.8)
        frac = g.get("valor", 0.3)
        js += f"""
tl.fromTo('#{p}-g{i}',{{y:80,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},{0.05 + i*0.12});
tl.fromTo('#{p}-nd{i}',{{rotation:-90}},{{rotation:{-90 + 180*frac:.1f},duration:.7,ease:'back.out(1.6)'}},{at});
tl.fromTo('#{p}-arc{i}',{{strokeDashoffset:456}},{{strokeDashoffset:{456*(1-frac):.1f},duration:.7,ease:'power2.out'}},{at});
tl.fromTo('#{p}-r{i}',{{scale:.5,opacity:0}},{{scale:1,opacity:1,duration:.25,ease:'back.out(3)'}},{at}+.5);"""
    return out, css, js


def c_capas(p, t, d, P):
    cs = P.get("capas", [])
    out = '<div id="%s-stack" style="position:absolute;left:0;top:0;width:%dpx;height:%dpx;perspective:1800px">' % (p, W, H)
    for i, c in enumerate(cs):
        out += f"""<div class="card ly" id="{p}-c{i}" style="left:190px;top:{820}px;width:700px;height:420px;padding:30px 36px;z-index:{10-i}">
<div class="lab">capa {i+1}</div><div style="font:700 48px Outfit;margin-top:8px">{esc(c)}</div><div class="lybar" id="{p}-b{i}"></div></div>"""
    out += "</div>"
    css = f""".ly{{background:linear-gradient(160deg,var(--card),var(--chip))}}
.lybar{{position:absolute;left:36px;right:36px;bottom:36px;height:14px;border-radius:7px;background:var(--accent);transform-origin:left;transform:scaleX(0)}}"""
    js = ""
    n = len(cs)
    for i in range(n):
        at = t.get(f"c{i}", 0.3 + i * 0.5)
        y = -330 + i * 230
        js += f"""
tl.fromTo('#{p}-c{i}',{{y:0,rotationX:55,z:0,opacity:{1 if i==0 else 0}}},{{y:{y},rotationX:55,z:{-i*30},opacity:1,duration:.5,ease:'power3.out'}},{max(0.05, at-0.15)});
tl.fromTo('#{p}-b{i}',{{scaleX:0}},{{scaleX:1,duration:.4,ease:'power2.out'}},{at});"""
    return out, css, js


def c_ojos(p, t, d, P):
    h = f"""<div class="card" id="{p}-c" style="left:140px;top:640px;width:800px;height:820px;padding:0;overflow:hidden;background:radial-gradient(circle at 50% 40%,var(--chip),var(--card))">
<div id="{p}-face" style="position:absolute;left:150px;top:200px;width:500px;height:420px;border-radius:50% 50% 46% 46%;background:var(--accent);box-shadow:inset -30px -40px 0 rgba(0,0,0,.15),0 0 0 10px rgba(255,255,255,.15)">
 <div class="eye" style="left:90px"><div class="pu" id="{p}-p0"></div><div class="lid" id="{p}-l0"></div></div>
 <div class="eye" style="left:280px"><div class="pu" id="{p}-p1"></div><div class="lid" id="{p}-l1"></div></div>
</div><div class="lab" style="position:absolute;bottom:40px;left:0;right:0;text-align:center">{esc(P.get('pie','ojos expresivos · parpadeo · mirada'))}</div></div>"""
    css = f""".eye{{position:absolute;top:110px;width:130px;height:150px;border-radius:50%;background:#fff;overflow:hidden}}
.pu{{position:absolute;left:35px;top:45px;width:60px;height:70px;border-radius:50%;background:#16181b;box-shadow:inset 12px -10px 0 0 #2b2f35}}
.pu::after{{content:'';position:absolute;left:12px;top:10px;width:18px;height:18px;border-radius:50%;background:#fff}}
.lid{{position:absolute;left:0;top:0;width:100%;height:100%;background:var(--accent);filter:brightness(.85);transform-origin:top;transform:scaleY(0)}}"""
    js = f"""
tl.fromTo('#{p}-c',{{scale:.9,opacity:0}},{{scale:1,opacity:1,duration:.35,ease:'power3.out'}},0.02);
tl.fromTo('#{p} .pu',{{x:0,y:0}},{{x:28,y:-6,duration:.25,ease:'power2.out'}},{t.get('mira',0.6)});
tl.to('#{p} .pu',{{x:-26,y:4,duration:.25,ease:'power2.out'}},{t.get('mira',0.6)}+.5);
tl.fromTo('#{p} .lid',{{scaleY:0}},{{scaleY:1,duration:.06,ease:'power1.in',yoyo:true,repeat:1}},{t.get('parpadeo',1.1)});
tl.fromTo('#{p}-face',{{scaleY:1,scaleX:1}},{{scaleY:1.06,scaleX:.96,duration:.15,yoyo:true,repeat:1,ease:'sine.inOut'}},{t.get('parpadeo',1.1)}-.05);"""
    return h, css, js


def c_onda(p, t, d, P):
    n = 36
    bars = "".join(f'<div class="bar" id="{p}-b{i}" style="left:{40 + i*22}px"></div>' for i in range(n))
    hits = P.get("golpes", 4)
    marks = "".join(f'<div class="hit" id="{p}-h{i}" style="left:{90 + i*(700//max(1,hits-1))}px">✦</div>' for i in range(hits))
    h = f"""<div class="card" id="{p}-c" style="left:110px;top:680px;width:860px;height:640px;padding:34px 40px;overflow:hidden">
<div class="row"><div class="lab">música · compuesta en código</div><div class="lab acc" style="margin-left:auto">120 BPM</div></div>
<div style="position:absolute;left:0;right:0;top:170px;height:300px">{bars}</div>
<div style="position:absolute;left:0;right:0;top:470px;height:80px;border-top:1.5px dashed var(--line)">{marks}</div>
<div class="lab" style="position:absolute;left:40px;bottom:34px">efectos</div></div>"""
    css = f""".bar{{position:absolute;bottom:0;width:14px;height:240px;border-radius:7px;background:var(--accent);transform-origin:bottom;opacity:.85}}
.hit{{position:absolute;top:16px;width:56px;height:56px;border-radius:50%;background:var(--ink);color:var(--card);display:flex;align-items:center;justify-content:center;font-size:28px}}"""
    # alturas deterministas por barra que «laten» a 120 BPM
    js = f"tl.fromTo('#{p}-c',{{y:60,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.02);\n"
    js += f"""(function(){{let s=7;const r=()=>((s=Math.imul(s^s>>>15,2246822507)+0x6D2B79F5|0)>>>0)/4294967296;
for(let i=0;i<{n};i++){{for(let k=0;k*0.25<{d:.2f};k++){{tl.fromTo('#{p}-b'+i,{{scaleY:.15+r()*.3}},{{scaleY:.3+r()*.7,duration:.12,ease:'power2.out',immediateRender:k==0}},k*0.25+(i%4)*0.01);}}}}}})();"""
    for i in range(hits):
        at = t.get(f"h{i}", 0.8 + i * 0.35)
        js += f"\ntl.fromTo('#{p}-h{i}',{{scale:0}},{{scale:1,duration:.25,ease:'back.out(3)'}},{at});"
    return h, css, js


def c_voz(p, t, d, P):
    n = 28
    bars = "".join(f'<div class="vb" id="{p}-v{i}" style="left:{i*24}px"></div>' for i in range(n))
    h = f"""<div class="card" id="{p}-c" style="left:130px;top:640px;width:820px;padding:40px 44px">
<div class="row"><div class="mic">🎙</div><div><div style="font:700 46px Outfit">{esc(P.get('titulo','Voz local'))}</div><div class="lab">{esc(P.get('sub','en tu ordenador'))}</div></div>
<div class="price" id="{p}-pr">0 €</div></div>
<div style="position:relative;height:200px;margin-top:40px;margin-left:30px">{bars}</div>
<div class="row" style="margin-top:20px;gap:14px"><span class="chip">sin nube</span><span class="chip">sin cuenta</span><span class="chip" style="background:var(--accent);color:#fff">gratis</span></div></div>"""
    css = f""".mic{{width:110px;height:110px;border-radius:30px;background:var(--chip);display:flex;align-items:center;justify-content:center;font-size:56px}}
.price{{margin-left:auto;font:800 80px Outfit;color:var(--accent)}}
.vb{{position:absolute;top:30px;width:12px;height:140px;border-radius:6px;background:var(--ink);opacity:.8;transform-origin:center}}"""
    js = f"""tl.fromTo('#{p}-c',{{y:60,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.02);
tl.fromTo('#{p}-pr',{{scale:2.2,opacity:0}},{{scale:1,opacity:1,duration:.3,ease:'back.out(2.5)'}},{t.get('gratis',0.8)});
(function(){{let s=11;const r=()=>((s=Math.imul(s^s>>>15,2246822507)+0x6D2B79F5|0)>>>0)/4294967296;
for(let i=0;i<{n};i++){{for(let k=0;k*0.15<{d:.2f};k++){{tl.fromTo('#{p}-v'+i,{{scaleY:.1+r()*.3}},{{scaleY:.2+r()*.8,duration:.08,immediateRender:k==0}},k*0.15);}}}}}})();"""
    return h, css, js


def c_formatos(p, t, d, P):
    h = f"""<div class="card" id="{p}-v" style="left:120px;top:640px;width:360px;height:640px;padding:28px;text-align:center"><div class="lab">9:16</div>
<div class="scr" style="height:430px"></div><div style="font:700 34px Outfit">Reels · Shorts</div></div>
<div class="card" id="{p}-h" style="left:520px;top:780px;width:440px;height:360px;padding:28px;text-align:center"><div class="lab">16:9</div>
<div class="scr" style="height:180px"></div><div style="font:700 34px Outfit">YouTube</div></div>
<div class="chip" id="{p}-both" style="position:absolute;left:390px;top:1340px;background:var(--accent);color:#fff;font-size:40px;padding:16px 36px">las dos</div>"""
    css = f""".scr{{margin:18px 0;border-radius:20px;background:linear-gradient(135deg,var(--accent),var(--chip));opacity:.85}}"""
    js = f"""tl.fromTo('#{p}-v',{{x:-120,opacity:0}},{{x:0,opacity:1,duration:.35,ease:'power3.out'}},{t.get('v',0.05)});
tl.fromTo('#{p}-h',{{x:120,opacity:0}},{{x:0,opacity:1,duration:.35,ease:'power3.out'}},{t.get('h',0.5)});
tl.fromTo('#{p}-both',{{scale:.4,opacity:0}},{{scale:1,opacity:1,duration:.3,ease:'back.out(3)'}},{t.get('both',1.0)});"""
    return h, css, js


def c_precio(p, t, d, P):
    rows = P.get("tachados", ["Créditos", "Suscripción"])
    r = "".join(f'<div class="pr" id="{p}-r{i}"><span>{esc(x)}</span><span class="pv">—</span><div class="strike" id="{p}-s{i}"></div></div>' for i, x in enumerate(rows))
    h = f"""<div class="card" id="{p}-c" style="left:130px;top:640px;width:820px;padding:40px 44px"><div class="lab">coste al mes</div>{r}
<div class="row" style="margin-top:30px"><div style="font:600 40px Outfit">Corre en</div><div class="chip" id="{p}-pc" style="background:var(--accent);color:#fff;font-size:40px">tu PC</div>
<div style="margin-left:auto;font:800 110px Outfit" class="acc" id="{p}-z">0 €</div></div></div>"""
    css = f""".pr{{position:relative;display:flex;font:600 48px Outfit;padding:24px 0;border-bottom:1.5px solid var(--line)}} .pr .pv{{margin-left:auto;color:var(--muted)}}
.strike{{position:absolute;left:-10px;right:-10px;top:50%;height:8px;border-radius:4px;background:#E5484D;transform-origin:left;transform:scaleX(0)}}"""
    js = f"tl.fromTo('#{p}-c',{{y:60,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.02);"
    for i in range(len(rows)):
        js += f"\ntl.fromTo('#{p}-s{i}',{{scaleX:0}},{{scaleX:1,duration:.25,ease:'power2.in'}},{t.get(f'r{i}',0.3+i*0.6)}+.2);"
    js += f"""
tl.fromTo('#{p}-pc',{{scale:.5,opacity:0}},{{scale:1,opacity:1,duration:.3,ease:'back.out(3)'}},{t.get('pc',1.4)});
tl.fromTo('#{p}-z',{{scale:2.4,opacity:0}},{{scale:1,opacity:1,duration:.3,ease:'back.out(2)'}},{t.get('pc',1.4)}+.2);"""
    return h, css, js


def c_trato(p, t, d, P):
    a, b = P.get("tu", ["Tú", "el dato"]), P.get("ella", ["La skill", "la animación"])
    h = f"""<div class="card" id="{p}-a" style="left:110px;top:760px;width:400px;height:420px;padding:36px;text-align:center"><div class="lab">{esc(a[0])}</div>
<div style="font:800 140px Outfit;margin:20px 0">📊</div><div style="font:700 44px Outfit">{esc(a[1])}</div></div>
<div class="card" id="{p}-b" style="left:570px;top:760px;width:400px;height:420px;padding:36px;text-align:center;background:var(--accent);color:#fff;border-color:transparent"><div class="lab" style="color:rgba(255,255,255,.8)">{esc(b[0])}</div>
<div style="font:800 140px Outfit;margin:20px 0">✦</div><div style="font:700 44px Outfit">{esc(b[1])}</div></div>
<div id="{p}-plus" style="position:absolute;left:490px;top:920px;width:100px;height:100px;border-radius:50%;background:var(--ink);color:var(--card);font:700 60px Outfit;display:flex;align-items:center;justify-content:center;z-index:5">+</div>"""
    js = f"""tl.fromTo('#{p}-a',{{x:-200,opacity:0}},{{x:0,opacity:1,duration:.35,ease:'power3.out'}},{t.get('a',0.05)});
tl.fromTo('#{p}-b',{{x:200,opacity:0}},{{x:0,opacity:1,duration:.35,ease:'power3.out'}},{t.get('b',0.8)});
tl.fromTo('#{p}-plus',{{scale:0}},{{scale:1,duration:.3,ease:'back.out(3)'}},{t.get('b',0.8)}+.2);"""
    return h, "", js


def c_final(p, t, d, P):
    word = P.get("palabra", "ANIMA")
    letters = "".join(f'<span class="lt" id="{p}-t{i}">{esc(ch)}</span>' for i, ch in enumerate(word))
    h = f"""<div id="{p}-logo" style="position:absolute;left:420px;top:500px;width:240px;height:240px;border-radius:66px;background:var(--accent);color:#fff;font-size:130px;display:flex;align-items:center;justify-content:center;box-shadow:0 40px 90px rgba(0,0,0,.2)">✦</div>
<div id="{p}-brand" style="position:absolute;left:0;right:0;top:770px;text-align:center;font:800 76px Outfit;color:var(--ink);letter-spacing:-.03em">{esc(P.get('marca','Crece con Claude'))}</div>
<div class="card" id="{p}-pf" style="left:150px;top:1300px;width:780px;padding:28px 32px"><div class="row">
<div style="width:110px;height:110px;border-radius:50%;background:var(--accent);color:#fff;font-size:56px;display:flex;align-items:center;justify-content:center">✦</div>
<div><div style="font:700 40px Outfit">{esc(P.get('marca','Crece con Claude'))}</div><div class="lab">{esc(P.get('sub','vídeos hechos con código'))}</div></div></div>
<div class="row" style="margin-top:22px;gap:16px"><div class="follow" id="{p}-fw">Seguir</div><div class="msg">Mensaje</div></div></div>
<div class="card" id="{p}-cm" style="left:130px;top:920px;width:820px;padding:30px 36px"><div class="lab">añade un comentario</div>
<div class="row" style="margin-top:16px"><div class="av"></div><div style="font:800 76px Outfit;letter-spacing:.06em" class="acc">{letters}<span class="cur" id="{p}-cur">|</span></div>
<div class="send" id="{p}-send">enviar</div></div></div>"""
    css = f""".av{{width:90px;height:90px;border-radius:50%;background:var(--chip)}}
.send{{margin-left:auto;background:var(--accent);color:#fff;font:700 32px Outfit;padding:14px 28px;border-radius:999px}}
.cur{{color:var(--ink);font-weight:300}}
.follow{{flex:1;text-align:center;background:#3B82F6;color:#fff;font:700 32px Outfit;padding:16px;border-radius:16px}}
.msg{{flex:1;text-align:center;background:var(--chip);color:var(--ink);font:700 32px Outfit;padding:16px;border-radius:16px}}"""
    js = f"""tl.fromTo('#{p}-logo',{{scale:.3,opacity:0,rotation:-20}},{{scale:1,opacity:1,rotation:0,duration:.45,ease:'back.out(2)'}},0.02);
tl.fromTo('#{p}-brand',{{y:40,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.25);
tl.fromTo('#{p}-cm',{{y:80,opacity:0}},{{y:0,opacity:1,duration:.35,ease:'power3.out'}},0.4);
tl.fromTo('#{p}-pf',{{y:80,opacity:0}},{{y:0,opacity:1,duration:.35,ease:'power3.out'}},{t.get('palabra',0.8)}+{len(word)*0.09+0.5:.2f});
tl.fromTo('#{p}-fw',{{scale:1}},{{scale:.92,duration:.1,yoyo:true,repeat:1}},{t.get('palabra',0.8)}+{len(word)*0.09+1.3:.2f});
tl.fromTo('#{p} .lt',{{opacity:0}},{{opacity:1,duration:.01,stagger:.09}},{t.get('palabra',0.8)});
tl.fromTo('#{p}-cur',{{opacity:1}},{{opacity:0,duration:.01,repeat:{max(1,int(d/0.25))},yoyo:true,repeatDelay:.24}},0.4);
tl.fromTo('#{p}-send',{{scale:1}},{{scale:1.15,duration:.12,yoyo:true,repeat:1}},{t.get('palabra',0.8)}+{len(word)*0.09+0.2:.2f});"""
    return h, css, js


CARDS = {k[2:]: v for k, v in globals().items() if k.startswith("c_")}
sys.path.insert(0, str(Path(__file__).parent))
from tarjetas_dato import CARDS_DATO, NECESITA_THREE
from extras_dato import extras
CARDS.update(CARDS_DATO)


# ---------------------------------------------------------------- piezas de la película

def norm(w):
    return re.sub(r"[^\wáéíóúñü]", "", w.lower())


def bloques(words, scenes_at, estrellas, maxw=3):
    """Agrupa palabras en bloques de titular (≤maxw), cortando en final de frase y en cada escena nueva."""
    out, cur = [], []
    cuts = set(scenes_at)
    for i, w in enumerate(words):
        if cur and (i in cuts or len(cur) >= maxw or i in estrellas and len(cur) >= 2):
            out.append(cur); cur = []
        cur.append(i)
        if re.search(r"[.!?:]$", w["w"]):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def main():
    d = Path(sys.argv[1]); comp = d / "comp"
    plan = json.load(open(d / "plan.json", encoding="utf-8"))
    words = json.load(open(d / "palabras.json", encoding="utf-8"))
    import soundfile as _sf
    dur = plan.get("duracion") or round(_sf.info(str(d / "mezcla.wav")).duration - 0.02, 2)
    (comp / "compositions").mkdir(parents=True, exist_ok=True); (comp / "assets").mkdir(exist_ok=True)
    shutil.copy(d / "mezcla.wav", comp / "assets" / "mezcla.wav")
    for a in plan.get("assets", []):
        shutil.copy(a["de"], comp / "assets" / a["como"])

    th = plan["tema"]; acc = th["acento"]
    # variante «dato»: recuadro en vez de agrandar, papel milimetrado fino, fundido con desenfoque, sin cubos flotando
    dato = plan.get("variante") == "dato" or plan.get("estrella") == "caja"
    celda = plan.get("cuadricula", 45 if dato else 90)
    fantasma = plan.get("fantasma", .34 if dato else .16)
    light = dict(bg=th.get("claro", "#F6F7F5"), card="#FFFFFF", ink="#202323", muted="#9AA09E", line="#E4E7E5", chip="#EFF1EF")
    dark = dict(bg=th.get("oscuro", "#2C2E31"), card="#3A3D41", ink="#F6F7F8", muted="#8E949A", line="#4A4E53", chip="#45494E")

    scenes = plan["escenas"]
    starts = [0.0] + [max(0.0, words[s["desde"]]["s"] - 0.03) for s in scenes[1:]]
    ends = starts[1:] + [dur]
    estrellas = set(plan.get("estrellas", []))

    hosts, cut_times, flips = [], [], []
    for k, s in enumerate(scenes):
        sid = f"s{k+1:02d}"; t0, t1 = starts[k], ends[k]; dd = round(t1 - t0, 3)
        pal = dark if s.get("fondo") == "oscuro" else light
        tloc = {m: round(max(0.05, words[i]["s"] - t0), 3) for m, i in s.get("marcas", {}).items()}
        h, css, js = CARDS[s["tipo"]](sid, tloc, dd, {**s.get("p", {}), "_t0": round(t0, 3)})
        eh, ecss, ejs = extras(sid, tloc, dd, s)
        h, css, js = h + eh, css + "\n" + ecss, js + ejs
        if dato:
            # recuadro con tiradores en dos esquinas, sombra de tarjeta con un toque del acento
            css += (f"\n#{sid} .bx::before,#{sid} .bx::after{{content:'';position:absolute;width:12px;height:12px;border-radius:50%;"
                    f"background:var(--accent);border:3px solid var(--card)}}#{sid} .bx::before{{left:-9px;top:-9px}}#{sid} .bx::after{{right:-9px;bottom:-9px}}"
                    f"\n#{sid} .card{{box-shadow:0 30px 80px color-mix(in srgb,var(--accent) 16%,rgba(0,0,0,.08)),0 2px 0 rgba(255,255,255,.6) inset}}")
            # transición: el plano entra desde un desenfoque y el anterior se desenfoca al irse
            if k > 0 and s.get("transicion", "desenfoque") == "desenfoque":
                js += f"tl.fromTo('#{sid}-cam',{{filter:'blur(16px)',opacity:.35}},{{filter:'blur(0px)',opacity:1,duration:.22,ease:'power2.out'}},0);"
            if k + 1 < len(scenes) and scenes[k + 1].get("transicion", "desenfoque") == "desenfoque":
                js += f"tl.fromTo('#{sid}-punch',{{filter:'blur(0px)'}},{{filter:'blur(14px)',duration:.12,ease:'power2.in',immediateRender:false}},{max(0, dd - .12):.3f});"
        vars_ = ";".join(f"--{k2}:{v}" for k2, v in pal.items()) + f";--accent:{acc}"
        glow = (f"radial-gradient(circle at 50% 55%, {acc}55 0%, transparent 55%)," if s.get("fondo") == "oscuro" else "")
        ga = .06 if dato else .035  # papel milimetrado más visible en la variante dato
        grid = (f"linear-gradient(rgba(0,0,0,{ga}) 1px,transparent 1px),linear-gradient(90deg,rgba(0,0,0,{ga}) 1px,transparent 1px)"
                if s.get("fondo") != "oscuro" else
                "linear-gradient(rgba(255,255,255,.03) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.03) 1px,transparent 1px)")
        punch = s.get("punch")  # marca donde la cámara salta (punch-in)
        pj = ""
        if punch is not None:
            pl = punch if isinstance(punch, list) else [punch]
            for j, pw in enumerate(pl):
                pt = round(max(0.1, words[pw]["s"] - t0), 3)
                sc, oy = (1.09, 40 if j % 2 == 0 else -30) if j % 2 == 0 else (1.0, 0)
                pj += f"tl.fromTo('#{sid}-punch',{{scale:{1.0 if j % 2 == 0 else 1.09},y:{0 if j % 2 == 0 else 40}}},{{scale:{sc},y:{oy},duration:0.001,ease:'none',immediateRender:{'true' if j == 0 else 'false'}}},{pt});"
        push = s.get("camara", "in")
        a0, a1 = (1.0, 1.05) if push == "in" else (1.06, 1.0)
        f = f"""<template>
<style>
#{sid}{{position:absolute;inset:0;{vars_};background:{glow}{grid},{pal['bg']};background-size:auto,{celda}px {celda}px,{celda}px {celda}px,auto;overflow:hidden}}
#{sid}-cam{{position:absolute;inset:0;transform-origin:50% 55%}}
{CARD_CSS.replace('.card', f'#{sid} .card').replace('.lab', f'#{sid} .lab').replace('.chip', f'#{sid} .chip').replace('.acc', f'#{sid} .acc').replace('.row', f'#{sid} .row')}
{css}
</style>
<div id="{sid}" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-layout-allow-overlap data-layout-allow-overflow>
<div id="{sid}-cam"><div id="{sid}-punch" style="position:absolute;inset:0;transform-origin:50% 50%">{h}</div></div>
</div>
<script>
const tl = gsap.timeline({{paused:true}});
tl.fromTo('#{sid}-cam',{{scale:{a0}}},{{scale:{a1},duration:{dd},ease:'none'}},0);
tl.fromTo('#{sid}-cam',{{x:-5,y:3,rotation:-.22}},{{x:5,y:-3,rotation:.22,duration:1.6,ease:'sine.inOut',yoyo:true,repeat:{max(0, int(dd/1.6))}}},0);
{js}
{pj}
window.__timelines["{sid}"] = tl;
</script>
</template>"""
        (comp / "compositions" / f"{sid}.html").write_text(f, encoding="utf-8")
        hosts.append(f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{t0:.3f}" data-duration="{dd:.3f}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:1"></div>')
        if k > 0:
            cut_times.append(t0)
            flips.append(s.get("transicion", ("desenfoque" if dato else "pixel") if s.get("fondo") != scenes[k-1].get("fondo") else ("desenfoque" if dato else "corte")))

    # ---- titular cinético
    groups = bloques(words, [s["desde"] for s in scenes], estrellas, plan.get("palabras_por_bloque", 3))
    dark_at = lambda tt: next((scenes[k].get("fondo") == "oscuro" for k in range(len(scenes)) if starts[k] <= tt < ends[k]), False)
    ghtml, gjs = [], []
    for gi, g in enumerate(groups):
        g0 = max(0, words[g[0]]["s"] - 0.04)
        g1 = words[groups[gi + 1][0]]["s"] - 0.04 if gi + 1 < len(groups) else dur
        spans = []
        for i in g:
            w = words[i]["w"]; star = i in estrellas
            caja = star and plan.get("estrella") == "caja"
            spans.append(f'<span class="w{" st" if star and not caja else ""}{" cj" if caja else ""}" id="tw{i}">' + (f'<i class="bx" id="bx{i}"></i>' if caja else '') + f'<span>{esc(w)}</span></span>')
            lt = round(words[i]["s"] - g0, 3)
            if caja:
                gjs.append(f"tl.fromTo('#tw{i}',{{opacity:{fantasma},y:10}},{{opacity:1,y:0,duration:.09,ease:'power2.out'}},{g0+lt:.3f});"
                           f"tl.fromTo('#bx{i}',{{scaleX:0}},{{scaleX:1,duration:.14,ease:'power2.out'}},{g0+lt+0.04:.3f});")
            elif star:
                gjs.append(f"tl.fromTo('#tw{i}',{{opacity:{fantasma},scale:1}},{{opacity:1,scale:2.3,duration:.07,ease:'power2.out'}},{g0+lt:.3f});"
                           f"tl.to('#tw{i}',{{scale:1,duration:.16,ease:'power3.inOut'}},{g0+lt+0.33:.3f});")
                others = [j for j in g if j != i and j < i]
                if others:
                    sel = ",".join(f"#tw{j}" for j in others)
                    gjs.append(f"tl.to('{sel}',{{opacity:.18,duration:.06}},{g0+lt:.3f});tl.to('{sel}',{{opacity:1,duration:.12}},{g0+lt+0.36:.3f});")
            else:
                gjs.append(f"tl.fromTo('#tw{i}',{{opacity:{fantasma},y:10}},{{opacity:1,y:0,duration:.09,ease:'power2.out'}},{g0+lt:.3f});")
        col = "#F6F7F8" if dark_at(g0 + 0.01) else "#202323"
        ghtml.append(f'<div class="tg clip" id="tg{gi}" data-start="{g0:.3f}" data-duration="{max(0.05, g1-g0):.3f}" style="color:{col}">{" ".join(spans)}</div>')
    titular = f"""<template>
<style>
#titular{{position:absolute;inset:0}}
.tg{{position:absolute;left:70px;right:70px;top:{plan.get('titular_y', 250)}px;text-align:center;font-family:Outfit,sans-serif;font-weight:700;font-size:{plan.get('titular_px', 92)}px;line-height:1.08;letter-spacing:-.035em}}
.tg .w{{display:inline-block;transform-origin:50% 60%}}
.tg .st{{color:{acc}}}
.tg .cj{{position:relative;padding:0 10px}}
.tg .cj>span{{position:relative}}
.tg .cj .bx{{position:absolute;left:0;right:0;top:4%;bottom:0;background:{acc}38;border:4px solid {acc};border-radius:8px;transform-origin:0 50%}}
</style>
<div id="titular" data-composition-id="titular" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
{chr(10).join(ghtml)}
</div>
<script>
const tl = gsap.timeline({{paused:true}});
{chr(10).join(gjs)}
window.__timelines["titular"] = tl;
</script>
</template>"""
    (comp / "compositions" / "titular.html").write_text(titular, encoding="utf-8")

    # ---- píxeles: transiciones de cuadrícula + partículas flotantes + marca de agua
    cols, rows = 12, 22; cell = W / cols
    sq = "".join(f'<div class="px" id="px{r*cols+c}" style="left:{c*cell:.1f}px;top:{r*cell:.1f}px"></div>' for r in range(rows) for c in range(cols))
    parts = "".join(f'<div class="pt" id="pt{i}"></div>' for i in range(34))
    pix_t = [round(t, 3) for t, f in zip(cut_times, flips) if f == "pixel"]
    three = plan.get("motor") == "three"
    if three or any(s["tipo"] in NECESITA_THREE for s in scenes):
        lib = comp / "lib"; lib.mkdir(exist_ok=True)
        for f3 in ("three.module.js", "three.core.js"):
            shutil.copy(Path(plan.get("three_dir", Path(__file__).parent / "three")) / f3, lib / f3)
    vox = three and not (dato and not pix_t)  # en «dato» sin cortes de píxeles no hace falta la capa de cubos
    if vox:
        sys.path.insert(0, str(Path(__file__).parent)); from voxeles import voxeles_html
        sq, parts = "", ""
        (comp / "compositions" / "voxeles.html").write_text(
            voxeles_html(dur, pix_t, [dark_at(t + 0.01) for t in pix_t], acc, light["bg"], dark["bg"]), encoding="utf-8")
        lib = comp / "lib"; lib.mkdir(exist_ok=True)
        for f3 in ("three.module.js", "three.core.js"):
            shutil.copy(Path(plan.get("three_dir", Path(__file__).parent / "three")) / f3, lib / f3)
    pixeles = f"""<template>
<style>
#pixeles{{position:absolute;inset:0;pointer-events:none}}
.px{{position:absolute;width:{cell:.1f}px;height:{cell:.1f}px;opacity:0}}
.pt{{position:absolute;width:18px;height:18px;border-radius:3px;opacity:.5}}
#marca{{position:absolute;left:0;right:0;top:86px;text-align:center;font:700 34px Outfit,sans-serif;letter-spacing:-.01em}}
#marca span{{display:inline-block;width:46px;height:46px;border-radius:12px;background:{acc};color:#fff;font-size:28px;line-height:46px;margin-right:12px;vertical-align:middle}}
</style>
<div id="pixeles" data-composition-id="pixeles" data-width="{W}" data-height="{H}" data-layout-allow-overlap data-layout-ignore>
{parts}{sq}
<div id="marca"><span>✦</span><b id="marca-t">{esc(plan.get('marca','Crece con Claude'))}</b></div>
</div>
<script>
const tl = gsap.timeline({{paused:true}});
let s=1234567;const r=()=>((s=Math.imul(s^s>>>15,2246822507)+0x6D2B79F5|0)>>>0)/4294967296;
const N={0 if three else cols*rows}, ACC='{acc}', LIGHT='{light["bg"]}', DARK='#1b1c1e';
const cuts={json.dumps(pix_t)}, flipsDark={json.dumps([dark_at(t + 0.01) for t in pix_t])};
const allCuts={json.dumps([round(t,3) for t in cut_times])}, allDark={json.dumps([dark_at(t + 0.01) for t in cut_times])};
// colores fijos por cuadro: fondo, acento o casi negro
for(let i=0;i<N;i++){{const v=r();document.getElementById('px'+i).style.background=v<.5?LIGHT:(v<.78?ACC:DARK);}}
cuts.forEach((T,k)=>{{
  const ids=[];for(let i=0;i<N;i++) if(r()<.62) ids.push('#px'+i);
  const din=ids.map(()=>r()*.13), dout=ids.map(()=>r()*.16);
  ids.forEach((id,j)=>{{tl.fromTo(id,{{opacity:0}},{{opacity:1,duration:.02}},T-.15+din[j]);tl.to(id,{{opacity:0,duration:.02}},T+.02+dout[j]);}});
}});
// partículas: cuadritos que suben despacio
for(let i=0;i<{0 if (three or dato) else 34};i++){{const x=r()*{W}, y=r()*{H}, sz=8+r()*18, el='#pt'+i;
  document.getElementById('pt'+i).style.cssText+=`;left:${{x}}px;top:${{y}}px;width:${{sz}}px;height:${{sz}}px;background:${{r()<.5?ACC:'#ffffff'}}`;
  tl.fromTo(el,{{y:0}},{{y:-300-r()*500,duration:{dur},ease:'none'}},0);}}
// color de la marca según el fondo
tl.set('#marca',{{color:{json.dumps('#F6F7F8' if dark_at(0.01) else '#202323')}}},0);
allCuts.forEach((T,k)=>tl.set('#marca',{{color:allDark[k]?'#F6F7F8':'#202323'}},T));
window.__timelines["pixeles"] = tl;
</script>
</template>"""
    (comp / "compositions" / "pixeles.html").write_text(pixeles, encoding="utf-8")

    index = f"""<!doctype html>
<html data-composition-variables='[{{"id":"acento","type":"color","label":"Acento","default":"{acc}"}}]'>
<head><meta charset="utf-8"><script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script><style>html,body{{margin:0;background:#000}}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.3f}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
<div id="titular" data-composition-id="titular" data-composition-src="compositions/titular.html" data-start="0" data-duration="{dur:.3f}" data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:5"></div>
{'<div id="voxeles" data-composition-id="voxeles" data-composition-src="compositions/voxeles.html" data-start="0" data-duration="%.3f" data-track-index="3" data-track-kind="graphics" data-width="%d" data-height="%d" style="z-index:7"></div>' % (dur, W, H) if vox else ''}
<div id="pixeles" data-composition-id="pixeles" data-composition-src="compositions/pixeles.html" data-start="0" data-duration="{dur:.3f}" data-track-index="3" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:8"></div>
<audio id="mezcla" class="clip" data-start="0" data-duration="{dur:.3f}" data-track-index="4" data-volume="1" src="assets/mezcla.wav"></audio>
</div>
<script>window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = gsap.timeline({{paused:true}});</script>
</body></html>"""
    (comp / "index.html").write_text(index, encoding="utf-8")
    print(f"{len(scenes)} escenas · {len(groups)} bloques de titular · {len(pix_t)} transiciones de píxeles · {dur} s → {comp}")


if __name__ == "__main__":
    main()
