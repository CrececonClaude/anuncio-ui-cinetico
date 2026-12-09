"""Capa three.js del estilo: cubos 3D iluminados para la transición de píxeles («vóxeles») y partículas con
profundidad. Se dibuja desde el tiempo de HyperFrames (evento hf-seek), así cada fotograma sale igual siempre.
La usa construir.py cuando plan.json tiene "motor": "three"."""
import json

W, H = 1080, 1920


def voxeles_html(dur, cuts, dark_after, acc, light_bg, dark_bg, cell=72, cover=0.62, n_parts=46):
    cols, rows = round(W / cell), round(H / cell) + 1
    return f"""<template>
<style>
#voxeles{{position:absolute;inset:0;pointer-events:none}}
#vx-canvas{{position:absolute;left:0;top:0;width:{W}px;height:{H}px}}
</style>
<div id="voxeles" data-composition-id="voxeles" data-width="{W}" data-height="{H}" data-layout-ignore>
<canvas id="vx-canvas" width="{W}" height="{H}"></canvas>
</div>
<script>
window.__hf = window.__hf || {{}}; window.__hf.buildReady = window.__hf.buildReady || {{}};
window.__hf.buildReady["voxeles"] = new Promise(res => {{ window.__vxReady = res; }});
const vtl = gsap.timeline({{paused:true}}); vtl.set({{}}, {{}}, {dur});
window.__timelines["voxeles"] = vtl;
</script>
<script type="module">
import * as THREE from './lib/three.module.js';
const W={W}, H={H}, CELL={cell}, COLS={cols}, ROWS={rows}, N=COLS*ROWS;
const CUTS={json.dumps(cuts)}, DARK_AFTER={json.dumps(dark_after)};
const ACC=new THREE.Color('{acc}'), LIGHT=new THREE.Color('{light_bg}'), DARKC=new THREE.Color('{dark_bg}'),
      INK=new THREE.Color('#141516'), WHITE=new THREE.Color('#ffffff');
let seed=97531; const rnd=()=>((seed=Math.imul(seed^seed>>>15,2246822507)+0x6D2B79F5|0)>>>0)/4294967296;

const canvas=document.getElementById('vx-canvas');
const renderer=new THREE.WebGLRenderer({{canvas, antialias:true, alpha:true, preserveDrawingBuffer:true}});
renderer.setPixelRatio(1); renderer.setSize(W,H,false); renderer.setClearColor(0x000000,0);
const scene=new THREE.Scene();
const FOV=28, CZ=(H/2)/Math.tan(FOV*Math.PI/360);
const cam=new THREE.PerspectiveCamera(FOV, W/H, 50, CZ*4); cam.position.set(0,0,CZ);
scene.add(new THREE.HemisphereLight(0xffffff, 0x50525a, 1.5));
const key=new THREE.DirectionalLight(0xffffff, 2.4); key.position.set(-0.6,0.9,1.0); scene.add(key);
const rim=new THREE.DirectionalLight(ACC.getHex(), 1.4); rim.position.set(0.8,-0.7,0.4); scene.add(rim);

const geo=new THREE.BoxGeometry(1,1,1);
// cuadrícula de transición
const gmat=new THREE.MeshStandardMaterial({{roughness:.42, metalness:.04}});
const grid=new THREE.InstancedMesh(geo,gmat,N); grid.frustumCulled=false; scene.add(grid);
// por transición: qué cubos, retrasos, giro y huida (todo sembrado)
const plan=CUTS.map((T,k)=>{{
  const on=[], din=[], dout=[], ax=[], vz=[], vy=[], col=[];
  const bg = DARK_AFTER[k] ? DARKC : LIGHT, other = DARK_AFTER[k] ? LIGHT : DARKC;
  for(let i=0;i<N;i++){{
    const c=i%COLS, r=Math.floor(i/COLS);
    // más densidad en el centro, como el original
    const dx=(c+.5)/COLS-.5, dy=(r+.5)/ROWS-.52, center=Math.max(0,1-Math.hypot(dx*1.1,dy*1.5)*1.9);
    const head=(r+.5)/ROWS<.22?0.25:1;
    on.push(rnd() < ({cover}*0.12 + center*{cover}*0.9)*head);
    din.push(rnd()*.12); dout.push(rnd()*.14); ax.push(rnd()<.5?1:-1);
    vz.push(20+rnd()*140); vy.push((rnd()-.2)*140);
    const v=rnd(); col.push(v<.46?bg:(v<.72?ACC:(v<.88?other:(DARK_AFTER[k]?WHITE:INK))));
  }}
  return {{T,on,din,dout,ax,vz,vy,col}};
}});
// partículas flotantes con profundidad
const pmat=new THREE.MeshStandardMaterial({{roughness:.5, metalness:0}});
const NP={n_parts};
const parts=new THREE.InstancedMesh(geo,pmat,NP); parts.frustumCulled=false; scene.add(parts);
const P=[...Array(NP)].map(()=>({{x:(rnd()-.5)*W*1.1, y:(rnd()-.5)*H, z:-700+rnd()*900, s:7+rnd()*22,
  vy:20+rnd()*45, rx:rnd()*6, ry:rnd()*6, wx:rnd()*.8, wy:rnd()*.8, c:rnd()<.55?ACC:WHITE}}));
P.forEach((p,i)=>parts.setColorAt(i,p.c));

const NB=90, BAND=new THREE.InstancedMesh(geo,new THREE.MeshStandardMaterial({{roughness:.35,emissive:ACC.getHex(),emissiveIntensity:.35}}),NB);
BAND.frustumCulled=false; scene.add(BAND);
const B=[...Array(NB)].map(()=>({{x:(rnd()-.5)*W, dy:(rnd()-.5)*70, s:10+rnd()*26, c:rnd()<.6?ACC:WHITE}}));
B.forEach((b,i)=>BAND.setColorAt(i,b.c));
const SWEEP=CUTS.map((T,k)=>k>0 && DARK_AFTER[k] && !DARK_AFTER[k-1] || (k===0 && DARK_AFTER[0]));
const M=new THREE.Matrix4(), Q=new THREE.Quaternion(), E=new THREE.Euler(), V=new THREE.Vector3(), S=new THREE.Vector3();
let lastK=-2;
const easeOut=x=>1-Math.pow(1-x,3);
function renderAt(t){{
  // transición activa
  let k=-1; for(let j=0;j<plan.length;j++) if(t>=plan[j].T-.2 && t<=plan[j].T+.5) k=j;
  if(k!==lastK && k>=0){{ for(let i=0;i<N;i++) grid.setColorAt(i, plan[k].col[i]); grid.instanceColor.needsUpdate=true; }}
  lastK=k;
  for(let i=0;i<N;i++){{
    let s=0, rx=0, ry=0, z=0, yo=0;
    if(k>=0 && plan[k].on[i]){{
      const p=plan[k], tin=p.T-.15+p.din[i], tout=p.T+.03+p.dout[i];
      if(t>=tin && t<tin+.09){{ const q=easeOut((t-tin)/.09); s=q; rx=(1-q)*Math.PI/2*p.ax[i]; }}
      else if(t>=tin+.09 && t<tout){{ s=1; }}
      else if(t>=tout){{ const q=(t-tout)/.24; if(q<1){{ s=(1-q)*(1-q*.4); z=q*p.vz[i]; yo=q*p.vy[i]; rx=q*1.6*p.ax[i]; ry=q*1.2; }} }}
    }}
    const c=i%COLS, r=Math.floor(i/COLS);
    V.set(-W/2+(c+.5)*CELL, H/2-(r+.5)*CELL+yo, z);
    E.set(rx,ry,0); Q.setFromEuler(E); S.set(CELL*.9*s+1e-4, CELL*.9*s+1e-4, CELL*.9*s*.6+1e-4);
    M.compose(V,Q,S); grid.setMatrixAt(i,M);
  }}
  grid.instanceMatrix.needsUpdate=true;
  P.forEach((p,i)=>{{
    let y=p.y + p.vy*t; y=((y+H/2)%(H*1.1)+H*1.1)%(H*1.1)-H/2;
    V.set(p.x + Math.sin(t*p.wx+p.rx)*18, y, p.z);
    E.set(p.rx+t*p.wx, p.ry+t*p.wy, 0); Q.setFromEuler(E); S.set(p.s,p.s,p.s);
    M.compose(V,Q,S); parts.setMatrixAt(i,M);
  }});
  parts.instanceMatrix.needsUpdate=true;
  let sw=-1; for(let j=0;j<CUTS.length;j++) if(SWEEP[j] && t>=CUTS[j]-.1 && t<CUTS[j]+.14) sw=j;
  B.forEach((b,i)=>{{
    let sc=0, y=0;
    if(sw>=0){{ const q=(t-(CUTS[sw]-.1))/.24; y=H/2-q*H*1.1+b.dy; sc=b.s*(1-Math.abs(q-.5)); }}
    V.set(b.x, y, 40); Q.identity(); S.set(sc+1e-4, sc*.7+1e-4, sc+1e-4); M.compose(V,Q,S); BAND.setMatrixAt(i,M);
  }});
  BAND.instanceMatrix.needsUpdate=true;
  renderer.render(scene,cam);
}}
window.addEventListener('hf-seek', e => renderAt(e.detail.time));
renderAt(0);
window.__vxReady && window.__vxReady();
</script>
</template>"""
