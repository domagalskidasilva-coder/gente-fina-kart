// Estampas da lataria: desenhadas pela posicao no carro (x para a esquerda, y para cima, z para a frente), entao servem em qualquer modelo.
import * as THREE from 'three';
export const ESTAMPAS = ['lisa', 'faixas', 'duas', 'degrade', 'raio', 'xadrez', 'camuflado', 'respingo', 'chamas', 'carbono'];
const FUN = `
uniform vec3 eCor; uniform int eTipo; varying vec3 vCarro;
float eh(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float en(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(eh(i),eh(i+vec3(1,0,0)),f.x),mix(eh(i+vec3(0,1,0)),eh(i+vec3(1,1,0)),f.x),f.y),mix(mix(eh(i+vec3(0,0,1)),eh(i+vec3(1,0,1)),f.x),mix(eh(i+vec3(0,1,1)),eh(i+vec3(1,1,1)),f.x),f.y),f.z); }
float ef(vec3 p){ return en(p)*.55+en(p*2.1+7.)*.30+en(p*4.3+3.)*.15; }
float eb(float a,float b,float x){ float w=max(fwidth(x),.0006); return smoothstep(a-w,a+w,x)*(1.-smoothstep(b-w,b+w,x)); }
float ed(float a,float x){ float w=max(fwidth(x),.0006); return smoothstep(a-w,a+w,x); }
vec4 pintaCarro(vec3 b){
  vec3 p=vCarro; float x=abs(p.x);
  if(eTipo==1){ return vec4(eCor, max(eb(.055,.205,x), eb(.235,.255,x))); }
  if(eTipo==2){ float l=.44+.05*sin(p.z*1.7+.6); return vec4(mix(eCor,eCor*.25,eb(l-.016,l+.002,p.y)), 1.-ed(l,p.y)); }
  if(eTipo==3){ return vec4(eCor, smoothstep(-1.5,1.35,-p.z+(p.y-.5)*.5)); }
  if(eTipo==4){ float u=p.z, q=mod(u+2.6,1.05), z=(q<.52? q*.62 : .62*(.52)-(q-.52)*.35), c=.36+(u+1.5)*.055+z*.55-.12; return vec4(mix(eCor,vec3(1.),.35*eb(-.022,.022,p.y-c)), eb(-.060,.060,p.y-c)*step(.40,x)); }
  if(eTipo==5){ vec3 g=floor(vec3(x*8.,p.y*8.,p.z*8.)+.001); float k=mod(g.x+g.y+g.z,2.), f=smoothstep(.45,-.75,p.z+(en(p*5.)-.5)*.5); return vec4(eCor, k*step(.5,f)); }
  if(eTipo==6){ float a=ef(p*3.4), c=ef(p*3.1+11.); vec3 k=mix(eCor,b,.35); float m=ed(.52,a); return vec4(mix(k,eCor*.28,ed(.57,c)), max(m,ed(.57,c))); }
  if(eTipo==7){ float a=0.; for(int i=0;i<3;i++){ float s=5.5+float(i)*5.; vec3 q=p*s+float(i)*9., c=floor(q), f=fract(q)-.5; float r=eh(c); vec3 o=vec3(eh(c+1.7),eh(c+4.1),eh(c+8.3))-.5; a=max(a,1.-ed(.30*r*r+.03,length(f-o*.55))); } float j=ed(.62,ef(vec3(p.x*7.,p.y*9.,p.z*1.6))); return vec4(eCor, max(a,j*smoothstep(.9,-.6,p.z))); }
  if(eTipo==8){ float n=ef(vec3(p.x*4.5,p.y*6.,p.z*1.3))+.35*en(vec3(p.x*9.,p.y*11.,p.z*2.4)), h=(p.z-1.12)*.95+(n-.62)*1.9, l=.02; float a=ed(l,h), d=ed(l+.20,h), e=ed(l+.55,h); vec3 c=mix(eCor,mix(eCor,vec3(1.,.72,.12),.65),d); return vec4(mix(c,vec3(1.,.95,.75),e*.85), a); }
  vec2 q=abs(p.x)>.62&&p.y<.62? p.zy : p.xz; q*=46.; vec2 g=floor(q), f=fract(q); float w=mod(g.x+g.y,2.), s=w>.5? f.x : f.y; float dist=1.-smoothstep(.25,.9,fwidth(q.x)+fwidth(q.y)); return vec4(vec3(.018,.020,.024)*(1.+dist*(1.6*(1.-abs(s*2.-1.))*(w>.5?1.25:.8)-.4)), 1.-eb(.075,.105,x)*.0);
}
`;
export function estampa(m, id, cor = '#ffffff') {
  if (!m) return; const u = { eCor: { value: new THREE.Color(cor) }, eTipo: { value: Math.max(1, ESTAMPAS.indexOf(id)) } };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vCarro;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvCarro = position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + FUN).replace('#include <color_fragment>', '#include <color_fragment>\n{ vec4 e = pintaCarro(diffuseColor.rgb); diffuseColor.rgb = mix(diffuseColor.rgb, e.rgb, clamp(e.a, 0., 1.)); }'); };
  m.customProgramCacheKey = () => 'estampa'; m.userData.estampa = u; m.needsUpdate = true;
}
