"""Piezas que acompañan a la tarjeta principal en cualquier escena (variante «dato»), para que cada plano tenga la
densidad del original: línea de pasos con número, chips y avatares sueltos, y la nota «valores ilustrativos».
Van en la escena del plan (al lado de "tipo"), no dentro de "p":

  "pasos": {"etapas": ["COMPRADOR", "LANZAMIENTO", "MARKETING"], "activo": 0, "y": 470, "num": true}
  "chips": [{"t": "solo creadores", "x": 120, "y": 560, "estilo": "oscuro|acento|claro|avatar|suave",
             "sub": "Madrid", "at": "marca o segundos", "w": 300}]
  "nota":  "Valores ilustrativos"   (o {"t": ..., "x": 130, "y": 1490})

Devuelve (html, css, js) como las tarjetas; `t` = marcas locales en segundos."""
import html

W, H = 1080, 1920


def esc(s):
    return html.escape(str(s), quote=True)


def _cuando(v, t, defecto):
    if v is None:
        return defecto
    if isinstance(v, str):
        return t.get(v, defecto)
    return float(v)


def extras(p, t, d, S):
    h, css, js = [], [], []
    pa = S.get("pasos")
    if pa:
        et = pa.get("etapas", ["COMPRADOR", "LANZAMIENTO", "MARKETING"]); act = pa.get("activo", 0)
        y = pa.get("y", 470); x0, x1 = pa.get("x0", 150), pa.get("x1", 930)
        n = len(et); xs = [x0 + (x1 - x0) * i / max(1, n - 1) for i in range(n)]
        dots = "".join(f'<i class="pdt{" on" if i == act else (" pas" if i < act else "")}" style="left:{x - (13 if i == act else 8):.0f}px"></i>' for i, x in enumerate(xs))
        labs = "".join(f'<span class="plb{" on" if i == act else ""}" style="left:{xs[i] - 150:.0f}px">{esc(e)}</span>' for i, e in enumerate(et))
        num = (f'<div class="pnum" id="{p}-pn" style="left:{xs[act] - 46:.0f}px">{act + 1}</div>' if pa.get("num", True) else "")
        h.append(f'<div class="pasos" id="{p}-pasos" style="top:{y}px"><div class="pln"></div>'
                 f'<div class="plf" id="{p}-plf" style="left:{x0}px;width:{xs[act] - x0:.0f}px"></div>{dots}{labs}{num}</div>')
        css.append(f"""#{p} .pasos{{position:absolute;left:0;right:0;height:120px;z-index:3}}
#{p} .pln{{position:absolute;left:{x0}px;width:{x1 - x0}px;top:0;height:3px;background:var(--line)}}
#{p} .plf{{position:absolute;top:-1px;height:5px;background:var(--accent);transform-origin:0 50%}}
#{p} .pdt{{position:absolute;top:-7px;width:16px;height:16px;border-radius:50%;background:var(--line)}}
#{p} .pdt.pas{{background:var(--accent)}}
#{p} .pdt.on{{top:-12px;width:26px;height:26px;background:var(--accent);box-shadow:0 0 0 8px color-mix(in srgb,var(--accent) 22%,transparent)}}
#{p} .plb{{position:absolute;top:26px;width:300px;text-align:center;font:600 19px 'JetBrains Mono',monospace;letter-spacing:.12em;color:var(--muted)}}
#{p} .plb.on{{color:var(--accent)}}
#{p} .pnum{{position:absolute;top:62px;width:92px;height:92px;border-radius:50%;background:var(--accent);color:#fff;font:800 56px Outfit;display:flex;align-items:center;justify-content:center;box-shadow:0 14px 34px color-mix(in srgb,var(--accent) 45%,transparent)}}""")
        js.append(f"tl.fromTo('#{p}-pasos',{{opacity:0,y:-14}},{{opacity:1,y:0,duration:.2,ease:'power2.out'}},0.03);"
                  f"tl.fromTo('#{p}-plf',{{scaleX:0}},{{scaleX:1,duration:.35,ease:'power2.inOut'}},0.1);")
        if pa.get("num", True):
            js.append(f"tl.fromTo('#{p}-pn',{{scale:0}},{{scale:1,duration:.24,ease:'back.out(3)'}},{_cuando(pa.get('at'), t, 0.35)});")

    chips = S.get("chips", [])
    if chips:
        css.append(f"""#{p} .xc{{position:absolute;z-index:4;font:700 30px Outfit;padding:12px 26px;border-radius:999px;white-space:nowrap;box-shadow:0 14px 34px rgba(0,0,0,.12)}}
#{p} .xc.oscuro{{background:#141316;color:#fff;font-size:40px;padding:14px 32px}}
#{p} .xc.acento{{background:var(--accent);color:#fff;font-size:40px;padding:12px 32px;box-shadow:0 16px 40px color-mix(in srgb,var(--accent) 45%,transparent)}}
#{p} .xc.claro{{background:var(--card);color:var(--ink);border:1.5px solid var(--line)}}
#{p} .xc.suave{{background:color-mix(in srgb,var(--accent) 14%,var(--card));color:var(--accent);font-size:26px;padding:8px 20px}}
#{p} .xc.avatar{{display:flex;align-items:center;gap:14px;background:var(--card);color:var(--ink);border:1.5px solid var(--line);border-radius:22px;padding:12px 22px 12px 12px;font-size:28px}}
#{p} .xc.avatar.grande{{padding:20px 30px 20px 20px;font-size:38px}}
#{p} .xc .av{{width:54px;height:54px;border-radius:50%;background:radial-gradient(circle at 50% 38%,#fff 0 22%,transparent 23%),radial-gradient(circle at 50% 100%,#fff 0 38%,transparent 39%),color-mix(in srgb,var(--accent) 55%,#e9c7e3);border:3px solid color-mix(in srgb,var(--accent) 40%,#fff);flex:none}}
#{p} .xc.avatar.grande .av{{width:96px;height:96px}}
#{p} .xc small{{display:block;font:500 22px Outfit;color:var(--muted);margin-top:2px}}""")
        for i, c in enumerate(chips):
            est = c.get("estilo", "claro"); est_cls = est + (" grande" if c.get("grande") else "")
            w = f"width:{c['w']}px;" if c.get("w") else ""
            if est == "avatar":
                inner = f'<i class="av"></i><div>{esc(c["t"])}' + (f'<small>{esc(c["sub"])}</small>' if c.get("sub") else "") + "</div>"
            else:
                inner = esc(c["t"])
            h.append(f'<div class="xc {est_cls}" id="{p}-xc{i}" style="left:{c.get("x", 120)}px;top:{c.get("y", 560)}px;{w}">{inner}</div>')
            at = _cuando(c.get("at"), t, 0.25 + i * 0.12)
            js.append(f"tl.fromTo('#{p}-xc{i}',{{scale:.6,opacity:0,y:20}},{{scale:1,opacity:1,y:0,duration:.24,ease:'back.out(2.6)'}},{at:.3f});")

    nota = S.get("nota")
    if nota:
        if isinstance(nota, str):
            nota = {"t": nota}
        h.append(f'<div class="xnota" style="left:{nota.get("x", 130)}px;top:{nota.get("y", 1500)}px">△ {esc(nota["t"])}</div>')
        css.append(f"#{p} .xnota{{position:absolute;z-index:3;font:500 20px Outfit;color:var(--muted)}}")
    return "".join(h), "\n".join(css), "".join(js)
