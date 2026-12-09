"""Tarjetas de la variante «dato» (como el reel de getripping del 2,9 %): mapa de cuadritos con chinchetas, contador
que sube, barras con la mediana, anillo de porcentaje, portátil con app, factura y suelo de puntos en 3D.
Mismo contrato que las de construir.py: f(p, t, d, P) -> (html, css, js). `t` = marcas locales en segundos."""
import html, json, random

W, H = 1080, 1920


def esc(s):
    return html.escape(str(s), quote=True)


def fmt_js():
    # número con separador de miles («430,000» o «430.000» según P["sep"])
    return "const fmt=(v,sep,dec)=>{const s=dec?v.toFixed(dec):Math.round(v).toString();const [a,b]=s.split('.');return a.replace(/\\B(?=(\\d{3})+(?!\\d))/g,sep)+(b?(sep=='.'?',':'.')+b:'');};"


def contar_js(p, el, n, at, dur=0.6, sep=",", dec=0, pre="", suf=""):
    return (f"{{const o={{v:0}},e=document.getElementById('{el}');tl.fromTo(o,{{v:0}},{{v:{n},duration:{dur},ease:'power2.out',"
            f"onUpdate:()=>{{e.textContent='{pre}'+fmt(o.v,'{sep}',{dec})+'{suf}';}}}},{at});}}")


def caja_js(el, at):
    # recuadro de resaltado que se dibuja de izquierda a derecha detrás de una cifra
    return f"tl.fromTo('#{el}',{{scaleX:0,opacity:1}},{{scaleX:1,opacity:1,duration:.16,ease:'power2.out'}},{at});"


# ---------------------------------------------------------------- mapa de cuadritos (península ibérica por defecto)
IBERIA = [(.05, .12), (.30, .05), (.55, .08), (.70, .15), (.92, .22), (.88, .38), (.76, .50), (.78, .62), (.68, .80),
          (.50, .95), (.36, .98), (.25, .88), (.14, .80), (.08, .62), (.03, .40), (.0, .20)]


def _dentro(x, y, poly):
    c = False
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def c_mapa(p, t, d, P):
    poly = P.get("forma", IBERIA); mw, mh, step = 860, 680, 24
    rnd = random.Random(7); tiles = []
    for gy in range(int(mh / step)):
        for gx in range(int(mw / step)):
            x, y = (gx + .5) / (mw / step), (gy + .5) / (mh / step)
            if _dentro(x, y, poly):
                r = int(min(5, ((x - .5) ** 2 + (y - .5) ** 2) ** .5 * 11))
                a = rnd.choice([.18, .28, .4, .55, .75])
                tiles.append(f'<rect class="r{r}" x="{gx*step+3}" y="{gy*step+3}" width="{step-6}" height="{step-6}" rx="4" fill="var(--accent)" fill-opacity="{a}"/>')
    pins = ""
    for i, pn in enumerate(P.get("pines", [])):
        x, y = 110 + pn["x"] * mw, 640 + pn["y"] * mh
        side = "left" if pn["x"] < .5 else "right"
        pins += (f'<div class="pin" id="{p}-pin{i}" style="left:{x-26:.0f}px;top:{y-62:.0f}px"><div class="pdot">{esc(pn.get("ini","•"))}</div></div>'
                 f'<div class="plab" id="{p}-pl{i}" style="{side}:{(70 if side=="left" else 70)}px;top:{y+40:.0f}px"><b></b>{esc(pn["et"])}</div>')
    chips = "".join(f'<span class="mchip{" on" if i == 0 else ""}">{esc(c)}</span>' for i, c in enumerate(P.get("leyenda", [])))
    h = f"""<div class="mapw"><svg id="{p}-map" class="map" width="{mw}" height="{mh}" viewBox="0 0 {mw} {mh}">{''.join(tiles)}</svg></div>
{pins}<div class="mleg" style="top:{640+mh+70}px">{chips}<span class="lab" style="margin-left:auto;font-size:20px">{esc(P.get('fuente',''))}</span></div>"""
    css = f"""#{p} .mapw{{position:absolute;left:110px;top:640px;width:{mw}px;height:{mh}px;perspective:1600px}}
#{p} .map{{transform:rotateX(28deg);transform-origin:50% 100%;filter:drop-shadow(0 30px 40px rgba(0,0,0,.12))}}
#{p} .pin{{position:absolute;width:52px;height:62px;opacity:0}}
#{p} .pdot{{width:52px;height:52px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);background:var(--accent);border:4px solid #fff;box-shadow:0 8px 18px rgba(0,0,0,.25);color:#fff;font:700 20px Outfit;display:flex;align-items:center;justify-content:center}}
#{p} .plab{{position:absolute;background:var(--card);border:1.5px solid var(--line);border-radius:14px;padding:10px 18px;font:600 26px Outfit;color:var(--ink);box-shadow:0 10px 30px rgba(0,0,0,.1);opacity:0}}
#{p} .plab b{{display:inline-block;width:16px;height:16px;border-radius:5px;background:var(--accent);margin-right:10px}}
#{p} .mleg{{position:absolute;left:110px;right:110px;display:flex;gap:12px;align-items:center}}
#{p} .mchip{{font:600 22px Outfit;padding:6px 16px;border-radius:999px;background:var(--chip);color:var(--ink)}}
#{p} .mchip.on{{background:var(--accent);color:#fff}}"""
    js = "".join(f"tl.fromTo('#{p} .r{r}',{{opacity:0}},{{opacity:1,duration:.12}},{0.02 + (5 - r) * 0.05:.2f});" for r in range(6))
    for i, pn in enumerate(P.get("pines", [])):
        at = t.get(f"pin{i}", 0.5 + i * 0.12)
        js += (f"tl.fromTo('#{p}-pin{i}',{{y:-40,opacity:0}},{{y:0,opacity:1,duration:.22,ease:'back.out(2.5)'}},{at});"
               f"tl.fromTo('#{p}-pl{i}',{{scale:.7,opacity:0}},{{scale:1,opacity:1,duration:.2,ease:'back.out(2)'}},{at}+.1);")
    return h, css, js


# ---------------------------------------------------------------- contador dentro de una tabla
def c_contador(p, t, d, P):
    filas = P.get("filas", [])
    cab = P.get("columnas", [])
    rows = "".join(f'<div class="tr" id="{p}-f{i}">' + "".join(f"<span>{esc(c)}</span>" for c in f) + "</div>" for i, f in enumerate(filas))
    h = f"""<div class="card" id="{p}-card" style="left:120px;top:620px;width:840px;padding:30px 36px">
<div class="row"><i class="dot" style="background:#FF5F57"></i><i class="dot" style="background:#FEBC2E"></i><i class="dot" style="background:#28C840"></i>
<div style="font:700 32px Outfit;margin-left:14px">{esc(P.get('app','Rastreador'))}</div></div>
<div class="row" style="margin-top:22px;justify-content:space-between"><span class="tag">● {esc(P.get('etiqueta','rastreadas'))}</span><span class="lab" style="font-size:20px">{esc(P.get('sub',''))}</span></div>
<div class="big"><i class="bx" id="{p}-bx"></i><span id="{p}-n">0</span></div>
<div class="tr th">{''.join(f'<span>{esc(c)}</span>' for c in cab)}</div>{rows}
<div class="lab" style="margin-top:16px;font-size:20px">{esc(P.get('pie',''))}</div></div>"""
    css = f"""#{p} .dot{{width:20px;height:20px;border-radius:50%;display:inline-block}}
#{p} .tag{{background:var(--chip);color:var(--accent);font:700 26px Outfit;padding:6px 18px;border-radius:999px}}
#{p} .big{{position:relative;display:inline-block;font:800 150px Outfit;letter-spacing:-.04em;margin:14px 0 18px;padding:0 18px;color:var(--ink)}}
#{p} .bx{{position:absolute;inset:6px -4px;background:color-mix(in srgb,var(--accent) 22%,transparent);border:4px solid var(--accent);border-radius:10px;transform-origin:0 50%;transform:scaleX(0)}}
#{p} .big span{{position:relative}}
#{p} .tr{{display:grid;grid-template-columns:repeat({max(1, len(cab))},1fr);font:500 24px Outfit;padding:10px 0;border-top:1.5px solid var(--line);color:var(--ink)}}
#{p} .tr.th{{font:600 18px 'JetBrains Mono',monospace;color:var(--muted);letter-spacing:.1em;text-transform:uppercase}}
#{p} .tr span:last-child{{color:var(--accent);font-weight:700}}"""
    at = t.get("n", 0.25)
    js = (fmt_js() + f"tl.fromTo('#{p}-card',{{y:60,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.02);"
          + contar_js(p, f"{p}-n", P.get("n", 430000), at, P.get("dur_conteo", 0.55), P.get("sep", ","))
          + caja_js(f"{p}-bx", t.get("caja", at + 0.6))
          + f"tl.fromTo('#{p} .tr:not(.th)',{{x:-30,opacity:0}},{{x:0,opacity:1,duration:.16,stagger:.05}},{at}+.1);")
    return h, css, js


# ---------------------------------------------------------------- barras con una destacada (mediana)
def c_barras(p, t, d, P):
    bs = P.get("barras", []); mx = max(b["v"] for b in bs) if bs else 1
    bars = ""
    for i, b in enumerate(bs):
        hpx = 300 * b["v"] / mx
        dest = b.get("dest")
        bars += (f'<div class="bc"><div class="bar{" de" if dest else ""}" id="{p}-b{i}" style="height:{hpx:.0f}px"></div>'
                 f'<div class="bl">{esc(b["et"])}</div></div>')
    di = next((i for i, b in enumerate(bs) if b.get("dest")), 0)
    h = f"""<div class="card" id="{p}-card" style="left:110px;top:620px;width:860px;padding:34px 36px">
<div class="lab">{esc(P.get('titulo','precio de lista'))}</div>
<div class="row" style="margin-top:8px"><div style="font:700 40px Outfit">{esc(P.get('cabecera',''))}</div></div>
<div class="chart">{bars}</div>
<div class="med" id="{p}-med" style="left:{60 + (di + .5) * (780 / max(1, len(bs))) - 120:.0f}px"><div class="lab" style="color:#fff;font-size:18px">{esc(P.get('med_et','mediana'))}</div><div class="mv"><i class="bx" id="{p}-bx"></i><span>{esc(P.get('med','$149'))}</span></div></div>
<div class="lab" style="margin-top:14px;font-size:20px">{esc(P.get('pie',''))}</div></div>"""
    css = f"""#{p} .chart{{display:flex;align-items:flex-end;gap:18px;height:380px;margin-top:150px}}
#{p} .bc{{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%}}
#{p} .bar{{width:100%;border-radius:12px 12px 0 0;background:color-mix(in srgb,var(--accent) 35%,var(--card));transform-origin:50% 100%}}
#{p} .bar.de{{background:var(--accent);box-shadow:0 0 40px color-mix(in srgb,var(--accent) 50%,transparent)}}
#{p} .bl{{margin-top:12px;font:500 22px Outfit;color:var(--muted)}}
#{p} .med{{position:absolute;top:210px;width:240px;text-align:center;background:var(--ink);color:var(--card);border-radius:18px;padding:12px 0 16px;opacity:0}}
#{p} .mv{{position:relative;display:inline-block;font:800 64px Outfit;padding:0 12px}}
#{p} .mv span{{position:relative}}
#{p} .bx{{position:absolute;inset:4px -2px;background:color-mix(in srgb,var(--accent) 40%,transparent);border:3px solid var(--accent);border-radius:8px;transform-origin:0 50%;transform:scaleX(0)}}"""
    at = t.get("barras", 0.2)
    js = (f"tl.fromTo('#{p}-card',{{y:60,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.02);"
          f"tl.fromTo('#{p} .bar',{{scaleY:0}},{{scaleY:1,duration:.35,ease:'power3.out',stagger:.06}},{at});"
          f"tl.fromTo('#{p}-med',{{y:30,opacity:0}},{{y:0,opacity:1,duration:.22,ease:'back.out(2)'}},{t.get('med', at + 0.6)});"
          + caja_js(f"{p}-bx", t.get("med", at + 0.6) + 0.2))
    return h, css, js


# ---------------------------------------------------------------- anillo de porcentaje
def c_anillo(p, t, d, P):
    pct = P.get("pct", 88); R = 190; C = 2 * 3.14159 * R
    minis = "".join(f'<div class="card mini" id="{p}-m{i}"><div class="lab" style="font-size:18px">{esc(m[0])}</div><div style="font:700 30px Outfit;margin-top:6px">{esc(m[1])}</div></div>'
                    for i, m in enumerate(P.get("minis", [])))
    h = f"""<div class="card" id="{p}-card" style="left:140px;top:600px;width:800px;padding:40px;text-align:center">
<div class="lab">{esc(P.get('titulo',''))}</div>
<div style="position:relative;width:440px;height:440px;margin:20px auto 0">
<svg width="440" height="440" viewBox="0 0 440 440" style="transform:rotate(-90deg)">
<circle cx="220" cy="220" r="{R}" stroke="var(--line)" stroke-width="34" fill="none" stroke-dasharray="4 10"/>
<circle id="{p}-arc" cx="220" cy="220" r="{R}" stroke="var(--accent)" stroke-width="34" fill="none" stroke-linecap="round" stroke-dasharray="{C:.1f}" stroke-dashoffset="{C:.1f}"/></svg>
<div class="pc"><span id="{p}-n">0</span><small>%</small></div></div>
<div class="badge" id="{p}-bd">{esc(P.get('badge',''))}</div></div>
<div style="position:absolute;left:140px;top:1330px;width:800px;display:flex;gap:24px">{minis}</div>"""
    css = f"""#{p} .pc{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font:800 130px Outfit;letter-spacing:-.04em;color:var(--ink)}}
#{p} .pc small{{font-size:70px;margin-left:4px}}
#{p} .badge{{display:inline-block;margin-top:20px;background:var(--accent);color:#fff;font:700 32px Outfit;padding:10px 26px;border-radius:999px;opacity:0}}
#{p} .mini{{position:relative;flex:1;padding:24px 26px}}"""
    at = t.get("n", 0.25)
    js = (fmt_js() + f"tl.fromTo('#{p}-card',{{y:60,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.02);"
          f"tl.fromTo('#{p}-arc',{{strokeDashoffset:{C:.1f}}},{{strokeDashoffset:{C*(1-pct/100):.1f},duration:.6,ease:'power2.out'}},{at});"
          + contar_js(p, f"{p}-n", pct, at, 0.6)
          + f"tl.fromTo('#{p}-bd',{{scale:.5,opacity:0}},{{scale:1,opacity:1,duration:.22,ease:'back.out(3)'}},{t.get('badge', at + 0.7)});"
          f"tl.fromTo('#{p} .mini',{{y:60,opacity:0}},{{y:0,opacity:1,duration:.25,stagger:.1,ease:'power3.out'}},{at}+.4);")
    return h, css, js


# ---------------------------------------------------------------- portátil con una app
def c_portatil(p, t, d, P):
    filas = "".join(f'<div class="ar" id="{p}-r{i}"><i></i><span>{esc(f)}</span></div>' for i, f in enumerate(P.get("filas", [])))
    h = f"""<div class="chipf" id="{p}-cf">{esc(P.get('chip',''))}</div>
<div class="lap" id="{p}-lap"><div class="scr"><div class="side"><b>✦</b><i></i><i></i><i></i></div>
<div class="main"><div class="lab" style="font-size:16px">{esc(P.get('app',''))}</div><div style="font:700 30px Outfit;margin:6px 0 14px">{esc(P.get('titulo',''))}</div>{filas}
<div class="cta" id="{p}-cta">{esc(P.get('boton',''))}</div></div></div><div class="base"></div></div>"""
    css = f"""#{p} .lap{{position:absolute;left:120px;top:760px;width:840px}}
#{p} .scr{{height:520px;background:#1d1e22;border-radius:28px 28px 0 0;padding:22px;display:flex;gap:16px}}
#{p} .side{{width:80px;background:#2a2c31;border-radius:14px;display:flex;flex-direction:column;align-items:center;gap:16px;padding-top:16px;color:var(--accent);font-size:34px}}
#{p} .side i{{width:40px;height:10px;border-radius:5px;background:#43464c}}
#{p} .main{{flex:1;background:var(--card);border-radius:14px;padding:22px 26px;color:var(--ink);position:relative}}
#{p} .ar{{display:flex;align-items:center;gap:14px;font:500 24px Outfit;padding:9px 0;border-top:1.5px solid var(--line)}}
#{p} .ar i{{width:18px;height:18px;border-radius:5px;background:var(--accent)}}
#{p} .cta{{position:absolute;right:24px;bottom:22px;background:var(--accent);color:#fff;font:700 24px Outfit;padding:10px 22px;border-radius:12px}}
#{p} .base{{height:34px;margin:0 -50px;background:linear-gradient(#cfd2d6,#9ea2a8);border-radius:0 0 30px 30px}}
#{p} .chipf{{position:absolute;left:330px;top:640px;background:var(--ink);color:var(--card);font:700 34px Outfit;padding:14px 30px;border-radius:999px;opacity:0}}"""
    js = (f"tl.fromTo('#{p}-lap',{{y:120,opacity:0}},{{y:0,opacity:1,duration:.35,ease:'power3.out'}},0.02);"
          f"tl.fromTo('#{p} .ar',{{x:-24,opacity:0}},{{x:0,opacity:1,duration:.16,stagger:.08}},{t.get('filas', .35)});"
          f"tl.fromTo('#{p}-cta',{{scale:.6,opacity:0}},{{scale:1,opacity:1,duration:.2,ease:'back.out(3)'}},{t.get('boton', .9)});"
          f"tl.fromTo('#{p}-cf',{{y:-20,scale:.7,opacity:0}},{{y:0,scale:1,opacity:1,duration:.22,ease:'back.out(2.5)'}},{t.get('chip', .5)});")
    return h, css, js


# ---------------------------------------------------------------- factura
def c_factura(p, t, d, P):
    lin = "".join(f'<div class="fl" id="{p}-l{i}"><span>{esc(a)}</span><span>{esc(b)}</span></div>' for i, (a, b) in enumerate(P.get("lineas", [])))
    h = f"""<div class="card" id="{p}-card" style="left:150px;top:640px;width:780px;padding:40px 44px">
<div class="row" style="justify-content:space-between"><div class="row"><div class="lg">✦</div><div style="font:700 34px Outfit">{esc(P.get('de',''))}</div></div><div class="lab">{esc(P.get('titulo','factura'))}</div></div>
<div class="lab" style="margin-top:30px;font-size:18px">{esc(P.get('para_et','facturar a'))}</div><div style="font:700 36px Outfit;margin:6px 0 24px">{esc(P.get('para',''))}</div>
{lin}<div class="fl tot"><span>Total</span><span id="{p}-tot">{esc(P.get('total',''))}</span></div>
<div class="stamp" id="{p}-st">{esc(P.get('sello','PAGADO'))}</div></div>"""
    css = f"""#{p} .lg{{width:60px;height:60px;border-radius:16px;background:var(--accent);color:#fff;font-size:34px;display:flex;align-items:center;justify-content:center}}
#{p} .fl{{display:flex;justify-content:space-between;font:500 28px Outfit;padding:14px 0;border-top:1.5px solid var(--line)}}
#{p} .fl.tot{{font:800 40px Outfit;border-top:3px solid var(--ink)}}
#{p} .fl.tot span:last-child{{color:var(--accent)}}
#{p} .stamp{{position:absolute;right:40px;top:170px;border:5px solid var(--accent);color:var(--accent);font:800 44px Outfit;padding:6px 22px;border-radius:14px;transform:rotate(-12deg);opacity:0}}"""
    js = (f"tl.fromTo('#{p}-card',{{y:70,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.02);"
          f"tl.fromTo('#{p} .fl',{{opacity:0,x:-20}},{{opacity:1,x:0,duration:.15,stagger:.08}},{t.get('lineas', .3)});"
          f"tl.fromTo('#{p}-st',{{scale:2.2,opacity:0}},{{scale:1,opacity:1,duration:.18,ease:'power3.in'}},{t.get('sello', .9)});")
    return h, css, js


# ---------------------------------------------------------------- cifra gigante sobre un suelo de puntos en 3D
def c_suelo(p, t, d, P):
    rnd = random.Random(11)
    npin = P.get("pines", 34)
    pins = "".join(f'<i class="sp" id="{p}-sp{i}" style="left:{rnd.uniform(4, 94):.1f}%;top:{rnd.uniform(6, 92):.1f}%"></i>' for i in range(npin))
    pdel = [round(rnd.uniform(0, 1.0), 3) for _ in range(npin)]
    val = P.get("valor", 2.9); dec = P.get("decimales", 1)
    h = f"""<div class="floor"><div class="plane" id="{p}-pl">{pins}</div></div>
<div class="sv"><i class="bx" id="{p}-bx"></i><span id="{p}-n">0</span><small>{esc(P.get('sufijo','%'))}</small></div>
<div class="row" style="position:absolute;left:150px;right:150px;top:1010px;justify-content:space-between"><span class="lab" style="font-size:20px">{esc(P.get('izq',''))}</span><span class="tg2" id="{p}-tg">{esc(P.get('chip',''))}</span></div>"""
    css = f"""#{p} .floor{{position:absolute;left:-200px;right:-200px;top:1060px;height:900px;perspective:900px;perspective-origin:50% 0%}}
#{p} .plane{{position:absolute;inset:0;transform:rotateX(62deg);transform-origin:50% 0%;background-image:radial-gradient(circle,rgba(255,255,255,.28) 3px,transparent 4px);background-size:44px 44px;
 -webkit-mask-image:linear-gradient(#000 40%,transparent);mask-image:linear-gradient(#000 40%,transparent)}}
#{p} .sp{{position:absolute;width:22px;height:22px;border-radius:5px;background:var(--accent);box-shadow:0 0 30px var(--accent);opacity:0}}
#{p} .sv{{position:absolute;left:0;right:0;top:640px;text-align:center;font:800 260px Outfit;letter-spacing:-.05em;color:var(--ink)}}
#{p} .sv span,#{p} .sv small{{position:relative}}
#{p} .sv small{{font-size:150px}}
#{p} .sv .bx{{position:absolute;left:180px;right:180px;top:40px;bottom:30px;background:color-mix(in srgb,var(--accent) 22%,transparent);border:5px solid var(--accent);border-radius:16px;transform-origin:0 50%;transform:scaleX(0)}}
#{p} .tg2{{background:var(--accent);color:#fff;font:700 24px Outfit;padding:8px 18px;border-radius:999px}}"""
    at = t.get("n", 0.15)
    js = (fmt_js() + contar_js(p, f"{p}-n", val, at, 0.5, P.get("sep", "."), dec)
          + caja_js(f"{p}-bx", t.get("caja", at + 0.55))
          + "".join(f"tl.fromTo('#{p}-sp{i}',{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:.15,ease:'back.out(3)'}},{at + 0.2 + pdel[i]:.3f});" for i in range(npin))
          + f"tl.fromTo('#{p}-pl',{{backgroundPositionY:'0px'}},{{backgroundPositionY:'{int(44*max(1,d))}px',duration:{max(.5,d):.2f},ease:'none'}},0);")
    return h, css, js


CARDS_DATO = {k[2:]: v for k, v in dict(globals()).items() if k.startswith("c_")}
