# Los 8 prompts

Cambia lo que va entre [corchetes]. El 1 es para Claude 3D Builds, los demás para Claude Code.

## Prompt 1: dos engranes para imprimir

```
Usa 3D Builds. Quiero dos engranes para imprimir en 3D, uno de 17 dientes
y otro de 43, montados en una base y con una manivela en el chico.

Son para enseñarle a alguien cómo un engrane chico mueve a uno grande,
así que tiene que poder contar las vueltas. El chico debe dar unas
dos vueltas y media por cada vuelta del grande.

Los voy a imprimir en [TU IMPRESORA] con [MATERIAL]. Revisa que giren
sin trabarse y dime cuánto espacio dejaste entre los dientes.
```

## Prompt 2: el resumen

```
Quiero hacer [MÁQUINA] en 3D. Todavía no empieces.

Primero dime en cuatro líneas qué es, en qué piezas se va a separar,
qué puedo contar o medir para saber si quedó bien, y de dónde sacaste
ese número. Si no estás seguro de algo dímelo, no lo inventes.
```

## Prompt 3: las cuentas

```
Ya me gustó el resumen. Ahora saca todas las cuentas que se puedan
comprobar: cuántos dientes, cuántas vueltas y qué distancias.

Ponlas en una tabla y explícame cada una en una línea, como si nunca
hubiera visto una máquina por dentro. Espera a que te diga que sí
antes de empezar.
```

## Prompt 4: la máquina

```
Ya puedes hacer [MÁQUINA] en Blender, escrita en Python.

Haz cada pieza por separado, porque la voy a desarmar. Pon todas las
medidas al principio del archivo, con nombres que se entiendan.
Si lleva engranes, haz los dientes con la forma que tienen los de
verdad y respeta los números de la tabla.
No le pongas logos de ninguna marca.
```

## Prompt 5: que nada se atraviese

```
Antes de sacar el render, compara todas las piezas entre sí y dime
cuáles se están atravesando.

Hazlo también con la máquina girada en tres posiciones distintas,
porque hay choques que solo salen cuando se mueve. Corrígelos y vuelve
a revisar hasta que no quede ninguno.
```

## Prompt 6: pide feedback

```
Saca un render rápido de la máquina armada y otro abierta.

Pídele feedback a un subagent que no haya visto cómo la hiciste, como si
trabajara en esto: piezas que flotan, partes que no se ven, colores
raros, líneas o manchas negras. Arregla lo que encuentre, deja igual
todo lo demás y repítelo una vez más. Con dos rondas es suficiente.
```

## Prompt 7: el video

```
Graba un video de [LO QUE QUIERES QUE SE VEA], de [6] segundos,
[HORIZONTAL, CUADRADO O VERTICAL] y que se vea fluido (60 fps).

Que la máquina se abra en el primer segundo, se quede abierta un momento
y se vuelva a armar. Ponle el título "[TÍTULO]" y abajo este dato:
"[UNA LÍNEA]".

Para que no se tarde, saca un solo render de cada parte sin fondo, todos
desde el mismo ángulo y sin perspectiva, y mueve esos renders.
Enséñame una imagen antes de grabar todo.
```

## Prompt 8: todo en uno

```
Quiero [MÁQUINA] en 3D, hecha en Blender y escrita en Python, y que se
desarme en [4 A 8] piezas.

Antes de empezar dime qué es, en qué piezas se separa y qué puedo contar
o medir para saber si quedó bien. Saca las cuentas en una tabla y espera
a que te diga que sí. Si no estás seguro de un dato, dímelo.

Después haz cada pieza por separado, con las medidas al principio del
archivo. Compara todas las piezas y corrige hasta que ninguna se
atraviese, también con la máquina girada.

Saca un render rápido, pídele feedback a un subagent que no haya visto
cómo la hiciste y arregla lo que encuentre. Máximo dos rondas.

Al final saca un render de cada parte sin fondo, todos desde el mismo
ángulo y sin perspectiva. Con esos renders haz un video fluido (60 fps)
donde la máquina se desarme.

Terminaste cuando ninguna pieza se atraviese, los números coincidan con
la tabla y yo tenga el video en MP4.
```
