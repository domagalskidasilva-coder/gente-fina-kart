// WebSocket minimo do lado do servidor (RFC 6455), so com o que vem no Node.
import { createHash } from 'node:crypto';
const GUID = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11', MAXIMO = 8192;
export class Cano {
  constructor(sock) { this.sock = sock; this.b = Buffer.alloc(0); this.partes = []; this.tam = 0; this.tipo = 0; this.vivo = true; this.aberto = true; this.aoTexto = this.aoBinario = this.aoFechar = () => {}; sock.setNoDelay(true); sock.setTimeout(0);
    sock.on('data', d => { try { this.recebe(d); } catch { this.fecha(1002); } }); for (const e of ['close', 'error', 'end']) sock.on(e, () => this.acabou()); }
  acabou() { if (!this.aberto) return; this.aberto = false; this.sock.destroy(); this.aoFechar(); }
  recebe(d) {
    this.b = this.b.length ? Buffer.concat([this.b, d]) : d; if (this.b.length > MAXIMO * 4) return this.fecha(1009);
    while (this.aberto && this.b.length >= 2) {
      const b = this.b, fim = b[0] & 0x80, op = b[0] & 15; let n = b[1] & 127, i = 2; if ((b[0] & 0x70) || !(b[1] & 0x80)) return this.fecha(1002);           // cliente sempre manda mascarado
      if (n === 126) { if (b.length < 4) return; n = b.readUInt16BE(2); i = 4; } else if (n === 127) return this.fecha(1009); if (n > MAXIMO) return this.fecha(1009); if (b.length < i + 4 + n) return;
      const m = b.subarray(i, i + 4), p = Buffer.from(b.subarray(i + 4, i + 4 + n)); for (let k = 0; k < n; k++) p[k] ^= m[k & 3]; this.b = b.subarray(i + 4 + n);
      if (op >= 8) { if (!fim || n > 125) return this.fecha(1002); if (op === 8) return this.fecha(1000); if (op === 9) this.quadro(10, p); if (op === 10) this.vivo = true; continue; }
      if (op) { if (this.partes.length) return this.fecha(1002); this.tipo = op; } else if (!this.partes.length) return this.fecha(1002);
      this.partes.push(p); this.tam += n; if (this.tam > MAXIMO) return this.fecha(1009); if (!fim) continue; const tudo = this.partes.length === 1 ? p : Buffer.concat(this.partes); this.partes = []; this.tam = 0; this.vivo = true; if (this.tipo === 1) this.aoTexto(tudo.toString('utf8')); else if (this.tipo === 2) this.aoBinario(tudo); else return this.fecha(1003);
    }
  }
  quadro(op, p) { if (!this.aberto || this.sock.destroyed) return; const n = p.length, c = n < 126 ? Buffer.from([0x80 | op, n]) : Buffer.from([0x80 | op, 126, n >> 8, n & 255]); this.sock.write(Buffer.concat([c, p])); }
  texto(o) { this.quadro(1, Buffer.from(JSON.stringify(o))); }
  binario(b) { if (this.sock.writableLength < 65536) this.quadro(2, b); }                 // conexao entupida: larga posicao velha em vez de atrasar tudo
  ping() { if (!this.vivo) return this.acabou(); this.vivo = false; this.quadro(9, Buffer.alloc(0)); }
  fecha(cod) { if (!this.aberto) return; const p = Buffer.alloc(2); p.writeUInt16BE(cod); this.quadro(8, p); this.sock.end(); this.acabou(); }
}
export function atende(http, pode, novo) {
  http.on('upgrade', (q, sock) => { sock.on('error', () => sock.destroy()); const k = q.headers['sec-websocket-key']; if ((q.headers.upgrade || '').toLowerCase() !== 'websocket' || !k || q.headers['sec-websocket-version'] !== '13' || !pode(q)) { sock.end('HTTP/1.1 400 Bad Request\r\nConnection: close\r\n\r\n'); return; }
    sock.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${createHash('sha1').update(k + GUID).digest('base64')}\r\n\r\n`); novo(new Cano(sock), q); });
}
