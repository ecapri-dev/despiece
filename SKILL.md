---
name: despiece
description: Crea máquinas y mecanismos en 3D con Blender por código (Python, bpy) que se desarman pieza por pieza, con números comprobables, revisión de choques y video a 60 fps. Úsala cuando pidan modelar, explicar o desarmar una máquina, un mecanismo, un engrane, un motor o un aparato en 3D, o hacer un video de despiece.
---

# Despiece

Convierte una máquina en un modelo 3D que se puede desarmar y explicar. Todo se escribe en Python con `bpy`: no hace falta abrir Blender ni tener tarjeta de video.

`<skill>` es la carpeta donde está este archivo. Trabaja en la carpeta del usuario, no aquí.

## Cómo hablarle al usuario
Quien usa esto puede no saber nada de 3D, de mecánica ni de programación. Explica con palabras comunes y ejemplos de todos los días. Si una palabra técnica hace falta, di qué es la primera vez. Los nombres técnicos de abajo son para ti.

## Instalar (una vez)
```
python3.13 -m venv ~/.despiece && . ~/.despiece/bin/activate   # Windows: py -3.13 -m venv
pip install -r <skill>/requirements.txt
cd <skill> && npm install && npx playwright install chromium   # solo para grabar video; también pide ffmpeg
```
`bpy` 5.3.1 solo corre con Python 3.13.

## Flujo (en este orden, sin saltarse pasos)

1. **La ficha.** Llénala con el usuario antes de escribir código (`referencias/ficha.md`): qué máquina, qué piezas se separan, qué pieza se mueve y cuál es su número, y de dónde sale el dato. Si no hay fuente para un número, márcalo `[VERIFICAR]`. Nunca lo inventes.
2. **Los números primero.** Calcula todo lo que se puede comprobar (dientes, relaciones, carreras, distancias entre ejes) e imprímelo antes de modelar. Pide el OK del usuario.
3. **Modela por código.** Una función por pieza y cada medida con nombre arriba del archivo. Usa `blender/mecanica.py` (engrane, eje, estría, balero, tuerca, sólido de revolución) y `blender/base.py` (caja, cilindro, torno, prisma, tubo, resta, texto). Sin logos de marcas.
4. **Revisa que nada se atraviese.** `revisa({...})` compara todas las piezas y también busca mallas abiertas. Repítelo con el mecanismo girado en 2 o 3 posiciones. Hasta que diga `REVISION OK`, no renderices.
5. **Previas y crítica.** `--previa` saca `a.png` (armado) y `b.png` (abierto) en segundos, o en unos minutos si la máquina tiene muchas piezas. Ábrelas y revísalas como crítico: piezas que flotan sin razón, caras que la cámara no ve, poco contraste, color lavado, sombras o líneas negras. Corrige y repite. Si puedes, pide la crítica a un subagente que no haya visto el código. Máximo dos rondas antes de enseñarle al usuario.
6. **Render por capas.** `escena(C, off, tiempos, aire, piso)` saca un PNG por pieza y un `capas.json`. Luego `python <skill>/visor/niveles.py <carpeta_escena>` hace las copias chicas.
7. **Video.** `node <skill>/visor/graba.mjs <carpeta_escena> video.mp4 --titulo "The *Synchro*" --dato "..." --formato 16x9`. Formatos: `16x9` (horizontal), `1x1` (cuadrado), `4x5` (vertical). `--still 2.5` saca una imagen fija para revisar antes de grabar.

## Convenciones que evitan errores
- Los ejes de giro van a lo largo de Y. La cámara ve las caras -X, -Y y +Z: orienta la máquina para que lo importante mire hacia allá.
- El módulo de los engranes es 1. Distancia entre centros = (dientes1 + dientes2) / 2. Dos engranes que embonan llevan hélice contraria (`mano` 1 y -1) y las fases de `fase_par`.
- `C` va en orden de atrás hacia adelante: así se pintan las capas.
- Dos piezas que comparten un plano exacto salen con manchas negras. Sepáralas 0.05 o hazlas una sola.
- Un naranja en la pantalla se va a rojo con luz de estudio: sube el verde del color y revisa en la previa.
- Para que un engrane gire sin fin basta renderizar el giro de un solo diente (12 cuadros) y repetirlo.

## Ejemplos
Ocho máquinas, de la más fácil a la más difícil. Todas pasaron la revisión con 0 choques. Si la que piden se parece a una, parte de ahí.
- `ejemplos/reductor.py`: dos engranes, 20 líneas. Empieza por aquí.
- `ejemplos/bomba.py`: bomba de dos engranes que se desarma en 5 piezas.
- `ejemplos/ocho_maquinas.py <nombre> <salida> --previa`: `bomba`, `leva`, `piston`, `cerradura`, `planetario` y `diferencial` en movimiento. Cada función devuelve las piezas y una `pose(q)` que las mueve con `q` de 0 a 1.
- `ejemplos/caja-de-cambios/`: caja manual de 5 velocidades con 10 engranes, sincronizadores, horquillas y carcasa. `python escenas_caja.py <1 a 8> <salida> --previa`.
- `ejemplos/maquina-de-la-portada/maquina.py <salida> 760 6`: una máquina grande con estructura de aluminio, tren de engranes, motor, dos brazos de robot, banda y tablero. Copia de aquí `perfil`, `eslabon`, `brazo` y `fase` (acomoda los dientes de una cadena de engranes).

## Qué no hace
- No sustituye al CAD: no da tolerancias de fabricación ni prueba resistencia. Para imprimir o fabricar una pieza, usa Claude 3D Builds y que alguien con experiencia la revise.
- No simula física. Las relaciones de giro son geometría (dientes contados), sin fricción ni carga.
- No reproduce diseños de marca ni logos.
