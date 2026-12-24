# Bomba de dos engranes: un par de engranes iguales gira dentro de una caja y empuja el liquido por la orilla.
# python ejemplos/bomba.py salida/bomba --previa   (rapido, para revisar)
# python ejemplos/bomba.py salida/bomba            (final)
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
from capas import *
# ---- medidas (modulo 1: un diente mide 1 de alto sobre el radio de paso)
Z = 14; ANCHO = 14; JUEGO = .12                          # dientes de cada engrane, ancho y espacio libre
CD = Z; XA, XB = -CD/2, CD/2; RA = Z/2+1                  # distancia entre centros y radio de afuera
PARED, FONDO, TAPA = 4.6, 6, 5; REJE = 3.0               # paredes, fondo, tapa y radio del eje
Y0, Y1 = -ANCHO/2-JUEGO, ANCHO/2+JUEGO                    # cara de enfrente y del fondo de la camara
def ocho(r, n=40):                                       # contorno que envuelve los dos circulos
    return [(XB+r*math.cos(t), r*math.sin(t)) for t in np.linspace(-math.pi/2, math.pi/2, n)]+[(XA+r*math.cos(t), r*math.sin(t)) for t in np.linspace(math.pi/2, 3*math.pi/2, n)]
def placa(pts, y0, y1, m, n, b=.5): o = prisma([(x, -z) for x, z in pts], 0, y1-y0, m, b, 3, n); o.rotation_euler = (D(-90), 0, 0); o.location = (0, y0, 0); return o
hoyo = lambda x, r, y0, y1, m=None: barra([(r, y0), (r, y1)], m, 'h', x, 0)
TOR = [(XA-RA-PARED*.42, 0), (XB+RA+PARED*.42, 0)]+[(sx*CD/2*1.0, sz*(RA+PARED*.42)) for sx in (-1, 1) for sz in (-1, 1)]
def arma(M):
    """arma la bomba y regresa sus piezas: cuerpo, engrane libre, engrane del motor, tapa y tornillos"""
    # ---- cuerpo con la camara, los asientos de los ejes y las dos bocas (entra por abajo, sale por arriba)
    cuerpo = placa(ocho(RA+PARED), Y0, Y1+FONDO, M['pintura'], 'cuerpo')
    for x, q in ((XA, 0), (XB, .01)): resta(cuerpo, barra([(RA+JUEGO, Y0-5-q), (RA+JUEGO, Y1+q), (REJE+.08, Y1+q), (REJE+.08, Y1+FONDO-1.5-q)], M['pintura'], 'h', x, 0))   # q: dos caras en el mismo plano dan problemas
    bocas = []
    for s in (1, -1):
        t = torno([(2.6, 0), (5.2, 0), (5.2, 7.5), (6.6, 7.9), (6.6, 10.6), (6.2, 11), (3.0, 11), (2.6, 10.6), (2.6, 0)], M['pintura'], 0, 0, 0, 72, 'boca'); t.location = (0, .8, s*(RA+PARED-1.2)); t.rotation_euler = (0 if s > 0 else math.pi, 0, 0); bocas.append(t)
        resta(cuerpo, cil(.013, .8, 1 if s > 0 else -31, 2.6, 30, M['pintura'], .2, 50, 'z', 'h'))
    for x, z in TOR: resta(cuerpo, barra([(.95, Y0-2), (.95, Y0+7)], M['pintura'], 'h', x, z))
    # ---- los dos engranes son iguales: mismo numero de dientes, misma velocidad, sentidos contrarios
    f1, f2 = fase_par(Z, 0)
    eng = lambda x, f, m: engrane(Z, 0, ANCHO, m, 0, f, x, 0, REJE, n='engrane')
    motor = [eng(XA, f1, M['ruta']), barra([(REJE-.5, Y1+FONDO-2.4), (REJE-.02, Y1+FONDO-2.9), (REJE-.02, -30), (REJE-.6, -30.6)], M['eje'], 'eje', XA)]
    libre = [eng(XB, f2, M['acero']), barra([(REJE-.5, Y1+FONDO-2.4), (REJE-.02, Y1+FONDO-2.9), (REJE-.02, Y0-TAPA+1.4), (REJE-.5, Y0-TAPA+1.9)][:3]+[(REJE-.5, Y0-TAPA+.9)], M['eje'], 'eje', XB)]
    # ---- tapa: el eje del motor la atraviesa, el otro se queda adentro
    tapa = placa(ocho(RA+PARED), Y0-TAPA-.05, Y0-.05, M['zinc'], 'tapa'); resta(tapa, hoyo(XA, REJE+.08, -40, 0), hoyo(XB, REJE+.08, Y0-TAPA+.6, 0))
    sello = rev([(REJE+.1, Y0-TAPA-1.5), (5.6, Y0-TAPA-1.5), (6, Y0-TAPA-1.1), (6, Y0-TAPA-.08), (REJE+.1, Y0-TAPA-.08)], M['laton'], 'sello', XA)
    for x, z in TOR: resta(tapa, barra([(1.12, -40), (1.12, 0)], M['pintura'], 'h', x, z))
    torn = [o for x, z in TOR for o in (hexa(x, Y0-TAPA-.1, z, 1.8, 1.7, M['oscuro'], '-y'), barra([(.85, Y0-TAPA-.05), (.85, Y0+5)], M['oscuro'], 'tornillo', x, z))]
    return dict(cuerpo=[cuerpo]+bocas, libre=libre, motor=motor, tapa=[tapa, sello], tornillos=torn)
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; previa = '--previa' in sys.argv
    config(a[0] if a else 'salida/bomba', int(a[1]) if len(a) > 1 else (640 if previa else 1900), int(a[2]) if len(a) > 2 else (8 if previa else 22), previa)
    nueva(); camara(32, 34); capa('piezas'); P = arma(mats_metal())
    print(f'cada engrane tiene {Z} dientes: giran a la misma velocidad ({Z}/{Z} = 1), uno para cada lado'); revisa(P)
    escena(P, dict(cuerpo=(0, 26, 0), libre=(5, 2, 0), motor=(-5, -4, 0), tapa=(0, -30, 0), tornillos=(0, -48, 0)), dict(tornillos=(0, .7), tapa=(.08, .85), motor=(.2, 1), libre=(.25, 1), cuerpo=(.1, .9)), aire=1.08, piso=-RA-PARED-10)
