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


CARDS_DATO = {k[2:]: v for k, v in dict(globals()).items() if k.startswith("c_")}
NECESITA_THREE = {"suelo", "esfera", "portatil", "movil"}
