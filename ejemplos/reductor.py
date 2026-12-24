# Ejemplo minimo: reductor de dos engranes (17 a 43 dientes). Un diente de mas o de menos y no embona.
# python ejemplos/reductor.py salida/reductor --previa   (rapido, para revisar)
# python ejemplos/reductor.py salida/reductor            (final)
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
from capas import *
a = [x for x in sys.argv[1:] if not x.startswith('--')]; previa = '--previa' in sys.argv
config(a[0] if a else 'salida/reductor', int(a[1]) if len(a) > 1 else (640 if previa else 1900), int(a[2]) if len(a) > 2 else (8 if previa else 22), previa)
nueva(); M = mats_metal(); camara(34, 30)
Z1, Z2, W = 43, 17, 9                                   # la ficha: dientes y ancho
CD, ang = (Z1+Z2)/2, D(202)                             # distancia entre centros = mitad de la suma de dientes (modulo 1)
x, z = CD*math.cos(ang), CD*math.sin(ang); f1, f2 = fase_par(Z2, ang)
print(f'relacion {Z1}/{Z2} = {Z1/Z2:.3f}: el chico da {Z1/Z2:.2f} vueltas por cada vuelta del grande')
capa('piezas')
grande = [engrane(Z1, 0, W, M['acero'], 1, f1, 0, 0, 5.3)]; eje1 = [barra([(4.7, 15), (5.2, 14.5), (5.2, -12.5), (4.7, -13)], M['eje'], 'eje')]
chico = [engrane(Z2, 0, W, M['ruta'], -1, f2, x, z, 3.7, n='chico')]; eje2 = [barra([(3.1, 15), (3.6, 14.5), (3.6, -14.5), (3.1, -15)], M['eje'], 'eje', x, z)]
revisa({'grande': grande, 'chico': chico, 'eje1': eje1, 'eje2': eje2})
fuera = 16; lado = (math.cos(ang)*fuera, 0, math.sin(ang)*fuera)
escena(dict(eje1=eje1, grande=grande, eje2=eje2, chico=chico),                      # de atras hacia adelante
       dict(eje1=(0, 30, 0), grande=(0, 0, 0), eje2=(lado[0], 30, lado[2]), chico=lado),  # cuanto se mueve cada pieza
       dict(chico=(0, .8), eje2=(.1, .9), eje1=(.2, 1)), aire=1.12, piso=-25)
