# Estudio y render por capas: cada pieza sale como PNG recortado y capas.json guarda su posicion y cuanto se mueve.
# Camara ortografica: mover el PNG en 2D equivale a mover la pieza en 3D. Con unas 7 imagenes tienes una animacion a 60 fps.
import sys; from mecanica import *
class C_: OUT, PX, SPP, PREVIA = 'salida', 1900, 22, False
CAPAS = []
def config(salida, px=1900, muestras=22, previa=False):
    """llamar primero. previa=True saca dos imagenes rapidas: a.png (armado) y b.png (abierto)"""
    C_.OUT, C_.PX, C_.SPP, C_.PREVIA = salida, px, muestras, previa; os.makedirs(salida, exist_ok=True); CAPAS.clear()
def pr(v): v = Vector(v); return [round(v.dot(B.R), 4), round(v.dot(B.U), 4)]
def sale(id, ob, off=(0, 0, 0), t=(0, 1), proyectan=(), **k):
    ap = k.pop('aparece', None); f = f'{C_.OUT}/{id}.png'; b = foto(f, ob, proyectan=proyectan, muestras=C_.SPP, **k); CAPAS.append(dict(id=id, x=b[0], y=b[1], w=b[2]-b[0], h=b[3]-b[1], off=pr(off), t=t, **(dict(aparece=1) if ap else {}))); return b
def sombra(id, ob, off=(0, 0, 0), t=(0, 1)):
    s = bpy.context.scene; b = caja_px(ob, 14); k = C_.PX/s['mm']; b = [max(0, int(b[0]-14*k)), max(0, int(b[1]-6*k)), min(C_.PX, int(b[2]+50*k)), min(C_.PX, int(b[3]+44*k))]
    s.render.resolution_percentage = 34; foto(f'{C_.OUT}/{id}.png', [bpy.data.objects['piso']], sombra=True, proyectan=ob, muestras=64, caja=b); s.render.resolution_percentage = 100
    CAPAS.append(dict(id=id, x=b[0], y=b[1], w=b[2]-b[0], h=b[3]-b[1], off=pr(off), t=t, sombra=1))
def fin(junto=None, **k):
    if junto: sale('todo_junto', junto)
    json.dump(dict(mm=bpy.context.scene['mm'], px=C_.PX, capas=CAPAS, **k), open(f'{C_.OUT}/capas.json', 'w'))
def encuadra(C, off, aire=1.1, piso=-3):
    bpy.context.view_layer.update(); a = b = 1e9; c = d = -1e9
    for k, ob in C.items():
        for o in ob:
            for q in o.bound_box:
                for f in ((0, 0, 0), off.get(k, (0, 0, 0))): p = o.matrix_world @ Vector(q)+Vector(f); a, c = min(a, p.dot(B.R)), max(c, p.dot(B.R)); b, d = min(b, p.dot(B.U)), max(d, p.dot(B.U))
    return estudio(tuple(B.R*(a+c)/2+B.U*(b+d)/2), max(c-a, d-b)*aire, C_.PX, piso)
def escena(C, off, T_, aire, piso, junto=()):
    """C en orden de atras hacia adelante. junto: capas que llevan version con la sombra de las demas"""
    todo = [o for q in C.values() for o in q]; encuadra(C, off, aire, piso)
    if C_.PREVIA:
        foto(f'{C_.OUT}/a.png', todo, muestras=C_.SPP, caja=[0, 0, C_.PX, C_.PX]); [mueve(C[k], off[k]) for k in off]; foto(f'{C_.OUT}/b.png', todo, muestras=C_.SPP, caja=[0, 0, C_.PX, C_.PX]); return
    sombra('sombra', todo)
    for k, q in C.items():
        if k in junto: sale(k+'_junto', q, off.get(k, (0, 0, 0)), T_.get(k, (0, 1)), proyectan=[o for o in todo if o not in q])
        sale(k, q, off.get(k, (0, 0, 0)), T_.get(k, (0, 1)))
    fin(todo)
