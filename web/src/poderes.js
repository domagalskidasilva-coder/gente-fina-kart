// Poderes visiveis: capa de energia em volta do carro, onda da buzina e faixa de nitro no asfalto.
import * as THREE from 'three';
const COLMEIA = 'float colm(vec2 p){ p*=vec2(1.1547,1.); p.y+=mod(floor(p.x),2.)*.5; p=abs(fract(p)-.5); return abs(max(p.x*1.5+p.y,p.y*2.)-1.); }';
export class Escudo {
  constructor(pai) {
    this.a = 0; this.q = 1; this.tinha = false; this.m = new THREE.Mesh(new THREE.SphereGeometry(1, 36, 22), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { t: { value: 0 }, a: { value: 0 }, q: { value: 0 } },
      vertexShader: 'varying vec3 p,n,v; uniform float q; void main(){ p=position; n=normalize(normalMatrix*normal); vec4 w=modelViewMatrix*vec4(position*(1.+q*.55),1.); v=normalize(-w.xyz); gl_Position=projectionMatrix*w; }',
      fragmentShader: `varying vec3 p,n,v; uniform float t,a,q; ${COLMEIA} void main(){ float f=pow(1.-abs(dot(normalize(n),v)),2.4); vec3 w=pow(abs(p),vec3(5.)); w/=w.x+w.y+w.z; vec3 g=p*vec3(1.5,1.1,2.5)*2.6; float e=(1.-smoothstep(.02,.13,colm(g.zy)))*w.x+(1.-smoothstep(.02,.13,colm(g.xz)))*w.y+(1.-smoothstep(.02,.13,colm(g.xy)))*w.z;
        float o=smoothstep(.86,1.,sin(p.z*3.2-t*4.6)), nasce=smoothstep(-.12,.0,a*2.3-1.15-p.y), s=smoothstep(.16,.0,abs(a*2.3-1.15-p.y))*(1.-step(.999,a)); float al=f*.78+e*(.10+f*.55+o*.34)+o*.05+s*.8; al=al*nasce*(1.-q)*(1.-q)+q*(1.-q)*e*1.6; vec3 c=mix(vec3(.10,.52,1.),vec3(.80,.97,1.),clamp(f*.5+e*.55+o*.25+s+q,0.,1.)); gl_FragColor=vec4(c,clamp(al,0.,.92)); }` }));
    this.m.scale.set(1.42, 1.02, 2.25); this.m.position.y = 0.55; this.m.renderOrder = 6; this.m.visible = false; pai.add(this.m);
  }
  passo(k, dt, t) {
    const tem = k.escudo > 0; if (tem && !this.tinha) { this.a = 0; this.q = 0; } if (!tem && this.tinha) this.q = 0.001; this.tinha = tem; this.a = Math.min(1, this.a + dt * 3.2); if (!tem && this.q > 0 && this.q < 1) this.q = Math.min(1, this.q + dt * 2.6);
    this.m.visible = tem ? k.escudo > 1.6 || Math.sin(t * 24) > -0.2 : this.q > 0 && this.q < 1; const u = this.m.material.uniforms; u.t.value = t; u.a.value = this.a; u.q.value = tem ? 0 : this.q;
  }
  solta() { this.m.geometry.dispose(); this.m.material.dispose(); }
}
// onda que sai do carro e corre pelo chao ate o alcance da buzina
export class Ondas {
  constructor(cena, n = 4) {
    const chao = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), muro = new THREE.CylinderGeometry(1, 1, 1, 56, 1, true).translate(0, 0.5, 0), base = { transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }, vs = 'varying vec3 p; void main(){ p=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }';
    this.l = Array.from({ length: n }, () => { const un = { f: { value: 1 }, cor: { value: new THREE.Color() } }, g = new THREE.Group(); g.add(new THREE.Mesh(chao, new THREE.ShaderMaterial({ ...base, uniforms: un, vertexShader: vs, fragmentShader: 'varying vec3 p; uniform float f; uniform vec3 cor; void main(){ float d=length(p.xz); float a=smoothstep(.62,.97,d)*(1.-smoothstep(.97,1.,d))+.35*(1.-smoothstep(.0,.03,abs(d-.80))); gl_FragColor=vec4(cor,a*(1.-f)*.85); }' })), new THREE.Mesh(muro, new THREE.ShaderMaterial({ ...base, uniforms: un, vertexShader: vs, fragmentShader: 'varying vec3 p; uniform float f; uniform vec3 cor; void main(){ gl_FragColor=vec4(mix(cor,vec3(1.),.35),pow(1.-p.y,2.2)*(1.-f)*.75); }' }))); g.children[1].renderOrder = g.children[0].renderOrder = 6; g.visible = false; g.traverse(o => { o.frustumCulled = false; }); cena.add(g); return { g, un, t: 9, dur: 1, r: 1, k: null }; }); this.i = 0;
  }
  solta(k, cor, r = 10, dur = 0.55, alto = 1.5) { const o = this.l[this.i = (this.i + 1) % this.l.length]; o.t = 0; o.k = k; o.r = r; o.dur = dur; o.alto = alto; o.un.cor.value.set(cor); }
  passo(dt) { for (const o of this.l) { o.t += dt; const f = o.t / o.dur; o.g.visible = f < 1; if (f >= 1) continue; const e = 1 - (1 - f) ** 2.4, r = 0.8 + o.r * e; o.un.f.value = f; o.g.position.set(o.k.x, o.k.y + 0.06, o.k.z); o.g.scale.set(r, o.alto * (0.35 + e), r); } }
  limpa() { for (const o of this.l) { o.t = 9; o.g.visible = false; } }
}
// faixa de nitro: acompanha a curva e a subida da pista
export function faixaNitro(pista, s0, lat, larg = 4.4, comp = 7) {
  const n = 12, p = [], uv = [], ix = []; for (let i = 0; i <= n; i++) for (const l of [-1, 1]) { const q = pista.ponto(s0 + (i / n - 0.5) * comp, lat + l * larg / 2); p.push(q.x, q.y + 0.035, q.z); uv.push(l, i / n); } for (let i = 0; i < n; i++) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -5, uniforms: { t: { value: 0 }, luz: { value: 0 } }, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec2 u; uniform float t,luz; void main(){ float x=abs(u.x), y=u.y*3.2-x*.62-t*1.5, k=fract(y), seta=smoothstep(.30,.34,k)*(1.-smoothstep(.70,.74,k))*(1.-smoothstep(.80,.84,x)), anda=.45+.55*smoothstep(.0,1.,fract(u.y*.8-t*1.1));
      float borda=smoothstep(.885,.90,x)*(1.-smoothstep(.955,.97,x)), halo=exp(-abs(x-.93)*16.)*.55, pontas=smoothstep(.0,.05,u.y)*(1.-smoothstep(.95,1.,u.y)); vec3 base=vec3(.020,.032,.060), azul=vec3(.05,.55,1.), claro=vec3(.72,.96,1.), quente=vec3(1.,.55,.12);
      vec3 c=base+azul*halo+mix(azul,claro,anda)*seta*(.75+.6*anda)+mix(claro,quente,.0)*borda; c+=claro*luz*(seta+.35); gl_FragColor=vec4(c,(.84+.16*max(seta,borda))*pontas); }` })); m.renderOrder = 1; return m;
}
// ---------- noite: fita de LED nas muretas, farol que ilumina o asfalto e neon embaixo do carro ----------
export function ledsDaPista(pista, LM, forte) {
  const N = pista.N, p = [], uv = [], cor = [], ch = [], ix = [], reta = [new THREE.Color('#12c8ff'), new THREE.Color('#ff2a86')], curva = new THREE.Color('#ffa012');
  const tira = (s, tipo, a, b) => { const de = p.length / 3; for (let i = 0; i <= N; i++) { const w = i % N, c = pista.curva[w], f = forte(w), cs = f > 0.021 ? curva : reta[s > 0 ? 0 : 1]; for (const [l, y] of [a, b]) { p.push(pista.x[w] - pista.tz[w] * l * s, pista.y[w] + y, pista.z[w] + pista.tx[w] * l * s); cor.push(cs.r, cs.g, cs.b); uv.push(l === a[0] && y === a[1] ? 0 : 1, i * pista.passo); ch.push(tipo, f > 0.021 ? 1 : 0); } if (i < N) { const q = de + i * 2; ix.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } } };
  for (const s of [1, -1]) { tira(s, 0, [LM + 0.16, 0.90], [LM + 0.44, 0.90]); tira(s, 0, [LM + 0.17, 0.70], [LM + 0.19, 0.885]); tira(s, 1, [LM - 0.02, 0.055], [LM - 4.2, 0.055]); tira(s, 1, [LM + 0.02, 0.14], [LM + 0.19, 0.82]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('cor', new THREE.Float32BufferAttribute(cor, 3)); g.setAttribute('ch', new THREE.Float32BufferAttribute(ch, 2)); g.setIndex(ix);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -3, uniforms: { t: { value: 0 } }, vertexShader: 'attribute vec3 cor; attribute vec2 ch; varying vec3 c; varying vec2 u,h; varying float d; void main(){ c=cor; u=uv; h=ch; vec4 w=modelViewMatrix*vec4(position,1.); d=-w.z; gl_Position=projectionMatrix*w; }',
    fragmentShader: 'varying vec3 c; varying vec2 u,h; varying float d; uniform float t; void main(){ float corre=smoothstep(.55,1.,fract(u.y/11.-t*2.1)), reta=.70+.75*smoothstep(.80,1.,fract(u.y/46.-t*.55)), v=mix(reta,.42+1.6*corre,h.y), ponto=mix(smoothstep(.0,.2,fract(u.y*2.))*(1.-smoothstep(.72,.92,fract(u.y*2.))),1.,smoothstep(18.,42.,d)), longe=exp(-d*.0045); if(h.x>.5){ gl_FragColor=vec4(c,pow(1.-u.x,2.2)*.55*v*longe); } else gl_FragColor=vec4(mix(c,vec3(1.),.22+.25*(v-.7)),v*(.55+.70*ponto)*longe); }' })); m.frustumCulled = false; m.renderOrder = 2; return m;
}
const CHAO = { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -5, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }' }; let G2, G3;
export class LuzDoCarro {
  constructor(pai, cor, noite = true, forte = false) {
    G2 ||= new THREE.PlaneGeometry(6.4, 13, 1, 6).rotateX(-Math.PI / 2).translate(0, 0.05, 7.9); G3 ||= new THREE.PlaneGeometry(3.6, 5.6).rotateX(-Math.PI / 2).translate(0, 0.045, 0);
    this.facho = new THREE.Mesh(G2, new THREE.ShaderMaterial({ ...CHAO, uniforms: { f: { value: 1 } }, fragmentShader: 'varying vec2 u; uniform float f; void main(){ float y=u.y, a=0.; for(int i=0;i<2;i++){ float x=(u.x-.5)*6.4+(i==0?-.52:.52), l=.34+y*1.75; a+=exp(-x*x/(l*l))*.5; } a*=smoothstep(0.,.10,y)*pow(1.-y,1.5)*(1.-.35*exp(-y*9.)); gl_FragColor=vec4(1.,.93,.78,a*.80*f); }' }));
    this.neon = new THREE.Mesh(G3, new THREE.ShaderMaterial({ ...CHAO, uniforms: { cor: { value: new THREE.Color(cor === 'arco' ? '#ff2a9a' : cor) }, t: { value: 0 }, f: { value: forte ? (noite ? 1.9 : 1.5) : 1 } }, fragmentShader: 'varying vec2 u; uniform vec3 cor; uniform float t,f; void main(){ vec2 p=abs(u-.5)*vec2(3.6,5.6)-vec2(.62,1.50); float d=length(max(p,0.)); float a=exp(-d*3.1)*smoothstep(1.15,.7,d); gl_FragColor=vec4(mix(cor,vec3(1.),.12),a*f*(1.05+.10*sin(t*3.))); }' })); this.facho.renderOrder = this.neon.renderOrder = 2; this.arco = cor === 'arco'; if (noite) pai.add(this.facho); pai.add(this.neon);
  }
  passo(k, t) { const v = !k.ar; this.facho.visible = this.neon.visible = v; this.neon.material.uniforms.t.value = t; if (this.arco) this.neon.material.uniforms.cor.value.setHSL(t * 0.12 % 1, 1, 0.55); }
  solta() { this.facho.material.dispose(); this.neon.material.dispose(); }
}
