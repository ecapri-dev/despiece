# python niveles.py <carpeta> : copias a 1/2 y 1/4 de cada capa, para que las miniaturas no parpadeen.
# <carpeta> puede ser la de una escena o la que tiene varias escenas adentro.
import sys, glob, numpy as np
from PIL import Image
d = sys.argv[1].rstrip('/\\'); L = sorted(set(glob.glob(d+'/*.png')+glob.glob(d+'/*/*.png')))
if not L: sys.exit(f'No hay imagenes en {d}. Primero saca el render por capas, sin --previa.')
for f in L:
    if '@' in f: continue
    a = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32)/255; a[..., :3] *= a[..., 3:]
    for n in (2, 4):
        h, w = a.shape[:2]; H, W = -(-h//n)*n, -(-w//n)*n; b = np.pad(a, ((0, H-h), (0, W-w), (0, 0))).reshape(H//n, n, W//n, n, 4).mean((1, 3)); al = b[..., 3:]; c = np.concatenate([np.where(al > 0, b[..., :3]/np.maximum(al, 1e-6), 0), al], -1); o = Image.fromarray((np.clip(c, 0, 1)*255+.5).astype(np.uint8))
        o.resize((max(1, round(w/n)), max(1, round(h/n))), Image.LANCZOS).save(f.replace('.png', f'@{n}.png')) if (H, W) != (h, w) else o.save(f.replace('.png', f'@{n}.png'))
