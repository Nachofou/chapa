"""Pasa un plano negro con líneas blancas sobre fondo blanco al estilo de los planos del sitio:
bloques negros, líneas claras cálidas y fondo transparente."""
import sys
import numpy as np
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
# --mantener-encuadre: respeta los márgenes de la imagen original (no recorta al dibujo)
mantener = "--mantener-encuadre" in sys.argv[3:]
im = Image.open(src).convert("RGBA")
fondo_blanco = Image.new("RGBA", im.size, (255, 255, 255, 255))
fondo_blanco.alpha_composite(im)
a = np.array(fondo_blanco.convert("RGB")).astype(np.float32)
H, W, _ = a.shape
lum = a @ np.array([0.299, 0.587, 0.114])

# fondo blanco conectado al borde
cand = lum > 200
fondo = np.zeros_like(cand)
fondo[0, :] = cand[0, :]; fondo[-1, :] = cand[-1, :]; fondo[:, 0] = cand[:, 0]; fondo[:, -1] = cand[:, -1]
while True:
    d = fondo.copy()
    d[1:, :] |= fondo[:-1, :]; d[:-1, :] |= fondo[1:, :]; d[:, 1:] |= fondo[:, :-1]; d[:, :-1] |= fondo[:, 1:]
    d &= cand
    if (d == fondo).all():
        break
    fondo = d

# color: negro queda negro, blanco interior pasa al claro cálido de las líneas de los otros planos
claro = np.array([226, 222, 196], np.float32)
t = np.clip(lum / 255.0, 0, 1)[..., None]
col = claro * t
alpha = np.where(fondo, 0, 255).astype(np.float32)

# borde suave: píxeles grises pegados al fondo se vuelven negro semitransparente
cerca = np.zeros_like(fondo)
for dy in (-2, -1, 0, 1, 2):
    for dx in (-2, -1, 0, 1, 2):
        cerca |= np.roll(np.roll(fondo, dy, 0), dx, 1)
borde = cerca & ~fondo & (lum > 60)
alpha[borde] = np.clip((255 - lum[borde]) * 1.4, 0, 255)
col[borde] = 0

out = Image.fromarray(np.dstack([col, alpha]).astype(np.uint8), "RGBA")
if not mantener:
    out = out.crop(out.getbbox())

# lienzo como los otros planos del sitio
CW, CH = 1495, 1052
alto = CH if mantener else 920
esc = min(alto / out.height, CW / out.width)
out = out.resize((round(out.width * esc), round(out.height * esc)), Image.LANCZOS)
lienzo = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
lienzo.alpha_composite(out, ((CW - out.width) // 2, (CH - out.height) // 2))
lienzo.save(dst)
print("ok", out.size)
