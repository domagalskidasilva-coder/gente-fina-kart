// Geometria da pista, sem nada de desenho: roda no navegador e nos testes.
// Frente de um kart com angulo a = (sen a, cos a) em (x, z). Direita = (-cos a, sen a).
export function criaPista(def) {
  const P = def.pontos, n = P.length, bruto = [];
  const cr = (a, b, c, d, t) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
  for (let i = 0; i < n; i++) {
    const [a, b, c, d] = [P[(i + n - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]];
    for (let k = 0; k < 40; k++) { const t = k / 40; bruto.push([cr(a[0], b[0], c[0], d[0], t), cr(a[1], b[1], c[1], d[1], t), cr(a[2] || 0, b[2] || 0, c[2] || 0, d[2] || 0, t)]); }
  }
  const ac = [0]; for (let i = 1; i <= bruto.length; i++) { const a = bruto[i - 1], b = bruto[i % bruto.length]; ac.push(ac[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1])); }
  const L = ac[ac.length - 1], N = Math.round(L), passo = L / N;
  const x = new Float64Array(N), y = new Float64Array(N), z = new Float64Array(N), tx = new Float64Array(N), tz = new Float64Array(N), curva = new Float64Array(N);
  for (let i = 0, j = 0; i < N; i++) {
    const s = i * passo; while (ac[j + 1] < s) j++;
    const f = (s - ac[j]) / (ac[j + 1] - ac[j]), a = bruto[j], b = bruto[(j + 1) % bruto.length];
    x[i] = a[0] + (b[0] - a[0]) * f; z[i] = a[1] + (b[1] - a[1]) * f; y[i] = a[2] + (b[2] - a[2]) * f;
  }
  for (let v = 0; v < 6; v++) { const c = y.slice(); for (let i = 0; i < N; i++) y[i] = (c[(i + N - 2) % N] + c[(i + N - 1) % N] + c[i] + c[(i + 1) % N] + c[(i + 2) % N]) / 5; }
  for (let i = 0; i < N; i++) { const a = (i + N - 1) % N, b = (i + 1) % N, dx = x[b] - x[a], dz = z[b] - z[a], h = Math.hypot(dx, dz); tx[i] = dx / h; tz[i] = dz / h; }
  for (let i = 0; i < N; i++) { const a = (i + N - 3) % N, b = (i + 3) % N; curva[i] = Math.asin(Math.max(-1, Math.min(1, tx[b] * tz[a] - tz[b] * tx[a]))) / (6 * passo); } // + = esquerda
  const larg = def.largura || 14, limite = larg / 2 + (def.acostamento ?? 4.5), md = i => ((i % N) + N) % N;

  function projeta(px, pz, dica = -1) {
    let bi = 0, bd = Infinity;
    if (dica >= 0) for (let k = -14; k <= 22; k++) { const i = md(dica + k), d = (x[i] - px) ** 2 + (z[i] - pz) ** 2; if (d < bd) { bd = d; bi = i; } }
    else for (let i = 0; i < N; i++) { const d = (x[i] - px) ** 2 + (z[i] - pz) ** 2; if (d < bd) { bd = d; bi = i; } }
    let f = ((px - x[bi]) * tx[bi] + (pz - z[bi]) * tz[bi]) / passo; f = Math.max(-0.5, Math.min(0.5, f));
    const i0 = f < 0 ? md(bi - 1) : bi, g = f < 0 ? f + 1 : f, i1 = md(i0 + 1);
    const cx = x[i0] + (x[i1] - x[i0]) * g, cz = z[i0] + (z[i1] - z[i0]) * g; let ux = tx[i0] + (tx[i1] - tx[i0]) * g, uz = tz[i0] + (tz[i1] - tz[i0]) * g; const h = Math.hypot(ux, uz); ux /= h; uz /= h;
    const lat = (px - cx) * -uz + (pz - cz) * ux;                     // + = direita
    return { i: bi, s: ((i0 + g) * passo) % L, lat, y: y[i0] + (y[i1] - y[i0]) * g, tx: ux, tz: uz, cx, cz };
  }
  function ponto(s, lat = 0) {
    const q = (((s % L) + L) % L) / passo, i = Math.floor(q) % N, j = md(i + 1), f = q - Math.floor(q);
    let ux = tx[i] + (tx[j] - tx[i]) * f, uz = tz[i] + (tz[j] - tz[i]) * f; const h = Math.hypot(ux, uz); ux /= h; uz /= h;
    return { x: x[i] + (x[j] - x[i]) * f - uz * lat, z: z[i] + (z[j] - z[i]) * f + ux * lat, y: y[i] + (y[j] - y[i]) * f, ang: Math.atan2(ux, uz), tx: ux, tz: uz };
  }
  // linha de corrida: estica o caminho dentro da pista
  const linha = new Float64Array(N), lim = larg / 2 - 2.1, D = 7;
  for (let v = 0; v < 260; v++) for (let i = 0; i < N; i++) {
    const a = md(i - D), b = md(i + D), mx = (x[a] - tz[a] * linha[a] + x[b] - tz[b] * linha[b]) / 2, mz = (z[a] + tx[a] * linha[a] + z[b] + tx[b] * linha[b]) / 2;
    linha[i] += 0.5 * (Math.max(-lim, Math.min(lim, (mx - x[i]) * -tz[i] + (mz - z[i]) * tx[i])) - linha[i]);
  }
  const lx = i => x[md(i)] - tz[md(i)] * linha[md(i)], lz = i => z[md(i)] + tx[md(i)] * linha[md(i)], curvaLinha = new Float64Array(N);
  for (let i = 0; i < N; i++) { const a1 = Math.atan2(lx(i) - lx(i - 6), lz(i) - lz(i - 6)), a2 = Math.atan2(lx(i + 6) - lx(i), lz(i + 6) - lz(i)); let d = a2 - a1; d = Math.atan2(Math.sin(d), Math.cos(d)); curvaLinha[i] = d / Math.max(1, Math.hypot(lx(i + 3) - lx(i - 3), lz(i + 3) - lz(i - 3))); }
  return { def, N, L, passo, x, y, z, tx, tz, curva, larg, limite, linha, curvaLinha, projeta, ponto, idx: s => md(Math.round(s / passo)) };
}
