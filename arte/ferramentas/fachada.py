"""Fachadas de predio (cor, relevo de luz e brilho) sobre parede de foto CC0. Uso: python fachada.py pasta_texturas saida"""
import sys, numpy as np, cv2
A, O = sys.argv[1:3]
def faz(nome, parede, tom, estilo, sem):
    rng = np.random.default_rng(sem); S = 1024; b = cv2.imread(f'{A}/{parede}_cor.jpg').astype(np.float32); b = cv2.resize(b, (512, 512)); b = np.tile(b, (2, 2, 1)); g = b.mean(-1, keepdims=True); c = b*.35+g*.65*np.array(tom[::-1], np.float32)/255*1.35; em = np.zeros((S, S, 3), np.float32); ru = np.full((S, S), 225., np.float32); me = np.zeros((S, S), np.float32); q = S//4
    esc = np.ones((S, S), np.float32)
    for f in range(4):
        y0 = f*q; c[y0:y0+7] *= .72; c[y0+7:y0+16] *= 1.12                          # laje entre andares
        for k in range(4):
            x0 = k*q
            jan = [(40, 58, 176, 150)] if estilo == 'reto' else [(4, 40, 248, 176)] if estilo == 'vidro' else [(30, 46, 86, 160), (140, 46, 86, 160)]
            for (dx, dy, w, h) in jan:
                x, y = x0+dx, y0+dy; esc[y-6:y+h+4, x-5:x+w+5] *= .80; esc[y+h+4:y+h+14, x-8:x+w+8] *= .62; c[y+h:y+h+7, max(0, x-8):x+w+8] = np.array([196, 200, 204])*rng.uniform(.9, 1)
                cor_v = np.array([92, 74, 58], np.float32)*rng.uniform(.55, 1.0); gr = np.linspace(1.35, .6, h)[:, None, None]; v = np.broadcast_to(cor_v, (h, w, 3))*gr; ceu = np.zeros((h, w, 1), np.float32); cv2.fillPoly(ceu, [np.array([[w*.1, h], [w*.5, 0], [w*.8, 0], [w*.4, h]], np.int32)], 1.); v = v+ceu*26
                r = rng.random()
                if r < .42: hh = int(h*rng.uniform(.25, .9)); pers = np.ones((hh, w, 3), np.float32)*np.array([176, 190, 200])*rng.uniform(.7, .95); pers[::6] *= .8; v = v.copy(); v[:hh] = pers*.75+v[:hh]*.25
                c[y:y+h, x:x+w] = v; ru[y:y+h, x:x+w] = 22; me[y:y+h, x:x+w] = 40
                if rng.random() < .46: cl = np.array([[110, 190, 255], [150, 215, 255], [230, 235, 255]][rng.integers(3)], np.float32); fo = np.clip(1.15-np.hypot(*(np.mgrid[0:h, 0:w]/np.array([h, w])[:, None, None]-np.array([.25, .5])[:, None, None]))*1.1, .15, 1)[..., None]; em[y:y+h, x:x+w] = cl*fo*rng.uniform(.6, 1)*(.8 if r < .42 else 1)
                n = 3 if w > 200 else 2
                for j in range(n+1): xx = x+int(j*w/n); c[y:y+h, max(x, xx-3):xx+3] = 205 if estilo != 'vidro' else 60; em[y:y+h, max(x, xx-3):xx+3] = 0; ru[y:y+h, max(x, xx-3):xx+3] = 120
                for yy in (y, y+h-5): c[yy:yy+5, x:x+w] = 205 if estilo != 'vidro' else 60; em[yy:yy+5, x:x+w] = 0
    c *= cv2.GaussianBlur(esc, (0, 0), 2.5)[..., None]; cv2.imwrite(f'{O}/{nome}_cor.jpg', np.clip(c, 0, 255).astype(np.uint8), [1, 92]); cv2.imwrite(f'{O}/{nome}_luz.jpg', np.clip(em, 0, 255).astype(np.uint8), [1, 90]); cv2.imwrite(f'{O}/{nome}_arm.jpg', np.dstack([me, ru, np.full((S, S), 255.)]).astype(np.uint8), [1, 92])
faz('fachada_a', 'large_red_bricks', (178, 120, 98), 'dupla', 3); faz('fachada_b', 'painted_plaster_wall', (214, 206, 190), 'reto', 8); faz('fachada_c', 'concrete_wall_008', (150, 156, 164), 'vidro', 5)
