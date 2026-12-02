# Croquis y planos con el estilo del sitio (Arq Plano 27)

Herramientas para convertir renders y planos de la clienta al mismo estilo que los croquis
que se ven en el sitio de Framer (lista "Proyectos" de Inicio y sección "01 Render / 02 Plano"
de cada proyecto).

El primero que se hizo fue el de **Obra Olleros** (la cocina). Está en `ejemplos/`, con el
original y el resultado, como referencia de cómo tiene que quedar.

## Requisitos

Python 3 con `numpy` y `Pillow` (no hace falta OpenCV ni SciPy).

```bash
pip install numpy pillow
```

## 1. Render → croquis (`croquis.py`)

Para renders de SketchUp (u otro programa) con cielo y piso de fondo.

```bash
python3 croquis.py render.jpg croquis.png
```

Qué hace:

- Saca el fondo (cielo celeste, piso gris y sombras sobre el piso) y lo deja transparente.
- Pasa los colores a 4 tonos de gris cálido claro, como los croquis del sitio.
- Dibuja los bordes como líneas finas en gris oscuro cálido y agrega un grano suave de lápiz.
- Al vidrio de las ventanas le pone la sombra diagonal de los otros croquis.
- Lo centra en un lienzo de **1942×809 px**, apoyado sobre una línea de piso larga
  (igual medida y posición que los croquis existentes).

**Antes de usarlo con otra imagen**, revisar el bloque `AJUSTES POR IMAGEN` al principio del
script: tiene recortes específicos de la cocina de Olleros (cable del colgante, restos del
horizonte, sombra a la derecha del muro). Para otra imagen, ponerlos en `None` y ajustar
según lo que quede suelto.

Consejo: si el render se exporta en **vista frontal con proyección paralela** (SketchUp:
Cámara → Proyección paralela + vista Frente), el resultado se parece mucho más a los
croquis de fachada del sitio.

Para ver cómo queda sobre el fondo del sitio (gris verdoso `rgb(189,187,166)`), la imagen se
puede multiplicar sobre ese color, que es lo que hace la página.

## 2. Plano → plano del sitio (`plano.py`)

Para planos con **bloques negros y líneas blancas sobre fondo blanco**.

```bash
python3 plano.py plano.png plano-sitio.png
```

Qué hace:

- El blanco de afuera pasa a transparente.
- Los bloques quedan en negro y las líneas blancas pasan al claro cálido `rgb(226,222,196)`
  de los otros planos (los vidrios encerrados quedan en ese mismo tono suave).
- Lo centra en un lienzo de **1495×1052 px**, con 920 px de alto de dibujo.

Si la imagen ya viene con el encuadre deseado (por ejemplo, con aire arriba para que el dibujo
quede más chico y más abajo), usar `--mantener-encuadre`: respeta los márgenes del original en
vez de recortar al dibujo.

```bash
python3 plano.py plano.png plano-sitio.png --mantener-encuadre
```

El plano actual de Obra Olleros se hizo así.

## 3. Cargarlo en Framer

- **Croquis de la lista de Inicio**: componente `CroquisLista` (propiedades "Croquis 1…6").
- **Página del proyecto**: campos del CMS "Croquis render" (01 Render) y "Croquis plano"
  (02 Plano) del proyecto que corresponda.
