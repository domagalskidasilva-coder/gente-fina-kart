// Materiais realistas do mundo: texturas de foto, chao, asfalto, folhas com vento, agua, publico e ceu.
import * as THREE from 'three';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export const tempo = { value: 0 }, tex = {}, ceus = {};
const NOMES = ['asphalt_02', 'clean_asphalt', 'sparse_grass', 'coast_sand_01', 'aerial_beach_01', 'concrete_wall_008', 'patterned_concrete_pavers_03', 'concrete_pavement_02', 'rock_face_03', 'forrest_ground_01', 'grass_path_2'];
const RECORTES = { folha_arvore: 'folhas', folha_araucaria: 'grimpa', folha_palma: 'palma', folha_capim: 'capim' }, CEUS = ['dia', 'limpo', 'serra', 'noite'];
export const rgb = h => new THREE.Vector3(...[1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255));   // cor de tela, sem conversao

// a neblina puxa para a cor do sol quando se olha na direcao dele
THREE.ShaderChunk.fog_fragment = THREE.ShaderChunk.fog_fragment.replace('gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );', `vec3 corNeblina = fogColor;
#if defined( STANDARD ) && NUM_DIR_LIGHTS > 0
	{ vec3 q = directionalLights[ 0 ].color; q /= max( 1., max( q.r, max( q.g, q.b ) ) ); corNeblina = mix( fogColor, q, pow( max( dot( - normalize( vViewPosition ), directionalLights[ 0 ].direction ), 0. ), 5. ) * .42 ); }
#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, corNeblina, fogFactor );`);

function ruidoTex(t = 256) {                                                      // ruido suave que se repete sem emenda (4 frequencias)
  const c = document.createElement('canvas'); c.width = c.height = t; const g = c.getContext('2d'), d = g.createImageData(t, t); let s = 77; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const grades = [4, 9, 21, 60].map(n => ({ n, v: [0, 1, 2].map(() => Float32Array.from({ length: n * n }, r)) })), su = f => f * f * (3 - 2 * f);
  for (let y = 0; y < t; y++) for (let x = 0; x < t; x++) for (let k = 0; k < 3; k++) { let v = 0, p = 0.5; for (const G of grades) { const n = G.n, a = x / t * n, b = y / t * n, i = Math.floor(a), j = Math.floor(b), fx = su(a - i), fy = su(b - j), i1 = (i + 1) % n, j1 = (j + 1) % n, q = G.v[k]; v += p * ((q[j * n + i] * (1 - fx) + q[j * n + i1] * fx) * (1 - fy) + (q[j1 * n + i] * (1 - fx) + q[j1 * n + i1] * fx) * fy); p *= 0.55; } d.data[(y * t + x) * 4 + k] = Math.max(0, Math.min(255, (v / 1.0 - 0.18) * 1.55 * 255)); d.data[(y * t + x) * 4 + 3] = 255; }
  g.putImageData(d, 0, 0); return rep(new THREE.CanvasTexture(c));
}
function ondasTex(t = 256) {                                                      // relevo de agua que se repete sem emenda
  const c = document.createElement('canvas'); c.width = c.height = t; const g = c.getContext('2d'), d = g.createImageData(t, t); let s = 31; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const O = Array.from({ length: 26 }, () => { const m = 1 + Math.floor(r() ** 1.6 * 13), a = (r() - 0.5) * 2.4; return [Math.round(Math.cos(a) * m) || 1, Math.round(Math.sin(a) * m), r() * 6.28, 1 / m ** 0.9]; });
  for (let y = 0; y < t; y++) for (let x = 0; x < t; x++) { let dx = 0, dy = 0; for (const [a, b, f, p] of O) { const q = Math.cos((a * x + b * y) / t * 6.28318 + f) * p; dx += a * q; dy += b * q; } const i = (y * t + x) * 4; d.data[i] = 128 + dx * 9; d.data[i + 1] = 128 + dy * 9; d.data[i + 2] = 230; d.data[i + 3] = 255; }
  g.putImageData(d, 0, 0); return rep(new THREE.CanvasTexture(c));
}
const rep = t => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };

export function carregaTexturas(passou) {
  const l = new THREE.TextureLoader(), h = new HDRLoader(), um = (u, f) => l.loadAsync(u).then(t => { f(t); passou?.(); }); tex.ruido = ruidoTex(); tex.ondas = ondasTex();
  return Promise.all([...NOMES.flatMap(n => [['cor', 1], ['normal', 0], ['arm', 0]].map(([k, s]) => um(`./texturas/${n}_${k}.webp`, t => { rep(t); if (s) t.colorSpace = THREE.SRGBColorSpace; tex[`${n}_${k}`] = t; }))), um('./texturas/publico.webp', t => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; tex.publico = t; }), ...Object.values(RECORTES).map(n => um(`./texturas/${n}.webp`, t => { rep(t); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; tex[n] = t; })),
    ...CEUS.flatMap(n => [um(`./ceus/${n}.webp`, t => { t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.wrapS = THREE.RepeatWrapping; (ceus[n] ||= {}).foto = t; }), h.loadAsync(`./ceus/${n}.hdr`).then(t => { t.mapping = THREE.EquirectangularReflectionMapping; (ceus[n] ||= {}).hdr = t; passou?.(); })])]);
}
export const TOTAL_TEXTURAS = NOMES.length * 3 + 5 + CEUS.length * 2;
export function luzDoCeu(pm, n) { const c = ceus[n]; if (!c.env) { c.env = pm.fromEquirectangular(c.hdr).texture; } return c.env; }

// ---------- ceu de foto, emendado na neblina do horizonte ----------
export function ceuFoto(n, T, dirSol) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, toneMapped: false, uniforms: { m: { value: ceus[n].foto }, nebl: { value: rgb(T.neblina[0]) }, solc: { value: rgb(T.solNebl) }, s: { value: dirSol }, tinta: { value: new THREE.Vector3(...T.tintaCeu) } },
    vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 d; uniform sampler2D m; uniform vec3 nebl,solc,s,tinta; void main(){ vec3 q=normalize(d); gl_FragColor=vec4(texture2D(m,vec2(atan(q.z,q.x)*.15915494+.5,asin(clamp(q.y,-1.,1.))*.31830989+.5)).rgb*tinta,1.);
#include <colorspace_fragment>
vec3 f=mix(nebl,solc,pow(max(dot(q,normalize(vec3(s.x,.02,s.z))),0.),5.)*.42); gl_FragColor.rgb=mix(gl_FragColor.rgb,f,smoothstep(.17,.005,q.y)); }` })); m.frustumCulled = false; m.renderOrder = -5; return m;
}

// ---------- chao: duas fotos misturadas por ruido e pelo atributo "mistura"; pista usa o mesmo com pintura por cima ----------
export function chao(o) {
  const m = new THREE.MeshStandardMaterial({ roughness: o.rug ?? 1, side: o.dupla ? THREE.DoubleSide : THREE.FrontSide }), t = (n, k) => ({ value: tex[`${n}_${k}`] });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { tA: t(o.a, 'cor'), tB: t(o.b, 'cor'), nA: t(o.a, 'normal'), nB: t(o.b, 'normal'), rA: t(o.a, 'arm'), rB: t(o.b, 'arm'), tR: { value: tex.ruido }, corA: { value: new THREE.Vector3(...(o.ta || [1, 1, 1])) }, corB: { value: new THREE.Vector3(...(o.tb || [1, 1, 1])) }, esc: { value: new THREE.Vector4(1 / o.ea, 1 / o.eb, o.sat ?? 1, o.relevo ?? 0.8) }, W: { value: o.meia || 0 }, tempo });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute float mistura; varying float vMis; varying vec3 vMundo;${o.pista ? 'attribute vec3 pis; varying vec3 vPis;' : ''}`).replace('#include <fog_vertex>', `#include <fog_vertex>\nvMundo=(modelMatrix*vec4(transformed,1.)).xyz; vMis=mistura;${o.pista ? 'vPis=pis;' : ''}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform sampler2D tA,tB,nA,nB,rA,rB,tR; uniform vec3 corA,corB; uniform vec4 esc; uniform float W,tempo; varying float vMis; varying vec3 vMundo;${o.pista ? 'varying vec3 vPis;' : ''}`)
      .replace('#include <map_fragment>', `vec2 p=vMundo.xz; vec3 r1=texture2D(tR,p/97.).rgb, r2=texture2D(tR,p/17.+.31).rgb; float mi=smoothstep(.34,.66,vMis+(r1.r-.5)*.75+(r2.g-.5)*.55); float tinta=0.;
        vec3 ca=texture2D(tA,p*esc.x).rgb, cb=texture2D(tB,p*esc.y).rgb; ca=mix(vec3(dot(ca,vec3(.3,.6,.1))),ca,esc.z)*corA; cb*=corB; diffuseColor.rgb=mix(ca,cb,mi)*(.66+.68*r1.g)*(.80+.40*r2.b);
        ${o.pista ? `{ float bor=exp(-vPis.z*vPis.z/2.6)*(.65+.35*r2.r); diffuseColor.rgb*=1.-.34*bor; float g=dot(ca,vec3(.33)), gasto=smoothstep(.12,.42,r2.r+g*1.6-.10*bor), al=abs(vPis.x), fw=fwidth(vPis.x)+.004;
          float l=smoothstep(.095+fw,.095-fw,abs(al-(W-.46))); float c=smoothstep(.075+fw,.075-fw,al)*step(mod(vPis.y,8.),3.2); tinta=max(l,c)*gasto; diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.78,.77,.72),vec3(.80,.52,.06),step(l,c-.001)),tinta*.92); }` : ''}
        ${o.praia ? 'float molhado=smoothstep(-.62,-1.05,vMundo.y); diffuseColor.rgb*=1.-.45*molhado;' : ''}`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor=roughness*mix(texture2D(rA,p*esc.x).g,texture2D(rB,p*esc.y).g,mi); ${o.pista ? `roughnessFactor=mix(roughnessFactor,.55,tinta*.7); ${o.molhada ? 'roughnessFactor*=mix(1.,.30,smoothstep(.48,.66,r1.b*.6+r2.r*.5));' : ''}` : ''} ${o.praia ? 'roughnessFactor=mix(roughnessFactor,.18,molhado);' : ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n{ vec3 nt=mix(texture2D(nA,p*esc.x).xyz,texture2D(nB,p*esc.y).xyz,mi)*2.-1.; normal=normalize(normal+(viewMatrix*vec4(nt.x,0.,-nt.y,0.)).xyz*esc.w${o.praia ? '*(1.-molhado)' : ''}); }`);
  }; m.customProgramCacheKey = () => `chao${+!!o.pista}${+!!o.praia}${+!!o.molhada}`; return m;
}
// ---------- mar com ondas, cor por profundidade e espuma na beira ----------
export function agua(costa, costaZ) {
  const m = new THREE.MeshStandardMaterial({ color: '#0f5468', roughness: 0.10, metalness: 0 });
  m.onBeforeCompile = s => { Object.assign(s.uniforms, { tO: { value: tex.ondas }, tR: { value: tex.ruido }, tempo, cst: { value: new THREE.Vector2(costa, costaZ) } }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMundo;').replace('#include <fog_vertex>', '#include <fog_vertex>\nvMundo=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tO,tR; uniform float tempo; uniform vec2 cst; varying vec3 vMundo;').replace('#include <map_fragment>', `vec2 p=vMundo.xz; float f=max(cst.x-p.x,p.y-cst.y), rr=texture2D(tR,p/29.).r, r3=texture2D(tR,p/5.3+tempo*.012).g; float raso=1.-smoothstep(4.,46.,f+rr*10.); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.10,.42,.40),raso*.8);
        float vai=sin(tempo*.55+p.y*.02+p.x*.017)*1.6, esp=smoothstep(3.2,.2,abs(f-8.2-vai-rr*3.5)); for(int i=0;i<3;i++){ float q=fract(tempo*.045+float(i)/3.+rr*.12), c=mix(34.,10.,q); esp=max(esp,smoothstep(1.5,.1,abs(f-c-rr*7.))*smoothstep(0.,.35,q)*.9); } esp*=smoothstep(.30,.62,r3+.12); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.92,.94,.94),esp);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(roughness,.7,esp);').replace('#include <normal_fragment_maps>', `vec2 n1=texture2D(tO,p/19.+vec2(tempo*.018,tempo*.011)).xy-.5, n2=texture2D(tO,p.yx/7.1+vec2(-tempo*.03,tempo*.021)).xy-.5, n3=texture2D(tO,p/71.-tempo*.006).xy-.5; { vec2 n=(n1*.55+n2*.32+n3*.6)*(1.-esp*.6); float longe=1./(1.+length(vViewPosition)*.012); normal=normalize(normal+(viewMatrix*vec4(n.x,0.,n.y,0.)).xyz*(.35+.65*longe)); }`); };
  m.customProgramCacheKey = () => 'agua'; return m;
}
// ---------- pecas do cenario (GLB) ----------
const NB = THREE.ShaderChunk.normal_fragment_begin.replace('normal *= faceDirection;', '');
export function ajeitaCenario(pecas) {
  const feitos = new Set(); for (const l of Object.values(pecas)) for (const { mat } of l) { if (feitos.has(mat)) continue; feitos.add(mat); const n = mat.name; for (const k of ['map', 'normalMap', 'roughnessMap']) if (mat[k]) mat[k].anisotropy = 4;
    if (RECORTES[n]) mat.map = tex[RECORTES[n]]; if (n.startsWith('folha')) { mat.side = THREE.DoubleSide; mat.transparent = false; mat.alphaTest = 0.36; mat.alphaToCoverage = true; mat.metalness = 0; mat.roughness = 0.78; mat.envMapIntensity = 0.9; const capim = n === 'folha_capim', forca = capim ? 0.16 : n === 'folha_palma' ? 0.05 : 0.022;
      mat.onBeforeCompile = s => { s.uniforms.tempo = tempo; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float tempo;').replace('#include <begin_vertex>', `#include <begin_vertex>
#ifdef USE_INSTANCING
	{ vec3 q=instanceMatrix[3].xyz; ${capim ? 'transformed*=1.-smoothstep(52.,80.,distance(q,cameraPosition));' : ''} float f=tempo*1.7+q.x*.31+q.z*.23; transformed.x+=(sin(f+position.y*.6)+.5*sin(f*2.7+position.z*1.9))*${forca.toFixed(3)}*max(position.y,0.)*${capim ? '1.' : '.55'}; transformed.z+=sin(f*1.3+position.x*1.3)*${(forca * 0.6).toFixed(3)}*max(position.y,0.); }
#endif`); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', NB).replace('#include <alphatest_fragment>', `#ifdef USE_MAP
	{ vec2 q=fwidth(vMapUv)*512.; diffuseColor.a*=1.+.30*clamp(log2(max(max(q.x,q.y),1.)),0.,4.); }
#endif
#include <alphatest_fragment>`).replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
#if NUM_DIR_LIGHTS > 0
	reflectedLight.directDiffuse+=diffuseColor.rgb*directionalLights[0].color*(.05+.30*pow(max(dot(-geometryViewDir,directionalLights[0].direction),0.),4.));
#endif`); }; mat.customProgramCacheKey = () => 'folha' + forca + capim; }
    else if (n === 'janela_luz') { mat.emissive.set('#ffd9a0'); mat.emissiveIntensity = 2.2; } else if (n.startsWith('vidro_casa')) { mat.metalness = 0.55; mat.roughness = 0.05; mat.envMapIntensity = 1.4; }
  }
}
export function acende(pecas, noite) { for (const l of Object.values(pecas)) for (const { mat } of l) { if (/_fachada$/.test(mat.name)) mat.emissiveIntensity = noite ? 1.5 : 0; else if (mat.name === 'vitrine') mat.emissiveIntensity = noite ? 1.6 : 0.05; else if (mat.name.startsWith('letreiro')) mat.emissiveIntensity = noite ? 2.4 : 0.15; else if (mat.name === 'janela_luz') mat.emissiveIntensity = noite ? 5 : 0.6; } }

// ---------- publico: pessoas de verdade em cartoes que sempre olham para a camera ----------
export function publico(lista, T) {
  const g = new THREE.InstancedBufferGeometry(), b = new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0); g.index = b.index; g.setAttribute('position', b.attributes.position); g.setAttribute('uv', b.attributes.uv); g.setAttribute('pos4', new THREE.InstancedBufferAttribute(new Float32Array(lista.flatMap(p => [p.x, p.y, p.z, p.e])), 4)); g.setAttribute('cel', new THREE.InstancedBufferAttribute(new Float32Array(lista.flatMap(p => [p.c, p.f, p.a])), 3)); g.instanceCount = lista.length;
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, alphaToCoverage: true, uniforms: { m: { value: tex.publico }, tempo, luz: { value: new THREE.Vector3(...T.luzPublico) }, nebl: { value: rgb(T.neblina[0]) }, nd: { value: new THREE.Vector2(T.neblina[1], T.neblina[2]) } },
    vertexShader: `attribute vec4 pos4; attribute vec3 cel; uniform float tempo; varying vec2 vU; varying float vD,vY; void main(){ vec2 dc=normalize(cameraPosition.xz-pos4.xz); float q=floor(mod(tempo*3.2+cel.y*8.,5.)), lin=cel.z>.5?(q<1.?0.:q<2.?1.:q<3.?0.:2.):2.; float pulo=cel.z>1.5?abs(sin(tempo*5.+cel.y*20.))*.13:0.; vec3 P=pos4.xyz+vec3(dc.y,0.,-dc.x)*position.x*.93*pos4.w+vec3(0.,(position.y*1.86-.02+pulo)*pos4.w,0.); vU=vec2((cel.x+.02+(fract(cel.y*13.)<.5?uv.x:1.-uv.x)*.96)/8.,1.-(lin+1.-uv.y*.99)/3.); vec4 v=viewMatrix*vec4(P,1.); vD=-v.z; vY=position.y; gl_Position=projectionMatrix*v; }`,
    fragmentShader: `uniform sampler2D m; uniform vec3 luz,nebl; uniform vec2 nd; varying vec2 vU; varying float vD,vY; void main(){ vec4 c=texture2D(m,vU); float a=smoothstep(.35,.35+fwidth(c.a)+.001,c.a); if(a<.02) discard; gl_FragColor=vec4(c.rgb*luz*(.62+.38*smoothstep(0.,.7,vY)),a);
#include <colorspace_fragment>
gl_FragColor.rgb=mix(gl_FragColor.rgb,nebl,smoothstep(nd.x,nd.y,vD)); }` })); m.frustumCulled = false; return m;
}
// ---------- itens de corrida ----------
export function itens() {
  const cv = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
  const est = new THREE.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 0.105 : 0.235, a = i / 10 * 6.28318 + Math.PI / 2; est[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } est.closePath();
  const disco = new THREE.LatheGeometry([[0, -0.030], [0.33, -0.030], [0.345, -0.052], [0.415, -0.052], [0.43, -0.036], [0.43, 0.036], [0.415, 0.052], [0.345, 0.052], [0.33, 0.030], [0, 0.030]].map(p => new THREE.Vector2(...p)), 36).rotateX(Math.PI / 2), e1 = new THREE.ExtrudeGeometry(est, { depth: 0.022, bevelEnabled: true, bevelSize: 0.010, bevelThickness: 0.010, bevelSegments: 2 }).translate(0, 0, 0.024), e2 = e1.clone().rotateY(Math.PI), junta = l => mergeGeometries(l.map(g => { g = g.index ? g.toNonIndexed() : g; return g; }));
  const ouro = new THREE.MeshStandardMaterial({ color: '#ffbf3a', metalness: 1, roughness: 0.22, emissive: '#7a4300', emissiveIntensity: 0.28 }); const lados = junta([disco, e1, e2]);
  const arco = cv(256, 256, g => { const d = g.createLinearGradient(0, 0, 256, 256); ['#ff4f8b', '#ffb02e', '#fff27a', '#4fe08a', '#38c4ff', '#8a6bff', '#ff4f8b'].forEach((c, i) => d.addColorStop(i / 6, c)); g.fillStyle = '#000'; g.fillRect(0, 0, 256, 256); g.strokeStyle = d; g.lineWidth = 26; g.strokeRect(6, 6, 244, 244); g.globalAlpha = 0.22; g.fillStyle = d; g.fillRect(0, 0, 256, 256); });
  const casca = new THREE.MeshPhysicalMaterial({ color: '#bfe6ff', transparent: true, opacity: 0.34, roughness: 0.04, metalness: 0.1, iridescence: 1, iridescenceIOR: 1.6, emissive: '#ffffff', emissiveMap: arco, emissiveIntensity: 0.9, side: THREE.DoubleSide, depthWrite: false, envMapIntensity: 1.6 });
  const pergunta = cv(256, 256, g => { g.font = '230px "Lilita One"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 20; g.lineJoin = 'round'; g.strokeStyle = '#17305f'; g.strokeText('?', 128, 138); g.fillStyle = '#ffffff'; g.fillText('?', 128, 138); }), pl = new THREE.PlaneGeometry(0.80, 0.80), dentro = junta([pl.clone(), pl.clone().rotateY(Math.PI / 2)]);
  return { moeda: [{ geo: lados, mat: ouro }], caixa_item: [{ geo: dentro, mat: new THREE.MeshStandardMaterial({ map: pergunta, alphaTest: 0.4, side: THREE.DoubleSide, emissive: '#ffffff', emissiveMap: pergunta, emissiveIntensity: 0.7, roughness: 0.5 }) }, { geo: new RoundedBoxGeometry(1.12, 1.12, 1.12, 3, 0.13), mat: casca }] };
}
