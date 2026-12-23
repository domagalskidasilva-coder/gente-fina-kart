// Conversa por texto da sala: na espera fica sempre aberta, na corrida abre com Enter e some sozinha.
import { cfg, aoMudar } from './config.js';
const e = document.createElement('section'); e.id = 'papo'; e.hidden = true; e.setAttribute('aria-label', 'Conversa da sala');
e.innerHTML = '<ol role="log" aria-live="polite"></ol><form><input maxlength="120" autocomplete="off" spellcheck="false" aria-label="Mensagem para a sala"><button class="b">Mandar</button></form>'; document.body.append(e);
const lista = e.querySelector('ol'), f = e.querySelector('form'), inp = e.querySelector('input'), calados = new Set(); let manda = null, eu = 0, aoFechar = null, apaga = 0;
const linha = (nome, m, id) => {
  const li = document.createElement('li'); if (nome) { const b = document.createElement(id && id !== eu ? 'button' : 'b'); b.textContent = nome; if (id && id !== eu) { b.type = 'button'; b.title = `Silenciar ${nome}`; b.onclick = () => { calados.add(id); for (const x of [...lista.children]) if (x.dataset.id === String(id)) x.remove(); linha('', `Tu não vai mais ver o que ${nome} escreve nesta sala.`); }; } li.append(b, ' '); } else li.className = 'nota';
  li.dataset.id = id || ''; li.append(document.createTextNode(m)); lista.append(li); while (lista.children.length > 40) lista.firstChild.remove(); lista.scrollTop = 1e6; acorda();
};
const acorda = () => { e.classList.remove('some'); clearTimeout(apaga); apaga = setTimeout(() => { if (!e.classList.contains('abre')) e.classList.add('some'); }, 9000); };
export const papo = {
  entra(enviar, meu) { manda = enviar; eu = meu; }, sai() { manda = null; eu = 0; lista.textContent = ''; calados.clear(); e.hidden = true; inp.value = ''; e.className = ''; },
  recebe(o) { if (!cfg.chat || calados.has(o.id)) return; linha(o.nome, o.m, o.id); },
  mostra(onde) { e.hidden = !manda || !cfg.chat; e.dataset.onde = onde; e.classList.remove('abre'); inp.placeholder = onde === 'sala' ? 'Escreve para a sala' : 'Enter manda, Esc fecha'; if (document.activeElement === inp && onde !== 'sala') inp.blur(); acorda(); },
  some() { e.hidden = true; }, get aberto() { return document.activeElement === inp; },
  abre(fechou) { if (!manda || !cfg.chat) return false; aoFechar = fechou; e.hidden = false; e.classList.remove('some'); e.classList.add('abre'); inp.focus(); return true; },
};
const fecha = () => { e.classList.remove('abre'); inp.blur(); acorda(); aoFechar?.(); aoFechar = null; };
f.onsubmit = v => { v.preventDefault(); const m = inp.value.trim(); if (m && manda) manda(m); inp.value = ''; if (e.dataset.onde !== 'sala') fecha(); };
inp.addEventListener('keydown', v => { v.stopPropagation(); if (v.repeat && v.key.length === 1 && !inp.value) v.preventDefault(); if (v.key === 'Escape') { v.preventDefault(); inp.value = ''; if (e.dataset.onde === 'sala') inp.blur(); else fecha(); } });   // tecla segurada ao abrir nao vira texto
inp.addEventListener('blur', () => { if (e.classList.contains('abre')) fecha(); }); aoMudar(k => { if (k === 'chat' && !cfg.chat) e.hidden = true; });
