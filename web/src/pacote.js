// Posicao dos carros em bytes, para mandar 20 vezes por segundo. 40 bytes por carro. O servidor usa os mesmos tamanhos.
export const REG = 40, CAB = 6; const ITENS = ['', 'turbo', 'oleo', 'pneu', 'escudo', 'buzina'], lim = (v, a, b) => Math.max(a, Math.min(b, Math.round(v))), dif = a => Math.atan2(Math.sin(a), Math.cos(a));
export function fecha(t, lista) {                                           // lista = [[vaga, carro]]
  const d = new DataView(new ArrayBuffer(CAB + lista.length * REG)); d.setUint8(0, 1); d.setUint8(1, lista.length); d.setFloat32(2, t, true); let o = CAB;
  for (const [i, k] of lista) { d.setUint8(o, i); d.setUint8(o + 1, (k.ar ? 1 : 0) | (k.freando ? 2 : 0) | (k.roleta > 0 ? 4 : 0) | (k.acel > 0 ? 8 : 0) | (k.tontoLado > 0 ? 16 : 0)); d.setUint8(o + 2, k.marcha); d.setUint8(o + 3, Math.max(0, ITENS.indexOf(k.item || '')));
    d.setFloat32(o + 4, k.x, true); d.setFloat32(o + 8, k.z, true); d.setFloat32(o + 12, k.y, true); d.setFloat32(o + 16, k.prog, true); d.setInt16(o + 20, lim(dif(k.corpo) * 1e4, -32767, 32767), true); d.setInt16(o + 22, lim(k.vx * 100, -32767, 32767), true); d.setInt16(o + 24, lim(k.vz * 100, -32767, 32767), true); d.setInt16(o + 26, lim(k.guin * 1000, -32767, 32767), true);
    d.setInt8(o + 28, lim(k.volante * 100, -127, 127)); d.setInt8(o + 29, lim(k.esterco * 200, -127, 127)); d.setUint8(o + 30, lim(k.carga * 60, 0, 255)); d.setInt8(o + 31, k.deriva); d.setUint8(o + 32, lim(k.giro * 200, 0, 255)); d.setUint8(o + 33, lim(k.turbo * 60, 0, 255)); d.setUint8(o + 34, lim(k.tonto * 100, 0, 255)); d.setUint8(o + 35, lim(k.escudo * 30, 0, 255)); d.setUint8(o + 36, lim(k.patina * 200, 0, 255)); d.setUint8(o + 37, lim(k.moedas, 0, 255)); d.setInt8(o + 38, k.volta); d.setUint8(o + 39, lim(k.imune * 60, 0, 255)); o += REG; }
  return d.buffer;
}
export function abre(buf) {
  const d = new DataView(buf), n = d.getUint8(1), t = d.getFloat32(2, true), l = []; if (d.getUint8(0) !== 1 || buf.byteLength !== CAB + n * REG) return { t: 0, l };
  for (let j = 0, o = CAB; j < n; j++, o += REG) { const f = d.getUint8(o + 1); l.push({ i: d.getUint8(o), t, ar: !!(f & 1), freando: !!(f & 2), roleta: f & 4 ? 1 : 0, acel: f & 8 ? 1 : 0, tontoLado: f & 16 ? 1 : -1, marcha: d.getUint8(o + 2), item: ITENS[d.getUint8(o + 3)] || null, x: d.getFloat32(o + 4, true), z: d.getFloat32(o + 8, true), y: d.getFloat32(o + 12, true), prog: d.getFloat32(o + 16, true), corpo: d.getInt16(o + 20, true) / 1e4, vx: d.getInt16(o + 22, true) / 100, vz: d.getInt16(o + 24, true) / 100, guin: d.getInt16(o + 26, true) / 1000,
    volante: d.getInt8(o + 28) / 100, esterco: d.getInt8(o + 29) / 200, carga: d.getUint8(o + 30) / 60, deriva: d.getInt8(o + 31), giro: d.getUint8(o + 32) / 200, turbo: d.getUint8(o + 33) / 60, tonto: d.getUint8(o + 34) / 100, escudo: d.getUint8(o + 35) / 30, patina: d.getUint8(o + 36) / 200, moedas: d.getUint8(o + 37), volta: d.getInt8(o + 38), imune: d.getUint8(o + 39) / 60 }); }
  return { t, l };
}
