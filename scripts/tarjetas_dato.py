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


# ---------------------------------------------------------------- contador dentro de una tabla
def _celda(c):
    # «@Nombre» = avatar + nombre · «#B2B» = etiqueta · el resto, texto
    c = str(c)
    if c.startswith("@"):
        return f'<span><i class="cav"></i>{esc(c[1:])}</span>'
    if c.startswith("#"):
        return f'<span><b class="cpl">● {esc(c[1:])}</b></span>'
    return f"<span>{esc(c)}</span>"


def c_contador(p, t, d, P):
    filas = P.get("filas", [])
    cab = P.get("columnas", [])
    tabs = "".join(f'<span class="tb{" on" if i == 0 else ""}">{esc(x)}</span>' for i, x in enumerate(P.get("pestanas", [])))
    rows = "".join(f'<div class="tr" id="{p}-f{i}">' + "".join(_celda(c) for c in f) + "</div>" for i, f in enumerate(filas))
    h = f"""<div class="card" id="{p}-card" style="left:110px;top:560px;width:860px;padding:30px 36px 24px">
<div class="row"><i class="dot" style="background:#FF5F57"></i><i class="dot" style="background:#FEBC2E"></i><i class="dot" style="background:#28C840"></i>
<div class="ico">▥</div><div style="font:700 40px Outfit">{esc(P.get('app','Rastreador'))}</div><i class="dot" style="margin-left:auto;background:var(--accent)"></i></div>
{f'<div class="tabs">{tabs}</div>' if tabs else ''}
<div class="row" style="margin-top:22px;justify-content:space-between"><span class="tag">● {esc(P.get('etiqueta','rastreadas'))}</span><span class="lab" style="font-size:20px">{esc(P.get('sub',''))}</span></div>
<div class="bigw"><div class="big"><i class="bx" id="{p}-bx"></i><span id="{p}-n">0</span></div></div>
<div class="prog"><i id="{p}-pg"></i></div>
<div class="tr th">{''.join(f'<span>{esc(c)}</span>' for c in cab)}</div>{rows}
<div class="row pie"><span><b style="color:var(--accent)">●</b> {esc(P.get('pie',''))}</span>{f'<b class="cpl" style="margin-left:auto">● {esc(P["pie_der"])}</b>' if P.get('pie_der') else ''}</div></div>"""
    css = f"""#{p} .dot{{width:18px;height:18px;border-radius:50%;display:inline-block}}
#{p} .ico{{width:50px;height:50px;border-radius:14px;background:var(--accent);color:#fff;font-size:28px;display:flex;align-items:center;justify-content:center;margin-left:10px}}
#{p} .tabs{{display:flex;gap:30px;margin-top:18px;font:500 26px Outfit;color:var(--muted)}}
#{p} .tb.on{{color:var(--ink);font-weight:700;border-bottom:4px solid var(--accent);padding-bottom:6px}}
#{p} .tag{{background:color-mix(in srgb,var(--accent) 14%,var(--card));color:var(--accent);font:700 32px Outfit;padding:6px 20px;border-radius:999px}}
#{p} .bigw{{text-align:center}}
#{p} .big{{position:relative;display:inline-block;font:800 168px Outfit;letter-spacing:-.045em;margin:10px 0 8px;padding:0 26px;color:var(--ink)}}
#{p} .bx{{position:absolute;inset:10px -2px 4px;background:color-mix(in srgb,var(--accent) 22%,transparent);border:4px solid var(--accent);border-radius:8px;transform-origin:0 50%;transform:scaleX(0)}}
#{p} .big span{{position:relative}}
#{p} .prog{{height:8px;border-radius:4px;background:var(--line);margin:0 0 26px;overflow:hidden}}
#{p} .prog i{{display:block;height:100%;background:var(--accent);transform-origin:0 50%}}
#{p} .tr{{display:grid;grid-template-columns:repeat({max(1, len(cab))},1fr);align-items:center;font:500 22px Outfit;padding:8px 0;border-top:1px solid var(--line);color:var(--ink)}}
#{p} .tr.th{{font:600 17px 'JetBrains Mono',monospace;color:var(--muted);letter-spacing:.1em;text-transform:uppercase;border-top:0}}
#{p} .cav{{display:inline-block;width:22px;height:22px;border-radius:50%;margin-right:8px;vertical-align:-4px;background:color-mix(in srgb,var(--accent) 50%,#e9c7e3)}}
#{p} .cpl{{display:inline-block;font:700 18px Outfit;color:var(--accent);background:color-mix(in srgb,var(--accent) 12%,var(--card));padding:3px 12px;border-radius:999px}}
#{p} .pie{{margin-top:14px;padding-top:14px;border-top:1px solid var(--line);font:500 20px Outfit;color:var(--muted)}}"""
    at = t.get("n", 0.25)
    js = (fmt_js() + f"tl.fromTo('#{p}-card',{{y:60,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.02);"
          + contar_js(p, f"{p}-n", P.get("n", 430000), at, P.get("dur_conteo", 0.55), P.get("sep", ","))
          + f"tl.fromTo('#{p}-pg',{{scaleX:0}},{{scaleX:1,duration:{P.get('dur_conteo', 0.55)},ease:'power2.out'}},{at});"
          + caja_js(f"{p}-bx", t.get("caja", at + 0.6))
          + f"tl.fromTo('#{p} .tr:not(.th)',{{x:-30,opacity:0}},{{x:0,opacity:1,duration:.16,stagger:.06}},{at}+.1);")
    return h, css, js


# ---------------------------------------------------------------- anillo de porcentaje
def c_anillo(p, t, d, P):
    """Tarjeta con el anillo a la izquierda y, a la derecha, una píldora grande, la leyenda y una barra.
    Debajo, opcional, una fila de tarjetas de cliente (`clientes`: [{"t","sub","v","pie"}], las vacías = «esperando»)."""
    pct = P.get("pct", 88); R = 150; C = 2 * 3.14159 * R
    ley = "".join(f'<div class="ly"><i style="background:{"var(--accent)" if on else "var(--line)"}"></i><span style="color:{"var(--ink)" if on else "var(--muted)"}">{esc(x)}</span></div>'
                  for x, on in P.get("leyenda", []))
    cli = ""
    if P.get("clientes"):
        cs = ""
        for i, c in enumerate(P["clientes"]):
            if c.get("t"):
                cs += (f'<div class="cl on" id="{p}-c{i}"><i class="clav"></i><div style="font:700 26px Outfit;margin-top:12px">{esc(c["t"])}</div>'
                       f'<div class="lab" style="font-size:15px;text-transform:none;letter-spacing:0">{esc(c.get("sub",""))}</div>'
                       f'<div style="font:800 34px Outfit;color:var(--accent);margin-top:12px">{esc(c.get("v",""))}</div><div style="font:500 17px Outfit;color:var(--muted)">{esc(c.get("pie",""))}</div></div>')
            else:
                cs += f'<div class="cl" id="{p}-c{i}"><i class="clav" style="opacity:.3"></i><i class="sk"></i><i class="sk" style="width:60%"></i><div style="font:500 18px Outfit;color:var(--muted);margin-top:auto">{esc(c.get("pie","Esperando el pago"))}</div></div>'
        cli = (f'<div class="row" style="position:absolute;left:110px;right:110px;top:1060px;justify-content:space-between"><span class="lab" style="font-size:20px"><b style="color:var(--ink)">{esc(P.get("clientes_t","CLIENTES"))}</b> {esc(P.get("clientes_sub",""))}</span><b class="live">● En directo</b></div>'
               f'<div class="cls">{cs}</div>')
    h = f"""<div class="card" id="{p}-card" style="left:110px;top:560px;width:860px;height:440px;padding:30px 36px">
<div class="lab" style="font-size:19px">{esc(P.get('titulo',''))}</div>
<div style="position:absolute;left:30px;top:70px;width:350px;height:350px">
<svg width="350" height="350" viewBox="0 0 350 350" style="transform:rotate(-90deg)">
<circle cx="175" cy="175" r="{R+26}" stroke="color-mix(in srgb,var(--accent) 40%,transparent)" stroke-width="10" fill="none" stroke-dasharray="2 9"/>
<circle cx="175" cy="175" r="{R}" stroke="color-mix(in srgb,var(--accent) 12%,var(--card))" stroke-width="34" fill="none"/>
<circle id="{p}-arc" cx="175" cy="175" r="{R}" stroke="var(--accent)" stroke-width="34" fill="none" stroke-linecap="round" stroke-dasharray="{C:.1f}" stroke-dashoffset="{C:.1f}"/></svg>
<div class="pc"><div><span id="{p}-n">0</span><small>%</small></div><div class="pcs">{esc(P.get('sub',''))}</div></div></div>
<div style="position:absolute;left:420px;right:36px;top:110px">
<div class="badge" id="{p}-bd">{esc(P.get('badge',''))}</div>
<div style="margin-top:30px">{ley}</div>
<div class="bar"><i id="{p}-br" style="width:{pct}%"></i></div>
<div class="lab" style="font-size:17px;text-transform:none;letter-spacing:0;margin-top:12px">{esc(P.get('nota_barra',''))}</div></div></div>
{cli}"""
    css = f"""#{p} .pc{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;font:800 104px Outfit;letter-spacing:-.04em;color:var(--ink)}}
#{p} .pc small{{font-size:64px;margin-left:2px}}
#{p} .pcs{{font:500 22px Outfit;color:var(--muted);letter-spacing:0;margin-top:-6px}}
#{p} .badge{{display:inline-block;background:var(--accent);color:#fff;font:800 54px Outfit;padding:10px 36px 14px;border-radius:999px;letter-spacing:-.02em;box-shadow:0 18px 40px color-mix(in srgb,var(--accent) 40%,transparent);opacity:0}}
#{p} .ly{{display:flex;align-items:center;gap:12px;font:600 24px Outfit;margin:10px 0}}
#{p} .ly i{{width:16px;height:16px;border-radius:4px}}
#{p} .bar{{height:10px;border-radius:5px;background:var(--line);margin-top:20px;overflow:hidden}}
#{p} .bar i{{display:block;height:100%;background:var(--accent);transform-origin:0 50%}}
#{p} .cls{{position:absolute;left:110px;right:110px;top:1110px;display:flex;gap:20px}}
#{p} .cl{{flex:1;height:300px;border-radius:22px;border:1.5px dashed color-mix(in srgb,var(--accent) 30%,var(--line));background:color-mix(in srgb,var(--accent) 5%,var(--card));padding:20px;display:flex;flex-direction:column}}
#{p} .cl.on{{border:1.5px solid var(--line);background:var(--card);box-shadow:0 20px 50px color-mix(in srgb,var(--accent) 18%,rgba(0,0,0,.06));transform:rotate(-2deg)}}
#{p} .clav{{width:56px;height:56px;border-radius:14px;background:color-mix(in srgb,var(--accent) 18%,var(--card))}}
#{p} .sk{{display:block;height:14px;border-radius:7px;background:color-mix(in srgb,var(--ink) 8%,transparent);margin-top:14px;width:85%}}
#{p} .live{{font:700 18px Outfit;color:var(--accent);background:color-mix(in srgb,var(--accent) 12%,var(--card));padding:4px 12px;border-radius:999px}}"""
    at = t.get("n", 0.25)
    js = (fmt_js() + f"tl.fromTo('#{p}-card',{{y:60,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.02);"
          f"tl.fromTo('#{p}-arc',{{strokeDashoffset:{C:.1f}}},{{strokeDashoffset:{C*(1-pct/100):.1f},duration:.6,ease:'power2.out'}},{at});"
          + contar_js(p, f"{p}-n", pct, at, 0.6)
          + f"tl.fromTo('#{p}-br',{{scaleX:0}},{{scaleX:1,duration:.6,ease:'power2.out'}},{at});"
          f"tl.fromTo('#{p}-bd',{{scale:.5,opacity:0}},{{scale:1,opacity:1,duration:.22,ease:'back.out(3)'}},{t.get('badge', at + 0.5)});"
          f"tl.fromTo('#{p} .cl',{{y:60,opacity:0}},{{y:0,opacity:1,duration:.25,stagger:.1,ease:'power3.out'}},{t.get('clientes', at + 0.5)});")
    return h, css, js


# ---------------------------------------------------------------- factura
def c_factura(p, t, d, P):
    """Factura con bloque «facturar a» resaltado, líneas, total, sello y (opcional) el recorrido enviada → abierta → pagada."""
    lin = "".join(f'<div class="fl" id="{p}-l{i}"><span>{esc(a)}</span><span>{esc(b)}</span></div>' for i, (a, b) in enumerate(P.get("lineas", [])))
    top = P.get("y", 560)
    flujo = ""
    if P.get("flujo"):
        pasos = []
        for i, (a, b) in enumerate(P["flujo"]):
            ult = i == len(P["flujo"]) - 1
            pasos.append(f'<div class="fj{" ult" if ult else ""}" id="{p}-fj{i}"><b>● {esc(a)}</b><span>{esc(b)}</span></div>')
        flujo = f'<div class="fjs" style="top:{top + 760}px">' + '<i class="fa">→</i>'.join(pasos) + "</div>"
    h = f"""<div class="card" id="{p}-card" style="left:130px;top:{top}px;width:820px;padding:36px 40px">
<div class="row" style="justify-content:space-between;align-items:flex-start"><div class="row"><div class="lg">✦</div><div><div style="font:700 36px Outfit">{esc(P.get('de',''))}</div><div style="font:500 20px Outfit;color:var(--muted)">{esc(P.get('de_sub',''))}</div></div></div>
<div style="text-align:right"><div style="font:800 34px Outfit;letter-spacing:.04em">{esc(P.get('titulo','FACTURA').upper())}</div><div class="lab" style="font-size:17px;letter-spacing:.04em">{esc(P.get('numero',''))}</div></div></div>
<div class="para" id="{p}-para"><div class="lab" style="font-size:16px;color:var(--accent)">{esc(P.get('para_et','facturar a'))}</div><div style="font:700 36px Outfit;margin-top:4px">{esc(P.get('para',''))}</div><div style="font:500 22px Outfit;color:var(--muted)">{esc(P.get('para_sub',''))}</div></div>
{lin}<div class="fl tot"><span>{esc(P.get('total_et','Total'))}</span><span id="{p}-tot">{esc(P.get('total',''))}</span></div>
<div class="row" style="justify-content:space-between;margin-top:12px;font:500 19px Outfit;color:var(--muted)"><span>{esc(P.get('pie',''))}</span><b class="pg" id="{p}-pg">● {esc(P.get('estado','Pagada'))}</b></div>
<div class="stamp" id="{p}-st">{esc(P.get('sello','PAGADO'))}</div></div>{flujo}"""
    css = f"""#{p} .lg{{width:64px;height:64px;border-radius:18px;background:var(--accent);color:#fff;font-size:34px;display:flex;align-items:center;justify-content:center}}
#{p} .para{{margin:26px 0 18px;padding:16px 22px;border-left:5px solid var(--accent);border-radius:10px;background:color-mix(in srgb,var(--accent) 10%,var(--card))}}
#{p} .fl{{display:flex;justify-content:space-between;font:500 26px Outfit;padding:12px 0;border-top:1px solid var(--line)}}
#{p} .fl span:last-child{{font-family:'JetBrains Mono',monospace}}
#{p} .fl.tot{{font:800 38px Outfit;border-top:2px solid var(--ink)}}
#{p} .fl.tot span:last-child{{color:var(--accent);font:800 38px 'JetBrains Mono',monospace}}
#{p} .pg{{color:#fff;background:var(--accent);padding:4px 14px;border-radius:999px;font:700 18px Outfit;opacity:0}}
#{p} .stamp{{position:absolute;right:40px;top:200px;border:5px solid var(--accent);color:var(--accent);font:800 44px Outfit;padding:6px 22px;border-radius:14px;transform:rotate(-12deg);opacity:0}}
#{p} .fjs{{position:absolute;left:130px;right:130px;display:flex;align-items:center;gap:8px}}
#{p} .fj{{flex:1;border:2px solid color-mix(in srgb,var(--accent) 35%,var(--line));background:var(--card);border-radius:16px;padding:12px 16px;display:flex;flex-direction:column;gap:4px;opacity:0}}
#{p} .fj b{{font:700 22px Outfit;color:var(--accent)}}
#{p} .fj span{{font:500 17px 'JetBrains Mono',monospace;color:var(--muted)}}
#{p} .fj.ult{{border-color:var(--accent);box-shadow:0 12px 30px color-mix(in srgb,var(--accent) 30%,transparent)}}
#{p} .fa{{font-style:normal;color:var(--accent);font:700 30px Outfit}}"""
    js = (f"tl.fromTo('#{p}-card',{{y:70,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.02);"
          f"tl.fromTo('#{p}-para',{{x:-20,opacity:0}},{{x:0,opacity:1,duration:.2}},{t.get('para', .2)});"
          f"tl.fromTo('#{p} .fl',{{opacity:0,x:-20}},{{opacity:1,x:0,duration:.15,stagger:.08}},{t.get('lineas', .3)});"
          f"tl.fromTo('#{p}-st',{{scale:2.2,opacity:0}},{{scale:1,opacity:1,duration:.18,ease:'power3.in'}},{t.get('sello', .9)});"
          f"tl.fromTo('#{p}-pg',{{scale:.6,opacity:0}},{{scale:1,opacity:1,duration:.2,ease:'back.out(3)'}},{t.get('sello', .9)}+.1);"
          + "".join(f"tl.fromTo('#{p}-fj{i}',{{y:20,opacity:0}},{{y:0,opacity:1,duration:.2,ease:'back.out(2)'}},{t.get(f'fj{i}', t.get('flujo', .5) + i * .25):.3f});" for i in range(len(P.get("flujo", [])))))
    return h, css, js


# ---------------------------------------------------------------- dos publicaciones comparadas
def c_posts(p, t, d, P):
    """Dos publicaciones lado a lado: la buena (resaltada, con agenda/filas y muchas respuestas) frente a la floja
    (lista de funciones, pocas respuestas). `a` y `b`: {nombre, usuario, texto, filas|chips, likes, resp}; `pildora` bajo la buena."""
    def post(k, Q, buena):
        filas = ""
        if Q.get("filas"):
            filas = (f'<div class="ph">{esc(Q.get("cab",""))}</div>' +
                     "".join(f'<div class="pr"><span>{esc(a)}</span><b class="{"mal" if m else "ok"}">{esc(b)}</b></div>' for a, b, m in Q["filas"]))
        if Q.get("chips"):
            filas = (f'<div class="ph">{esc(Q.get("cab",""))}</div><div class="pcs">' +
                     "".join(f'<span><i>✦</i>{esc(c)}</span>' for c in Q["chips"]) + "</div>")
        resp = Q.get("resp", "")
        return (f'<div class="card post{" buena" if buena else ""}" id="{p}-{k}"><div class="row" style="gap:14px"><i class="pav"></i><div><div style="font:700 30px Outfit">{esc(Q.get("nombre",""))}</div>'
                f'<div style="font:500 19px Outfit;color:var(--muted)">{esc(Q.get("usuario",""))}</div></div><span style="margin-left:auto;color:var(--muted)">···</span></div>'
                f'<div class="ptx">{esc(Q.get("texto",""))}</div>{filas}'
                f'<div class="row pft"><span>♥ {esc(Q.get("likes",""))}</span><span class="{"ac" if buena else ""}">💬 {esc(resp)}</span></div></div>')
    h = (f'<div class="pw">{post("a", P.get("a", {}), True)}{post("b", P.get("b", {}), False)}</div>'
         + (f'<div class="ppl" id="{p}-pl">✓ {esc(P["pildora"])}</div>' if P.get("pildora") else ""))
    css = f"""#{p} .pw{{position:absolute;left:80px;right:80px;top:{P.get('y', 600)}px;display:flex;gap:22px;align-items:flex-start}}
#{p} .post{{position:relative;flex:1;padding:24px 24px 20px;border-radius:26px}}
#{p} .post.buena{{border:3px solid var(--accent);box-shadow:0 26px 70px color-mix(in srgb,var(--accent) 30%,transparent)}}
#{p} .pav{{width:58px;height:58px;border-radius:50%;background:radial-gradient(circle at 50% 38%,#fff 0 22%,transparent 23%),radial-gradient(circle at 50% 100%,#fff 0 38%,transparent 39%),color-mix(in srgb,var(--accent) 55%,#e9c7e3);flex:none}}
#{p} .ptx{{font:700 34px Outfit;line-height:1.15;margin:18px 0 16px;letter-spacing:-.015em}}
#{p} .ph{{font:500 19px Outfit;color:var(--muted);padding:10px 0;border-top:1px solid var(--line)}}
#{p} .pr{{display:flex;align-items:center;gap:14px;margin:7px 0;font:500 20px 'JetBrains Mono',monospace;color:var(--muted)}}
#{p} .pr b{{flex:1;font:600 21px Outfit;padding:7px 14px;border-radius:9px;border-left:4px solid var(--accent);background:color-mix(in srgb,var(--accent) 14%,var(--card));color:var(--accent)}}
#{p} .pr b.mal{{border:2px solid #E5484D;border-left-width:4px;background:color-mix(in srgb,#E5484D 12%,var(--card));color:#E5484D}}
#{p} .pcs{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
#{p} .pcs span{{font:600 20px Outfit;padding:10px 12px;border:1px solid var(--line);border-radius:10px;display:flex;gap:8px;align-items:center}}
#{p} .pcs i{{font-style:normal;color:var(--accent);font-size:16px}}
#{p} .pft{{gap:26px;margin-top:16px;font:500 21px Outfit;color:var(--muted)}}
#{p} .pft .ac{{color:var(--accent);font-weight:700}}
#{p} .ppl{{position:absolute;left:250px;top:{P.get('pildora_y', 1420)}px;background:var(--accent);color:#fff;font:700 40px Outfit;padding:12px 34px;border-radius:999px;box-shadow:0 16px 40px color-mix(in srgb,var(--accent) 45%,transparent);opacity:0}}"""
    js = (f"tl.fromTo('#{p}-a',{{y:70,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.02);"
          f"tl.fromTo('#{p}-b',{{y:70,opacity:0}},{{y:0,opacity:1,duration:.3,ease:'power3.out'}},0.12);"
          f"tl.fromTo('#{p} .pr,#{p} .pcs span',{{x:-16,opacity:0}},{{x:0,opacity:1,duration:.14,stagger:.05}},{t.get('filas', .35)});"
          f"tl.fromTo('#{p}-pl',{{scale:.5,opacity:0}},{{scale:1,opacity:1,duration:.24,ease:'back.out(3)'}},{t.get('pildora', .9)});")
    return h, css, js


# ---------------------------------------------------------------- piezas three.js (suelo, esfera, portátil, móvil)
# Cada una dibuja en su propio <canvas> desde el tiempo del vídeo (evento hf-seek): tiempo local = tiempo - inicio de
# la escena (P["_t0"], lo pone construir.py). Usa ./lib/three.module.js, que construir.py copia si hace falta.

def _gl(p, P, d, cuerpo, z=0):
    t0 = P.get("_t0", 0)
    return f"""<canvas id="{p}-gl" width="{W}" height="{H}" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;z-index:{z}"></canvas>
<script>window.__hf=window.__hf||{{}};window.__hf.buildReady=window.__hf.buildReady||{{}};
window.__hf.buildReady["{p}-gl"]=new Promise(r=>{{window["__rdy_{p}"]=r;}});</script>
<script type="module">
import * as THREE from './lib/three.module.js';
const T0={t0}, DUR={d}, W={W}, H={H};
const ACC=new THREE.Color(getComputedStyle(document.getElementById('{p}')||document.body).getPropertyValue('--accent').trim()||'#B842AC');
let seed=4242; const rnd=()=>((seed=Math.imul(seed^seed>>>15,2246822507)+0x6D2B79F5|0)>>>0)/4294967296;
const ease=x=>1-Math.pow(1-Math.min(1,Math.max(0,x)),3);
const back=x=>{{x=Math.min(1,Math.max(0,x));const c=1.70158*1.6;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2);}};
const R=new THREE.WebGLRenderer({{canvas:document.getElementById('{p}-gl'),antialias:true,alpha:true,preserveDrawingBuffer:true}});
R.setPixelRatio(1);R.setSize(W,H,false);R.setClearColor(0x000000,0);R.outputColorSpace=THREE.SRGBColorSpace;
const scene=new THREE.Scene();
function disco(){{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d');
 const gr=g.createRadialGradient(32,32,0,32,32,32);gr.addColorStop(0,'rgba(255,255,255,1)');gr.addColorStop(.45,'rgba(255,255,255,1)');gr.addColorStop(.6,'rgba(255,255,255,0)');
 g.fillStyle=gr;g.fillRect(0,0,64,64);const t=new THREE.CanvasTexture(c);return t;}}
function halo(){{const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d');
 const gr=g.createRadialGradient(64,64,0,64,64,64);gr.addColorStop(0,'rgba(255,255,255,.9)');gr.addColorStop(.25,'rgba(255,255,255,.35)');gr.addColorStop(1,'rgba(255,255,255,0)');
 g.fillStyle=gr;g.fillRect(0,0,128,128);return new THREE.CanvasTexture(c);}}
await document.fonts.load('700 40px Outfit').catch(()=>{{}});
{cuerpo}
function go(gt){{const lt=gt-T0; if(lt<-0.05||lt>DUR+0.05) return; draw(Math.max(0,lt)); R.render(scene,cam);}}
window.addEventListener('hf-seek',e=>go(e.detail.time));
draw(0); R.render(scene,cam); window["__rdy_{p}"] && window["__rdy_{p}"]();
</script>"""


def c_suelo(p, t, d, P):
    """Cifra gigante sobre un suelo de puntos en 3D: la cámara avanza despacio y los cuadritos se encienden."""
    val = P.get("valor", 2.9); dec = P.get("decimales", 1); at = t.get("n", 0.15)
    cuerpo = f"""
const BG=new THREE.Color(getComputedStyle(document.getElementById('{p}')).getPropertyValue('--bg').trim()||'#151317');
scene.fog=new THREE.Fog(BG,700,3000);
const cam=new THREE.PerspectiveCamera(38,W/H,1,5000);
const pos=[];for(let x=-1400;x<=1400;x+=40)for(let z=-3200;z<=300;z+=40)pos.push(x,0,z);
const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
const pts=new THREE.Points(g,new THREE.PointsMaterial({{size:11,map:disco(),transparent:true,opacity:.7,color:0xffffff,depthWrite:false,fog:true}}));scene.add(pts);
const NP={P.get("pines", 40)};const pins=[];for(let i=0;i<NP;i++)pins.push({{x:Math.round((rnd()-.5)*1800/40)*40,z:Math.round((-200-rnd()*1700)/40)*40,d:rnd()*1.1}});
const box=new THREE.InstancedMesh(new THREE.BoxGeometry(26,10,26),new THREE.MeshBasicMaterial({{color:ACC,fog:true}}),NP);scene.add(box);
const hg=new THREE.BufferGeometry();hg.setAttribute('position',new THREE.Float32BufferAttribute(pins.flatMap(q=>[q.x,6,q.z]),3));
hg.setAttribute('size',new THREE.Float32BufferAttribute(pins.map(()=>0),1));
const hm=new THREE.PointsMaterial({{size:150,map:halo(),color:ACC,transparent:true,opacity:.9,depthWrite:false,blending:THREE.AdditiveBlending,fog:true}});
const hal=new THREE.Points(hg,hm);scene.add(hal);
const M=new THREE.Matrix4(),Q=new THREE.Quaternion(),S=new THREE.Vector3(),V=new THREE.Vector3();
function draw(lt){{
  cam.position.set(Math.sin(lt*.6)*30,250,420-lt*70);cam.lookAt(0,0,-900-lt*70);
  let on=0;
  pins.forEach((q,i)=>{{const k=back((lt-{at}-.2-q.d)/.25);const s=Math.max(1e-4,k);if(k>.5)on++;
    V.set(q.x,5,q.z);S.set(s,s,s);M.compose(V,Q,S);box.setMatrixAt(i,M);}});
  box.instanceMatrix.needsUpdate=true; hm.opacity=.9*Math.min(1,on/NP*1.5);
}}"""
    h = (_gl(p, P, d, cuerpo) +
         f"""<div class="sv"><i class="bx" id="{p}-bx"></i><span id="{p}-n">0</span><small>{esc(P.get('sufijo','%'))}</small></div>
<div class="row" style="position:absolute;left:150px;right:150px;top:1010px;justify-content:space-between"><span class="lab" style="font-size:20px">{esc(P.get('izq',''))}</span><span class="tg2" id="{p}-tg">{esc(P.get('chip',''))}</span></div>""")
    css = f"""#{p} .sv{{position:absolute;left:0;right:0;top:640px;text-align:center;font:800 260px Outfit;letter-spacing:-.05em;color:var(--ink)}}
#{p} .sv span,#{p} .sv small{{position:relative}}
#{p} .sv small{{font-size:150px}}
#{p} .sv .bx{{position:absolute;left:180px;right:180px;top:40px;bottom:30px;background:color-mix(in srgb,var(--accent) 22%,transparent);border:5px solid var(--accent);border-radius:16px;transform-origin:0 50%;transform:scaleX(0)}}
#{p} .tg2{{background:var(--accent);color:#fff;font:700 24px Outfit;padding:8px 18px;border-radius:999px}}"""
    js = fmt_js() + contar_js(p, f"{p}-n", val, at, 0.5, P.get("sep", "."), dec) + caja_js(f"{p}-bx", t.get("caja", at + 0.55))
    return h, css, js


def c_esfera(p, t, d, P):
    """Cifra con recuadro a la izquierda y una esfera de puntos que gira a la derecha (como el «13,000»)."""
    at = t.get("n", 0.2)
    minis = "".join(f'<div class="mini" id="{p}-m{i}"><div class="lab" style="font-size:18px">{esc(m[0])}</div><div class="mv">{esc(m[1])}</div></div>'
                    for i, m in enumerate(P.get("minis", [])))  # [[etiqueta, valor]]; sin minis no se dibuja nada
    cuerpo = f"""
const cam=new THREE.PerspectiveCamera(30,W/H,10,6000);cam.position.set(0,0,(H/2)/Math.tan(15*Math.PI/180));cam.lookAt(0,0,0);
const N={P.get("puntos", 1600)},Rr={P.get("radio", 230)};const pos=[],col=[],big=[];
const pale=new THREE.Color('#ffffff').lerp(ACC,.35);
for(let i=0;i<N;i++){{const y=1-(i/(N-1))*2,r=Math.sqrt(1-y*y),th=i*2.399963;pos.push(Math.cos(th)*r*Rr,y*Rr,Math.sin(th)*r*Rr);
  const c=rnd()<.55?ACC:pale;col.push(c.r,c.g,c.b);if(rnd()<.07)big.push(Math.cos(th)*r*Rr,y*Rr,Math.sin(th)*r*Rr);}}
const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));
const grp=new THREE.Group();grp.position.set({P.get("x", 230)},{P.get("y", 330)},0);scene.add(grp);
const mat=new THREE.PointsMaterial({{size:14,map:disco(),vertexColors:true,transparent:true,depthWrite:false}});grp.add(new THREE.Points(g,mat));
const g2=new THREE.BufferGeometry();g2.setAttribute('position',new THREE.Float32BufferAttribute(big,3));
const m2=new THREE.PointsMaterial({{size:70,map:halo(),color:ACC,transparent:true,depthWrite:false,blending:THREE.NormalBlending}});grp.add(new THREE.Points(g2,m2));
function draw(lt){{const k=ease((lt-.05)/.45);grp.scale.setScalar(Math.max(1e-4,.55+.45*k));mat.opacity=k;m2.opacity=k*(.6+.4*Math.sin(lt*5));
  grp.rotation.set(.35,lt*.7,.12);}}"""
    h = (_gl(p, P, d, cuerpo) +
         f"""<div class="ev"><i class="bx" id="{p}-bx"></i><span id="{p}-n">0</span></div>
<div class="lab" style="position:absolute;left:110px;top:{560+250}px;font-size:22px">{esc(P.get('etiqueta',''))}</div>
<div class="tag2" id="{p}-tg">{esc(P.get('chip',''))}</div>
""" + (f'<div style="position:absolute;left:110px;right:110px;top:1150px;display:flex;gap:24px">{minis}</div>' if minis else ""))
    css = f"""#{p} .ev{{position:absolute;left:100px;top:560px;font:800 150px Outfit;letter-spacing:-.04em;color:var(--ink);padding:0 18px}}
#{p} .ev span{{position:relative}}
#{p} .ev .bx{{position:absolute;inset:8px -4px;background:color-mix(in srgb,var(--accent) 22%,transparent);border:4px solid var(--accent);border-radius:10px;transform-origin:0 50%;transform:scaleX(0)}}
#{p} .tag2{{position:absolute;left:110px;top:{560+300}px;background:var(--accent);color:#fff;font:700 26px Outfit;padding:8px 20px;border-radius:999px;opacity:0}}
#{p} .mini{{flex:1;padding:26px 28px;border-radius:26px;border:2px solid var(--line);background:var(--card);box-shadow:0 20px 50px rgba(0,0,0,.08)}}
#{p} .mini .mv{{font:700 44px Outfit;color:var(--ink);margin-top:8px;letter-spacing:-.02em}}"""
    js = (fmt_js() + contar_js(p, f"{p}-n", P.get("n", 13000), at, 0.55, P.get("sep", "."))
          + caja_js(f"{p}-bx", t.get("caja", at + 0.6))
          + f"tl.fromTo('#{p}-tg',{{scale:.6,opacity:0}},{{scale:1,opacity:1,duration:.2,ease:'back.out(3)'}},{at}+.4);"
          f"tl.fromTo('#{p} .mini',{{y:50,opacity:0}},{{y:0,opacity:1,duration:.25,stagger:.1,ease:'power3.out'}},{at}+.5);")
    return h, css, js


def _pantalla_js(P, tipo):
    """Dibuja la app en un canvas 2D (textura de la pantalla), con filas que aparecen con el tiempo."""
    filas = json.dumps(P.get("filas", []), ensure_ascii=False)
    tf = json.dumps(P.get("_t_filas", []))
    return f"""
const SC=document.createElement('canvas');SC.width={1024 if tipo == 'portatil' else 512};SC.height={640 if tipo == 'portatil' else 1080};const sx=SC.getContext('2d');
const tex=new THREE.CanvasTexture(SC);tex.colorSpace=THREE.SRGBColorSpace;tex.anisotropy=8;
const FILAS={filas}, TF={tf}, ACCS='#'+ACC.getHexString();
function rr(x,y,w,h,r,c){{sx.fillStyle=c;sx.beginPath();sx.roundRect(x,y,w,h,r);sx.fill();}}
function pantalla(lt){{const w=SC.width,h=SC.height;sx.clearRect(0,0,w,h);rr(0,0,w,h,0,'#ffffff');
  {"rr(0,0,120,h,0,'#1d1e22');sx.fillStyle=ACCS;sx.font='700 54px Outfit';sx.fillText('✦',34,86);for(let i=0;i<4;i++)rr(30,150+i*60,60,14,7,'#43464c');const X=160;" if tipo == 'portatil' else "rr(0,0,w,90,0,'#f3f0f4');rr(w/2-70,26,140,36,18,'#111');const X=36;"}
  sx.fillStyle='#8f949a';sx.font='600 22px "JetBrains Mono",monospace';sx.fillText({json.dumps(P.get('app', ''))}.toUpperCase(),X,{60 if tipo == 'portatil' else 150});
  sx.fillStyle='#202323';sx.font='700 40px Outfit';sx.fillText({json.dumps(P.get('titulo', ''), ensure_ascii=False)},X,{110 if tipo == 'portatil' else 200});
  FILAS.forEach((f,i)=>{{const a=Math.min(1,Math.max(0,(lt-(TF[i]??(.35+i*.12)))/.15));if(a<=0)return;sx.globalAlpha=a;
    {"const y=150+i*64;rr(X,y,w-X-40,52,10,i%2?'#f6f4f7':'#fbfafb');rr(X+14,y+16,20,20,6,ACCS);sx.fillStyle='#202323';sx.font='500 28px Outfit';sx.fillText(f,X+50,y+36);" if tipo == 'portatil' else
     "const y=250+i*150,me=i%2==1;const bw=Math.min(380,30+sx.measureText(f).width*1.15);rr(me?w-bw-30:30,y,bw,110,26,me?ACCS:'#f1eef2');sx.fillStyle=me?'#fff':'#202323';sx.font='600 30px Outfit';sx.fillText(f,(me?w-bw-30:30)+24,y+66);"}
    sx.globalAlpha=1;}});
  const bt=Math.min(1,Math.max(0,(lt-{P.get('_t_boton', 0.9)})/.15));if(bt>0&&{json.dumps(bool(P.get('boton')))}){{sx.globalAlpha=bt;sx.font='700 28px Outfit';const bw=sx.measureText({json.dumps(P.get('boton', ''), ensure_ascii=False)}).width+50;
    rr(w-bw-30,h-80,bw,56,14,ACCS);sx.fillStyle='#fff';sx.fillText({json.dumps(P.get('boton', ''), ensure_ascii=False)},w-bw-5,h-42);sx.globalAlpha=1;}}
  tex.needsUpdate=true;}}"""


def _aparato(p, t, d, P, tipo):
    P = dict(P, _t_filas=[t.get(f"f{i}", 0.35 + i * 0.12) for i in range(len(P.get("filas", [])))], _t_boton=t.get("boton", 0.9))
    if tipo == "portatil":
        modelo = """
const base=new THREE.Mesh(new THREE.BoxGeometry(980,26,640),new THREE.MeshStandardMaterial({color:0xc9ccd1,metalness:.35,roughness:.35}));base.position.set(0,-13,0);dev.add(base);
const pad=new THREE.Mesh(new THREE.BoxGeometry(300,2,180),new THREE.MeshStandardMaterial({color:0xb7bac0,roughness:.5}));pad.position.set(0,1,190);dev.add(pad);
const lid=new THREE.Group();lid.position.set(0,0,-320);dev.add(lid);
const shell=new THREE.Mesh(new THREE.BoxGeometry(980,640,18),new THREE.MeshStandardMaterial({color:0x1d1e22,metalness:.3,roughness:.4}));shell.position.set(0,320,-9);lid.add(shell);
const scr=new THREE.Mesh(new THREE.PlaneGeometry(920,575),new THREE.MeshBasicMaterial({map:tex,toneMapped:false}));scr.position.set(0,322,1);lid.add(scr);
function pose(lt){const o=ease((lt-.02)/.55);lid.rotation.x=-(1-o)*1.25-.18;dev.rotation.y=-.32+Math.sin(lt*.8)*.06;dev.position.set(-60,-260+(1-o)*-160,0);}"""
        cam = "cam.position.set(0,1250,3300);cam.lookAt(0,-60,0);"
    else:
        modelo = """
const body=new THREE.Mesh(new THREE.BoxGeometry(400,820,44),new THREE.MeshStandardMaterial({color:0x121214,metalness:.5,roughness:.3}));dev.add(body);
const scr=new THREE.Mesh(new THREE.PlaneGeometry(372,790),new THREE.MeshBasicMaterial({map:tex,toneMapped:false}));scr.position.z=22.5;dev.add(scr);
function pose(lt){const o=ease((lt-.02)/.5);dev.rotation.set(-.12,-.42+Math.sin(lt*.9)*.08+(1-o)*.6,.04);dev.position.set(40,-120+(1-o)*-300+Math.sin(lt*1.3)*8,0);}"""
        cam = "cam.position.set(0,0,3000);cam.lookAt(0,0,0);"
    cuerpo = (_pantalla_js(P, tipo) + f"""
const cam=new THREE.PerspectiveCamera(32,W/H,10,8000);{cam}
scene.add(new THREE.HemisphereLight(0xffffff,0x60636a,1.6));const kl=new THREE.DirectionalLight(0xffffff,2.2);kl.position.set(-600,900,800);scene.add(kl);
const rim=new THREE.DirectionalLight(ACC.getHex(),1.2);rim.position.set(700,-200,-400);scene.add(rim);
const dev=new THREE.Group();scene.add(dev);""" + modelo + """
function draw(lt){pantalla(lt);pose(lt);}""")
    h = _gl(p, P, d, cuerpo) + (f'<div class="chipf" id="{p}-cf">{esc(P["chip"])}</div>' if P.get("chip") else "")
    css = f"""#{p} .chipf{{position:absolute;left:0;right:0;margin:auto;width:max-content;top:{P.get('chip_y', 1480 if tipo == 'portatil' else 620)}px;background:var(--ink);color:var(--card);font:700 34px Outfit;padding:14px 30px;border-radius:999px;opacity:0;z-index:2}}"""
    js = f"tl.fromTo('#{p}-cf',{{y:-20,scale:.7,opacity:0}},{{y:0,scale:1,opacity:1,duration:.22,ease:'back.out(2.5)'}},{t.get('chip', .5)});" if P.get("chip") else ""
    return h, css, js


def c_portatil(p, t, d, P):
    """Portátil 3D que se abre, con la app en la pantalla (textura dibujada fotograma a fotograma)."""
    return _aparato(p, t, d, P, "portatil")


def c_movil(p, t, d, P):
    """Móvil 3D que gira un poco, con mensajes de chat que van apareciendo en la pantalla."""
    return _aparato(p, t, d, P, "movil")


# ---------------------------------------------------------------- más piezas three.js: mapa de cubos, barras 3D, anillo 3D
def _luces(cam_z=True):
    return """
const cam=new THREE.PerspectiveCamera(30,W/H,10,9000);cam.position.set(0,0,(H/2)/Math.tan(15*Math.PI/180));cam.lookAt(0,0,0);
scene.add(new THREE.HemisphereLight(0xffffff,0x6a6070,1.5));const kl=new THREE.DirectionalLight(0xffffff,2.1);kl.position.set(-500,900,700);scene.add(kl);
const rim=new THREE.DirectionalLight(ACC.getHex(),1.3);rim.position.set(700,-300,-500);scene.add(rim);
function pip(x,y,P){let c=false;for(let i=0,j=P.length-1;i<P.length;j=i++){const[x1,y1]=P[i],[x2,y2]=P[j];if((y1>y)!=(y2>y)&&x<(x2-x1)*(y-y1)/(y2-y1)+x1)c=!c;}return c;}
const V3=new THREE.Vector3();
function aPantalla(obj,x,y,z){V3.set(x,y,z);obj.localToWorld(V3);V3.project(cam);return [(V3.x+1)/2*W,(1-V3.y)/2*H];}"""


PLAY = [(.18, .08), (.92, .5), (.18, .92)]


def c_mapa3d(p, t, d, P):
    """Cubos 3D que suben del suelo en ola y forman una figura (`forma`, polígono 0..1; por defecto la península;
    "play" = triángulo de reproducir). Opcional: `cifra` grande encima con recuadro y `chip`."""
    forma = P.get("forma", IBERIA)
    if forma == "play":
        forma = PLAY
    cols = P.get("columnas", 26); at = t.get("n", 0.3)
    cuerpo = _luces() + f"""
const FORMA={json.dumps(forma)}, C={cols}, SZ=900/C, ROWS=Math.round(C*{P.get("alto", 0.85)});
const cells=[];
for(let gy=0;gy<ROWS;gy++)for(let gx=0;gx<C;gx++){{const x=(gx+.5)/C,y=(gy+.5)/ROWS;if(!pip(x,y,FORMA))continue;
  const c=new THREE.Color('#ffffff').lerp(ACC,.35+rnd()*.65);cells.push({{x:(x-.5)*900,z:(y-.5)*ROWS*SZ,d:Math.hypot(x-.5,y-.5),h:30+rnd()*({P.get("relieve", 110)}),c}});}}
const box=new THREE.InstancedMesh(new THREE.BoxGeometry(SZ*.82,1,SZ*.82),new THREE.MeshStandardMaterial({{roughness:.45,metalness:.05}}),cells.length);
cells.forEach((q,i)=>box.setColorAt(i,q.c));
const grp=new THREE.Group();grp.add(box);scene.add(grp);grp.position.set(0,{P.get("y", -40)},0);
const M=new THREE.Matrix4(),Q=new THREE.Quaternion(),S=new THREE.Vector3(),V=new THREE.Vector3();
function draw(lt){{grp.rotation.set({P.get("inclina", 0.95)},-.35+lt*.09,0);
  cells.forEach((q,i)=>{{const k=back((lt-.05-q.d*1.3)/.35);const h=Math.max(1e-3,q.h*k+(k>0?6*Math.sin(lt*3+q.d*12):0));
    V.set(q.x,h/2,q.z);S.set(1,h,1);M.compose(V,Q,S);box.setMatrixAt(i,M);}});box.instanceMatrix.needsUpdate=true;}}"""
    h = _gl(p, P, d, cuerpo)
    css = ""
    js = ""
    if P.get("cifra") is not None:
        h += f'<div class="m3v"><i class="bx" id="{p}-bx"></i><span id="{p}-n">0</span><small>{esc(P.get("sufijo",""))}</small></div>'
        css += f"""#{p} .m3v{{position:absolute;left:0;right:0;margin:auto;width:max-content;top:{P.get('cifra_y', 1330)}px;font:800 150px Outfit;letter-spacing:-.045em;color:var(--ink);padding:0 24px}}
#{p} .m3v span,#{p} .m3v small{{position:relative}} #{p} .m3v small{{font-size:80px}}
#{p} .m3v .bx{{position:absolute;inset:14px -2px 8px;background:color-mix(in srgb,var(--accent) 22%,transparent);border:4px solid var(--accent);border-radius:8px;transform-origin:0 50%;transform:scaleX(0)}}"""
        js += fmt_js() + contar_js(p, f"{p}-n", P["cifra"], at, 0.5, P.get("sep", "."), P.get("decimales", 0)) + caja_js(f"{p}-bx", t.get("caja", at + 0.5))
    return h, css, js


def c_barras3d(p, t, d, P):
    """Barras 3D con luz que crecen; la `dest` en acento. Etiquetas HTML (valor arriba, nombre abajo) que siguen a
    cada barra mientras la cámara gira. `barras`: [{"et","v","dest"}], `titulo`, `sufijo`, `dec`."""
    bs = P.get("barras", []); mx = max((b["v"] for b in bs), default=1); n = len(bs); at = t.get("barras", 0.2)
    datos = json.dumps([{"v": b["v"], "h": 560 * b["v"] / mx, "dest": bool(b.get("dest"))} for b in bs])
    cuerpo = _luces() + f"""
const B={datos}, N=B.length, GAP=210, X0=-(N-1)*GAP/2;
const grp=new THREE.Group();scene.add(grp);grp.position.set(0,{P.get("y", -330)},0);
const base=new THREE.Mesh(new THREE.BoxGeometry(N*GAP+140,14,330),new THREE.MeshStandardMaterial({{color:new THREE.Color('#ffffff').lerp(ACC,.12),roughness:.6}}));base.position.y=-7;grp.add(base);
const bars=B.map((b,i)=>{{const m=new THREE.Mesh(new THREE.BoxGeometry(150,1,150),new THREE.MeshStandardMaterial({{color:b.dest?ACC:new THREE.Color('#ffffff').lerp(ACC,.38),roughness:.35,metalness:.08,emissive:b.dest?ACC:0x000000,emissiveIntensity:b.dest?.18:0}}));
  m.position.x=X0+i*GAP;grp.add(m);return m;}});
const vals=[...Array(N)].map((_,i)=>document.getElementById('{p}-bv'+i)), labs=[...Array(N)].map((_,i)=>document.getElementById('{p}-bn'+i));
const fmt=(v,dec)=>{{const s=v.toFixed(dec);return s.replace('.',',');}};
function draw(lt){{grp.rotation.set(.32,-.5+lt*.12,0);
  B.forEach((b,i)=>{{const k=ease((lt-{at}-i*.08)/.5);const h=Math.max(1,b.h*k);bars[i].scale.y=h;bars[i].position.y=h/2;
    const [sx,sy]=aPantalla(grp,bars[i].position.x,h+30,0);vals[i].style.transform=`translate(${{sx-110}}px,${{sy-80}}px)`;vals[i].textContent=fmt(b.v*k,{P.get("dec", 0)})+'{P.get("sufijo", "")}';
    vals[i].style.opacity=k>.02?1:0;const [lx,ly]=aPantalla(grp,bars[i].position.x,-10,170);labs[i].style.transform=`translate(${{lx-110}}px,${{ly+14}}px)`;}});}}"""
    lab = "".join(f'<div class="b3v{" de" if b.get("dest") else ""}" id="{p}-bv{i}">0</div><div class="b3n" id="{p}-bn{i}">{esc(b["et"])}</div>' for i, b in enumerate(bs))
    h = _gl(p, P, d, cuerpo) + lab + (f'<div class="b3t"><span class="lab">{esc(P.get("titulo",""))}</span></div>' if P.get("titulo") else "")
    css = f"""#{p} .b3v,#{p} .b3n{{position:absolute;left:0;top:0;width:220px;text-align:center;z-index:2}}
#{p} .b3v{{font:800 52px Outfit;color:var(--ink);letter-spacing:-.03em;opacity:0}}
#{p} .b3v.de{{color:#fff;background:var(--accent);border-radius:16px;width:200px;margin-left:10px;padding:2px 0 6px;box-shadow:0 14px 34px color-mix(in srgb,var(--accent) 45%,transparent)}}
#{p} .b3n{{font:600 24px Outfit;color:var(--muted)}}
#{p} .b3t{{position:absolute;left:0;right:0;top:{P.get('titulo_y', 520)}px;text-align:center}}"""
    return h, css, ""


def c_anillo3d(p, t, d, P):
    """Anillo 3D (toro) que se llena hasta `pct`, inclinado y girando despacio, con la cifra en el centro."""
    pct = P.get("pct", 59); at = t.get("n", 0.2)
    cuerpo = _luces() + f"""
const grp=new THREE.Group();scene.add(grp);grp.position.set(0,{P.get("y", 0)},0);
const pista=new THREE.Mesh(new THREE.TorusGeometry(250,38,24,160),new THREE.MeshStandardMaterial({{color:new THREE.Color('#ffffff').lerp(ACC,.2),roughness:.6,transparent:true,opacity:.55}}));grp.add(pista);
const mat=new THREE.MeshStandardMaterial({{color:ACC,roughness:.28,metalness:.15,emissive:ACC,emissiveIntensity:.15}});
let arco=new THREE.Mesh(new THREE.TorusGeometry(250,46,24,8,.01),mat);grp.add(arco);let ult=-1;
const bolas=new THREE.InstancedMesh(new THREE.SphereGeometry(9,12,8),new THREE.MeshStandardMaterial({{color:ACC,roughness:.4}}),60);grp.add(bolas);
const M=new THREE.Matrix4();
for(let i=0;i<60;i++){{const a=i/60*Math.PI*2;M.makeTranslation(Math.cos(a)*330,Math.sin(a)*330,0);bolas.setMatrixAt(i,M);}}
function draw(lt){{const k=ease((lt-{at})/.6);const a=Math.max(.01,Math.PI*2*{pct}/100*k);
  if(Math.abs(a-ult)>1e-3){{grp.remove(arco);arco.geometry.dispose();arco=new THREE.Mesh(new THREE.TorusGeometry(250,46,24,Math.max(4,Math.round(160*a/6.283)),a),mat);
    arco.rotation.z=Math.PI/2;grp.add(arco);ult=a;}}
  grp.rotation.set(-.55+Math.sin(lt*.7)*.05,.35*Math.sin(lt*.5),0);bolas.rotation.z=-lt*.3;}}"""
    h = _gl(p, P, d, cuerpo) + f"""<div class="a3c"><div class="a3n"><i class="bx" id="{p}-bx"></i><span id="{p}-n">0</span><small>%</small></div><div class="lab" style="font-size:17px;max-width:330px;margin:0 auto;line-height:1.35">{esc(P.get('sub',''))}</div></div>
{f'<div class="a3b" id="{p}-bd">{esc(P["badge"])}</div>' if P.get('badge') else ''}"""
    css = f"""#{p} .a3c{{position:absolute;left:0;right:0;top:{870 + P.get('y', 0) * -1}px;text-align:center;z-index:2}}
#{p} .a3n{{position:relative;display:inline-block;font:800 140px Outfit;letter-spacing:-.045em;color:var(--ink);padding:0 20px}}
#{p} .a3n span,#{p} .a3n small{{position:relative}} #{p} .a3n small{{font-size:76px}}
#{p} .a3n .bx{{position:absolute;inset:12px -2px 8px;background:color-mix(in srgb,var(--accent) 22%,transparent);border:4px solid var(--accent);border-radius:8px;transform-origin:0 50%;transform:scaleX(0)}}
#{p} .a3b{{position:absolute;left:0;right:0;margin:auto;width:max-content;top:{1330 + P.get('y', 0) * -1}px;background:var(--accent);color:#fff;font:800 46px Outfit;padding:10px 34px 14px;border-radius:999px;box-shadow:0 18px 40px color-mix(in srgb,var(--accent) 45%,transparent);opacity:0;z-index:2}}"""
    js = (fmt_js() + contar_js(p, f"{p}-n", pct, at, 0.6) + caja_js(f"{p}-bx", t.get("caja", at + 0.65))
          + f"tl.fromTo('#{p}-bd',{{scale:.5,opacity:0}},{{scale:1,opacity:1,duration:.22,ease:'back.out(3)'}},{t.get('badge', at + 0.5)});")
    return h, css, js


CARDS_DATO = {k[2:]: v for k, v in dict(globals()).items() if k.startswith("c_")}
NECESITA_THREE = {"suelo", "esfera", "portatil", "movil", "mapa3d", "barras3d", "anillo3d"}
