"""Convierte un render (SketchUp) en un croquis con el estilo de los del sitio:
grises cálidos claros, líneas finas, fondo transparente y línea de piso larga."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

src, dst = sys.argv[1], sys.argv[2]

# --- AJUSTES POR IMAGEN -------------------------------------------------------------
# Estos valores son de la cocina de Obra Olleros (render de SketchUp de 1085x570 px).
# Para otro render, revisar el resultado y ajustar (o poner None para no recortar):
RECORTE_ARRIBA = 78            # filas de arriba a borrar (cable del colgante sobre el mueble)
HORIZONTE = (272, 390)         # borrar x < 272 en las filas y < 390 (restos de la línea del horizonte)
RECORTE_DERECHA = 969          # borrar x >= 969 (sombra proyectada a la derecha del muro)
# -------------------------------------------------------------------------------------
im = Image.open(src).convert("RGB")
a = np.array(im).astype(np.int32)
H, W, _ = a.shape
r, g, b = a[..., 0], a[..., 1], a[..., 2]
mx, mn = a.max(-1), a.min(-1)
lum = (0.299 * r + 0.587 * g + 0.114 * b)

# --- fondo: cielo + piso gris + sombra proyectada sobre el piso, conectados al borde ---
cielo = (b > r + 40) & (b > 150)
piso = (np.abs(r - 195) < 14) & (np.abs(g - 194) < 14) & (np.abs(b - 199) < 14)
sombra = ((mx - mn) <= 4) & (lum >= 110) & (lum <= 205)
cand = cielo | piso | sombra
# relleno por inundación desde los bordes (dilatación iterativa dentro de los candidatos)
fondo = np.zeros_like(cand)
fondo[0, :] = cand[0, :]; fondo[-1, :] = cand[-1, :]; fondo[:, 0] = cand[:, 0]; fondo[:, -1] = cand[:, -1]
while True:
    d = fondo.copy()
    d[1:, :] |= fondo[:-1, :]; d[:-1, :] |= fondo[1:, :]; d[:, 1:] |= fondo[:, :-1]; d[:, :-1] |= fondo[:, 1:]
    d &= cand
    if (d == fondo).all():
        break
    fondo = d
if RECORTE_ARRIBA:
    fondo[:RECORTE_ARRIBA, :] = True
if HORIZONTE:
    fondo[:, :HORIZONTE[0]] |= (np.arange(H) < HORIZONTE[1])[:, None]
if RECORTE_DERECHA:
    fondo[:, RECORTE_DERECHA:] = True
obj = ~fondo
# limpiar bordes sueltos
objm = Image.fromarray((obj * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
obj = np.array(objm) > 127

# vidrio de la ventana (cielo encerrado): tono medio con sombra diagonal, como en los croquis
vidrio = cielo & obj

# --- tonos: luminancia posterizada a la paleta cálida de los croquis ---
L = np.array(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float)
L[vidrio] = 150
t = np.clip((L - 40) / 200.0, 0, 1)
niveles = 4
t = np.round(t * (niveles - 1)) / (niveles - 1)
oscuro = np.array([172, 166, 157])
claro = np.array([222, 216, 207])
col = oscuro[None, None, :] * (1 - t[..., None]) + claro[None, None, :] * t[..., None]

# sombra diagonal suave en el vidrio
yy, xx = np.mgrid[0:H, 0:W]
diag = ((xx - yy * 1.6) % 260) < 120
col[vidrio & diag] *= 0.93

# --- líneas: bordes de la imagen original ---
gris = Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
gx = np.array(gris.filter(ImageFilter.Kernel((3, 3), [-1, 0, 1, -2, 0, 2, -1, 0, 1], 1, 128))).astype(int) - 128
gy = np.array(gris.filter(ImageFilter.Kernel((3, 3), [-1, -2, -1, 0, 0, 0, 1, 2, 1], 1, 128))).astype(int) - 128
mag = np.hypot(gx, gy)
lineas = (mag > 38) & obj
fuerza = np.clip((mag - 38) / 70, 0, 1)[..., None]
tinta = np.array([112, 109, 100])
col = np.where(lineas[..., None], col * (1 - 0.65 * fuerza) + tinta * 0.65 * fuerza, col)

# borde del contorno del objeto
contorno = obj & ~np.array(Image.fromarray((obj * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)))
col[contorno] = tinta

# grano de lápiz
rng = np.random.default_rng(7)
col += rng.normal(0, 3.0, col.shape)
col = np.clip(col, 0, 255)

rgba = np.dstack([col, obj * 255]).astype(np.uint8)
dib = Image.fromarray(rgba, "RGBA")
bbox = dib.getbbox()
dib = dib.crop(bbox)

# --- componer en lienzo como los croquis del sitio (1942x809) ---
CW, CH = 1942, 809
alto = 375
esc = alto / dib.height
dib = dib.resize((round(dib.width * esc), alto), Image.LANCZOS)
lienzo = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
base = 645
x0 = (CW - dib.width) // 2
lienzo.alpha_composite(dib, (x0, base - dib.height))
d = ImageDraw.Draw(lienzo)
d.line([(255, base - 1), (1690, base - 1)], fill=(110, 108, 100, 255), width=1)
lienzo.save(dst)
print("ok", dib.size, bbox)
