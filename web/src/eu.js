// Quem joga neste computador: o Leonardo ou um boneco montado pela pessoa, com o nome dela.
const K = 'gfk-eu'; export const limpaNome = v => String(v ?? '').normalize('NFC').replace(/[^\p{L}\p{N} ._-]/gu, '').replace(/\s+/g, ' ').trimStart().slice(0, 14);
export const eu = { quem: 'leo', nome: '', boneco: '', visto: false };
try { const g = JSON.parse(globalThis.localStorage?.getItem(K) || '{}'); eu.quem = g.quem === 'meu' ? 'meu' : 'leo'; eu.nome = limpaNome(g.nome).trim(); eu.boneco = /^[a-z0-9.-]{1,240}$/.test(g.boneco || '') ? g.boneco : ''; eu.visto = !!g.visto; } catch { /* fica o padrao */ }
export function guardaEu(o) { Object.assign(eu, o); eu.nome = limpaNome(eu.nome).trim(); try { globalThis.localStorage?.setItem(K, JSON.stringify(eu)); } catch { /* sem espaco: vale so agora */ } }
