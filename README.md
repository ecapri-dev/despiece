# Despiece

Skill de Claude Code para crear máquinas en 3D que se desarman pieza por pieza, con Blender y Python. Sin abrir Blender y sin tarjeta de video.

La caja de cambios de `ejemplos/caja-de-cambios` la hizo Claude Opus 5.6 y tiene 177 piezas. Antes de cada render compara todas entre sí, y así salieron varias que se atravesaban y a simple vista no se notaba.

## Instalar
```
git clone https://github.com/ecapri-dev/despiece ~/.claude/skills/despiece
```
En Windows hazlo en Git Bash, que se instala junto con Git. Después abre Claude Code y escribe:
```
/despiece Quiero una bomba de dos engranes que se desarme en 5 piezas
```
La primera vez, Claude instala lo que falta (Python 3.13, `bpy`, Playwright y ffmpeg para el video).

## Probarla sin Claude
```
pip install -r requirements.txt
python ejemplos/reductor.py salida/reductor --previa
```
Sale `a.png` (armado) y `b.png` (abierto).

## Las ocho máquinas
Van de la más fácil a la más difícil. La última columna es lo que revisas para saber si quedó bien.

| # | Máquina | Cómo correrla | Qué revisar |
|---|---|---|---|
| 1 | Dos engranes | `python ejemplos/reductor.py salida/1 --previa` | Dientes del grande entre dientes del chico |
| 2 | Bomba de dos engranes | `python ejemplos/bomba.py salida/2 --previa` | Giran a la misma velocidad, uno para cada lado |
| 3 | Leva (rueda con forma de huevo) | `python ejemplos/ocho_maquinas.py leva salida/3 --previa` | Sube y baja una vez por vuelta |
| 4 | Pistón | `python ejemplos/ocho_maquinas.py piston salida/4 --previa` | Recorre el doble de lo que mide el brazo |
| 5 | Cerradura con llave | `python ejemplos/ocho_maquinas.py cerradura salida/5 --previa` | Con la llave, todos los cortes quedan a la misma altura |
| 6 | Engranes planetarios | `python ejemplos/ocho_maquinas.py planetario salida/6 --previa` | Dientes del aro entre dientes del centro, más 1 |
| 7 | Diferencial | `python ejemplos/ocho_maquinas.py diferencial salida/7 --previa` | Lo que gana una rueda, lo pierde la otra |
| 8 | Caja de 5 velocidades | `python ejemplos/caja-de-cambios/escenas_caja.py 1 salida/8 --previa` | Se multiplican las cuentas de cada par |

De la 3 a la 7 salen cuatro imágenes, `p00.png` a `p03.png`, con la máquina en cuatro momentos de su vuelta. Sin `--previa` salen todos los cuadros para hacer un video en loop.

También viene la máquina de la portada del Article, con sus dos brazos de robot:
```
python ejemplos/maquina-de-la-portada/maquina.py salida/portada 760 6
```

## Qué trae
- `blender/mecanica.py`: engranes helicoidales con perfil de evolvente, ejes, estrías, baleros y la revisión de choques.
- `blender/base.py`: primitivas, materiales, luz de producto y cámara.
- `blender/capas.py`: render por capas, un PNG por pieza.
- `visor/`: anima las capas a 60 fps y graba el MP4.
- `referencias/`: la ficha y los 8 prompts del Article.

Licencia MIT. Hecho por [@0xKapri](https://x.com/0xKapri). Más máquinas en [robotips.app](https://robotips.app).
