# Caja de cambios manual de 5 velocidades (3 ejes, engranes helicoidales de toma constante). Unidades: modulo = 1.
# Ejes a lo largo de Y: la entrada (motor) queda en +Y y la salida en -Y, hacia la camara.
# Todo par suma 60 dientes, asi que la distancia entre ejes es siempre 30: por eso caben todos en los mismos dos ejes.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'blender'))
import base as B
from base import *
import numpy as np
S = 60; CD = S/2; FI = D(215)                       # distancia entre ejes y direccion del eje secundario visto desde el principal
CX, CZ = CD*math.cos(FI), CD*math.sin(FI); HEL = math.tan(D(22)); AP = D(20)
# velocidad: (dientes en el secundario, dientes en el principal, centro en y, ancho, lado del sincronizador)
PARES = {'e': (36, 24, 32, 7.2, -1), 3: (31, 29, 8.8, 6.4, 1), 2: (25, 35, 0, 6.4, -1), 1: (17, 43, -20.8, 7.2, 1), 5: (39, 21, -32, 6.4, -1)}
SINC = {'34': 19.2, '12': -10.4, '5': -42.4}        # centro de cada collar
VIAJE = {1: ('12', -2.7), 2: ('12', 2.9), 3: ('34', -2.9), 4: ('34', 4.0), 5: ('5', 2.9)}
def relacion(v): return 1.0 if v == 4 else PARES['e'][0]/PARES['e'][1]*PARES[v][1]/PARES[v][0]
def mats_caja():
    m = lambda n, *a, **k: mat(n, *a, **k)
    return dict(acero=m('ac', '#c3c7cd', 1, .27, var=.05, escala=.6, canto=.14), acero2=m('ac2', '#8d939c', 1, .30, var=.05, escala=.6, canto=.14), eje=m('eje', '#d9dbde', 1, .2, var=.04, escala=.5, canto=.1),
        oscuro=m('osc', '#4a4e57', 1, .36, var=.05, escala=.6, canto=.14), laton=m('lat', '#dca23a', 1, .24, var=.05, escala=.8, canto=.1), pintura=m('pin', '#e9680a', 0, .42, ruido=.16, escala=2.6, coat=.30, canto=.35, var=.05), dentro=m('den', '#c9c6c0', .6, .5, ruido=.14, escala=1.8),
        zinc=m('zin', '#d6d6d2', 1, .28, canto=.12), negro=m('neg', '#1b1c20', 0, .34, coat=.3, canto=.2), corte=m('cor', '#f3e9d8', 0, .45), blanco=m('bla', '#f6f4ef', 0, .4), junta=m('jun', '#2a2b30', 0, .7), ruta=m('rut', '#ff7d10', .55, .28, coat=.45, canto=.14), ruta2=m('rut2', '#ff9a2a', .55, .28, coat=.45, canto=.12), jaula=m('jau', '#b98a3a', 1, .35))
# ---------- malla por anillos: cada anillo = (angulos, radios, y, giro, cx, cz). Cierra como toro.
def camara(el=50, phi=38):
    """cambia el angulo de la camara ortografica para una escena (elevacion, giro)"""
    B.EL, B.PHI = D(el), D(phi); B.R = Vector((math.cos(B.PHI), -math.sin(B.PHI), 0)); B.F = Vector((math.sin(B.PHI)*math.cos(B.EL), math.cos(B.PHI)*math.cos(B.EL), -math.sin(B.EL))); B.U = B.R.cross(B.F)
def anillos(L, m, n, ang=32, cierra=True):
    N = len(L[0][0]); V = []; Fc = []
    for th, r, y, tw, cx, cz in L:
        a = np.asarray(th)+tw; r = np.broadcast_to(r, (N,)); V += [(cx+q*math.cos(t), y, cz+q*math.sin(t)) for t, q in zip(a, r)]
    K = len(L)
    for i in range(K if cierra else K-1):
        j = (i+1) % K
        for k in range(N): l = (k+1) % N; Fc.append((i*N+k, i*N+l, j*N+l, j*N+k))
    me = bpy.data.meshes.new(n); me.from_pydata(V, [], Fc); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); return de_bm(bm, n, m, ang)
CIR = lambda N=128: np.linspace(0, 2*math.pi, N, endpoint=False)
def rev(perfil, m, n='rev', cx=0, cz=0, N=128, ang=32):
    """solido de revolucion con hueco: perfil cerrado [(r, y)]"""
    t = CIR(N); return anillos([(t, r, y, 0, cx, cz) for r, y in perfil], m, n, ang)
def barra(perfil, m, n='barra', cx=0, cz=0, N=96):
    """solido de revolucion macizo: perfil abierto [(r, y)] de un extremo al otro"""
    return rev([(1e-4, perfil[0][1])]+perfil+[(1e-4, perfil[-1][1])], m, n, cx, cz, N)
def diente(Z, juego=.05):
    """contorno del engrane: evolvente de 20 grados, modulo 1. Regresa angulos y radios en orden"""
    rp, rb, ra, rf = Z/2, Z/2*math.cos(AP), Z/2+1, Z/2-1.25; inv = lambda a: math.tan(a)-a; r0 = max(rb, rf+.28); med = math.pi/(2*Z)-juego/(2*rp)
    psi = lambda r: med+inv(AP)-(inv(math.acos(rb/r)) if r > rb else 0); paso = math.pi/Z; p0 = psi(r0); w = (paso-p0)
    lado = [(-paso, rf), (-(p0+w*.42), rf), (-(p0+w*.12), rf+.09)] + [(-psi(r), r) for r in np.linspace(r0, ra-.07, 7)] + [(-(psi(ra)-.10/ra), ra)]
    un = lado+[(0, ra)]+[(-a, r) for a, r in lado[:0:-1]]; T, Rr = [], []
    for k in range(Z):
        for a, r in un: T.append(2*math.pi*k/Z+a); Rr.append(r)
    return np.array(T), np.array(Rr)
def engrane(Z, y, w, m, mano=1, fase=0, cx=0, cz=0, hueco=5.3, cubo=None, plano=False, n='engrane'):
    """fase: angulo donde queda el centro de un diente, en el plano medio. mano: sentido de la helice"""
    T, r = diente(Z); T = T+fase; rf = Z/2-1.25; h = w/2; tw = lambda q: mano*HEL*q/(Z/2); ch = .42; L = []
    for q in (-h+ch, -h/2, 0, h/2, h-ch): L.append((T, r, y+q, tw(q), cx, cz))
    baja = lambda q, s: (T, np.minimum(r, np.where(r > Z/2-.4, r-ch*.9, r)), y+q, tw(q), cx, cz)
    cubo = cubo or min(rf-2, hueco+2.4); hondo = 0 if plano or rf-cubo < 4 else min(1.5, w*.22)
    def cara(s):
        g = [baja(s*h, s), (T, rf-.9, y+s*h, tw(s*h), cx, cz)]
        if hondo: g += [(T, rf-1.5, y+s*h, 0, cx, cz), (T, rf-2.0, y+s*(h-hondo), 0, cx, cz), (T, cubo+.7, y+s*(h-hondo), 0, cx, cz), (T, cubo+.2, y+s*h, 0, cx, cz)]
        return g+[(T, hueco+.35, y+s*h, 0, cx, cz), (T, hueco, y+s*(h-.35), 0, cx, cz)]
    return anillos(L+cara(1)+cara(-1)[::-1], m, n, 30)
def estria(R0, alto, Zs, N=8):
    """contorno estriado: Zs dientes de lados rectos entre R0 y R0+alto"""
    t, r = [], []
    for k in range(Zs):
        for a, h in ((0, 0), (.22, 0), (.30, .85), (.36, 1), (.64, 1), (.70, .85), (.78, 0)): t.append(2*math.pi*(k+a)/Zs); r.append(R0+alto*h)
    return np.array(t), np.array(r)
RS, ZS = 11.0, 36                                    # estria comun de cubo, collar y dientes de acople
def cubo_sinc(y, m, a=-3.0, b=3.0):
    T, r = estria(RS, .75, ZS); L = [(T, np.minimum(r, RS+.3), y+a, 0, 0, 0), (T, r, y+a+.4, 0, 0, 0), (T, r, y+b-.4, 0, 0, 0), (T, np.minimum(r, RS+.3), y+b, 0, 0, 0)]
    c = lambda s, q: [(T, 9.6, y+q, 0, 0, 0), (T, 9.2, y+q-s*1.0, 0, 0, 0), (T, 7.2, y+q-s*1.0, 0, 0, 0), (T, 6.8, y+q, 0, 0, 0), (T, 5.25, y+q, 0, 0, 0)]
    return anillos(L+c(1, b)+c(-1, a)[::-1], m, 'cubo', 30)
def collar(y, m, a=-4, b=4, n='collar'):
    """collar con ranura para la horquilla (de -1.6 a 1.6). a, b: para partirlo en dos capas"""
    T, r = estria(RS+.06, .80, ZS); per = [(14.6, -4), (15.2, -3.5), (15.2, -2.0), (14.8, -1.6), (13.0, -1.6), (13.0, 1.6), (14.8, 1.6), (15.2, 2.0), (15.2, 3.5), (14.6, 4)]
    pe = [p for p in per if a-1e-6 <= p[1] <= b+1e-6]
    if a > -4: pe = [(13.0, a)]+[p for p in pe if p[1] > a+1e-6]
    if b < 4: pe = [p for p in pe if p[1] < b-1e-6 or p[0] > 13.01]
    L = [(T, q, y+h, 0, 0, 0) for q, h in pe]
    return anillos(L+[(T, r+.35, y+b, 0, 0, 0), (T, r, y+b-.45, 0, 0, 0), (T, r, y+a+.45, 0, 0, 0), (T, r+.35, y+a, 0, 0, 0)], m, n, 30)
def acople(yc, s, M, m=None):
    """dientes de acople y cono, pegados a la cara del engrane. yc: cara; s: hacia donde esta el collar"""
    T, r = estria(RS, .70, ZS); m = m or M['acero']; f = lambda q: yc+s*q; p = 5.4
    L = [(T, r, f(0), 0, 0, 0), (T, r, f(.75), 0, 0, 0), (T, RS-.1, f(1.15), 0, 0, 0), (T, 9.7, f(1.15), 0, 0, 0), (T, 9.0, f(2.7), 0, 0, 0), (T, 8.6, f(2.8), 0, 0, 0), (T, p, f(2.8), 0, 0, 0), (T, p, f(0), 0, 0, 0)]
    return anillos(L, m, 'acople', 28)
def aro(yc, s, M, m=None):
    """anillo sincronizador de laton, montado en el cono"""
    T, r = estria(RS, .62, ZS); f = lambda q: yc+s*q
    L = [(T, np.minimum(r, RS+.2), f(1.35), 0, 0, 0), (T, r, f(1.6), 0, 0, 0), (T, r, f(2.1), 0, 0, 0), (T, RS-.1, f(2.45), 0, 0, 0), (T, 10.3, f(2.45), 0, 0, 0), (T, 10.1, f(2.75), 0, 0, 0), (T, 9.15, f(2.75), 0, 0, 0), (T, 9.72, f(1.35), 0, 0, 0)]
    return anillos(L, m or M['laton'], 'aro', 28)
def balero(y, M, ri=5.4, ro=11, w=5.6, cx=0, cz=0):
    h = w/2; rm = (ri+ro)/2; g = (ro-ri)*.17; b = .35; o = []
    o.append(rev([(ro-b, y-h), (ro, y-h+b), (ro, y+h-b), (ro-b, y+h), (rm+g+.1, y+h), (rm+g, y+h-.2), (rm+g, y-h+.2), (rm+g+.1, y-h)], M['eje'], 'balero', cx, cz))
    o.append(rev([(rm-g-.1, y-h), (rm-g, y-h+.2), (rm-g, y+h-.2), (rm-g-.1, y+h), (ri+b, y+h), (ri, y+h-b), (ri, y-h+b), (ri+b, y-h)], M['eje'], 'balero', cx, cz)); rb = g*1.45; K = 10
    for k in range(K):
        a = 2*math.pi*k/K+.2; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=rb); q = de_bm(bm, 'bola', M['zinc'], 180); q.location = (cx+rm*math.cos(a), y, cz+rm*math.sin(a)); o.append(q)
    o.append(rev([(rm+g*.55, y-h*.62), (rm+g*.55, y+h*.62), (rm-g*.55, y+h*.62), (rm-g*.55, y-h*.62)], M['jaula'], 'jaula', cx, cz)); return o
def rad_salida(y):   # radio del eje de salida segun y
    return 5.2 if y > -46 else 4.8
def hexa(x, y, z, r, h, m, eje='z', n='tuerca'):
    pts = [(r*math.cos(D(60*k+30)), r*math.sin(D(60*k+30))) for k in range(6)]; o = prisma(pts, 0, h, m, .18, 2, n); o.location = (x, y, z)
    if eje == '-y': o.rotation_euler = (D(90), 0, 0)
    return o
def brida(y, M, m=None):
    """brida de salida con 4 tornillos y tuerca central, mira a la camara"""
    m = m or M['acero']; o = [rev([(12.6, y), (13, y+.4), (13, y+2.6), (12.6, y+3), (7.4, y+3), (7, y+6), (4.7, y+6), (4.7, y)], m, 'brida')]
    o.append(rev([(6.6, y+.3), (6.6, y-1.0), (6.2, y-1.3), (3.2, y-1.3), (3.2, y+.3)], M['eje'], 'brida'))
    o.append(hexa(0, y-1.2, 0, 3.9, 2.4, M['zinc'], '-y')); o.append(barra([(1.7, y-3.4), (2.0, y-3.1), (2.0, y)], M['oscuro'], 'punta'))
    for k in range(4):
        a = D(45+90*k); x, z = 10*math.cos(a), 10*math.sin(a); o.append(hexa(x, y+.05, z, 1.75, 1.5, M['zinc'], '-y')); o.append(barra([(.9, y-2.4), (1.05, y-2.2), (1.05, y)], M['oscuro'], 'punta', x, z))
    return o
FA = FI                                              # los dientes del principal apuntan al eje secundario
def fases(v): zc, zp = PARES[v][:2]; return FI+math.pi+math.pi/zc, FI
class Tren:
    """arma el tren completo. G[k] = lista de objetos que giran juntos: 'ent', 'sec', 'sal', 1, 2, 3, 5. slab[i] = rebanada en y para poder abrirlo"""
    CORTES = [70, 26.4, 4.4, -4.8, -26.6, -80]
    def __init__(s, M, colores=None):
        s.M, s.G, s.todos = M, {k: [] for k in ('ent', 'sec', 'sal', 1, 2, 3, 5)}, []; g = lambda k, *o: [s.G[k].extend(q if isinstance(q, list) else [q]) for q in o]; c = s.CORTES
        z = {}; s.par = {}
        for v, (zc, zp, y, w, lado) in PARES.items():
            fc, fp = fases(v); a = engrane(zc, y, w-.7, M['acero2'], -1, fc, CX, CZ, 5.6, n=f'sec{v}'); b = engrane(zp, y, w, M['acero'], 1, fp, 0, 0, 5.35 if v != 'e' else 4.6, n=f'pri{v}'); g('sec', a); k = 'ent' if v == 'e' else v; g(k, b)
            cara = y+lado*w/2; d = acople(cara, lado, M); r = aro(cara, lado, M); g(k, d); g('ent' if v == 'e' else k, r); s.par[v] = (a, b, d, r)
        s.collares = {}; s.cubos = {}
        for k, y in SINC.items(): h = cubo_sinc(y, M['acero2']); q = collar(y, M['acero']); g('sal', h, q); s.collares[k] = q; s.cubos[k] = h
        # ejes por tramos, uno por rebanada
        g('ent', barra([(3.4, 62), (3.8, 61.5), (3.8, 46), (4.6, 45.6), (4.6, 36.4)], M['eje'], 'eje_e')); Tt, rr = estria(3.8, .55, 14); g('ent', anillos([(Tt, r2, y2, 0, 0, 0) for r2, y2 in ((np.minimum(rr, 3.9), 60.6), (rr, 60), (rr, 48.4), (np.minimum(rr, 3.9), 47.6), (3.0, 47.6), (3.0, 60.6))], M['eje'], 'eje_estria'))
        g('ent', barra([(4.58, 36.4), (4.58, 28.6)], M['eje'], 'eje_e2'))
        s.ejes = []
        for i, (a, b) in enumerate(((26.2, c[2]), (c[2], c[3]), (c[3], c[4]), (c[4], -46))): o = barra([(5.2, a), (5.2, b)], M['eje'], 'eje_s'); s.ejes.append(o); g('sal', o)
        g('sal', barra([(4.8, -46), (4.8, -61)], M['eje'], 'eje_sf')); g('sal', brida(-64.4, M))
        for i, (a, b) in enumerate(((44, c[1]), (c[1], c[2]), (c[2], c[3]), (c[3], c[4]), (c[4], -45))):
            o = barra(([(4.6, a), (5.0, a-.5)] if i == 0 else [(5.55, a)])+([(5.0, 37), (5.55, 36.6)] if i == 0 else [])+[(5.55, b)] if i < 4 else [(5.55, a), (5.55, -36), (5.0, -36.4), (5.0, b+.5), (4.6, b)], M['eje'], 'eje_c', CX, CZ); g('sec', o)
        s.fijo = balero(41, M, 4.7, 11)+balero(-53.2, M, 4.9, 11)+balero(40.4, M, 5.1, 10.5, 5, CX, CZ)+balero(-39.8, M, 5.1, 10.5, 5, CX, CZ)
        s.todos = [o for v in s.G.values() for o in v]+s.fijo
    def rebanada(s, i):
        a, b = s.CORTES[i], s.CORTES[i+1]; bpy.context.view_layer.update(); R_ = []
        for o in s.todos:
            ys = [(o.matrix_world @ Vector(q)).y for q in o.bound_box]; m = (min(ys)+max(ys))/2
            if b < m <= a: R_.append(o)
        return R_
    def pose(s, sec, sal, vel=0, cols=None):
        """sec: angulo del secundario, sal: angulo de salida (radianes, sentido de la entrada). cols: desplazamiento de cada collar"""
        A = {'sec': -sec, 'ent': sec*36/24, 'sal': sal}; A.update({v: sec*PARES[v][0]/PARES[v][1] for v in (1, 2, 3, 5)})
        for k, L in s.G.items():
            cx, cz = (CX, CZ) if k == 'sec' else (0, 0); Mx = Matrix.Translation((cx, 0, cz)) @ Matrix.Rotation(-A[k], 4, 'Y') @ Matrix.Translation((-cx, 0, -cz))
            for o in L:
                if 'm0' not in o: o['m0'] = [q for f in o.matrix_world for q in f]
                m0 = Matrix([o['m0'][i*4:i*4+4] for i in range(4)]); o.matrix_world = Mx @ m0
        for k, q in s.collares.items(): q.matrix_world = Matrix.Translation((0, (cols or {}).get(k, 0), 0)) @ q.matrix_world
RZ = 27.5; RIEL = {'12': -6.2, '34': 0, '5': 6.2}
def horquilla(k, M, m=None, dy=0, lejos=False):
    """horquilla que abraza el collar por arriba y su buje en el riel"""
    x0, y = RIEL[k], SINC[k]+dy; n = 40; ri, ro = 13.25, 17.0; a0, a1 = D(-8), D(188)
    ext = [(ro*math.cos(t), ro*math.sin(t)) for t in np.linspace(a0, a1, n)]; inte = [(ri*math.cos(t), ri*math.sin(t)) for t in np.linspace(a1, a0, n)]
    cuello = [(x0+3.6, RZ), (x0-3.6, RZ)]; b1 = [p for p in ext if math.atan2(p[1], p[0]) < D(62) and p[0] > 0]; b2 = [p for p in ext if p not in b1 and (math.atan2(p[1], p[0]) > D(118) or p[0] < 0 and p[1] < 0)]
    pts = b1+cuello+b2+inte; o = prisma([(p[0], -p[1]) for p in pts], -1.35, 2.7, m or M['oscuro'], .3, 2, 'horq'); o.location = (0, y-1.35, 0); o.rotation_euler = (D(-90), 0, 0)
    c = rev([(4.4, y-4.2), (4.8, y-3.8), (4.8, y+3.8), (4.4, y+4.2), (2.62, y+4.2), (2.62, y-4.2)], m or M['oscuro'], 'horq', x0, RZ); t = hexa(x0, y, RZ+4.5, 1.5, 1.3, M['zinc']); return [o, c, t]
def riel(k, M, y0=-46.6, y1=34): x0 = RIEL[k]; return [barra([(2.1, y1), (2.5, y1-.5), (2.5, y0+.5), (2.1, y0)], M['eje'], 'riel', x0, RZ), rev([(2.75, -29.2), (3.9, -29.2), (3.9, -31), (2.75, -31), (2.52, -31), (2.52, -29.2)], M['zinc'], 'riel', x0, RZ), rev([(2.75, -33), (3.9, -33), (3.9, -34.8), (2.75, -34.8), (2.52, -34.8), (2.52, -33)], M['zinc'], 'riel', x0, RZ)]
YL = -32
def palanca(M, alto=44):
    """palanca, bola y perilla con el patron grabado (5 velocidades, sin reversa)"""
    o = []; z0 = RZ+9; inc = Vector((0, -.16, 1)).normalized(); p = lambda q: (0, YL+inc.y*q, z0+inc.z*q)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=28, radius=4.2); b = de_bm(bm, 'bola_p', M['zinc'], 180); b.location = p(0); o.append(b)
    o.append(tubo([p(0), p(-7.2)], 1.5, M['zinc'], 'dedo', False)); o.append(tubo([p(0), p(alto-6)], 1.55, M['eje'], 'vara', False)); c = Vector(p(alto))
    k = torno([(0, -6.2), (2.6, -6.2), (3.4, -5.6), (4.9, -3), (5.8, .2), (5.9, 1.8), (5.4, 3.4), (4.4, 4.2), (3.9, 4.35), (0, 4.5)], M['negro'], 0, 0, 0, 72, 'perilla', 'z', 60); q = inc.to_track_quat('Z', 'Y').to_euler(); k.location = c; k.rotation_euler = q; o.append(k)
    MX = Matrix.Translation(c) @ q.to_matrix().to_4x4() @ Matrix.Translation((0, 0, 4.42)) @ Matrix.Rotation(D(-38), 4, 'Z')
    def linea(a, b2, g=.26): d = Vector((b2[0]-a[0], b2[1]-a[1], 0)); r = caja(0, 0, 0, d.length+g, g, .12, M['blanco'], 0, 1, 'patron'); r.location = (0, 0, 0); r.matrix_world = MX @ Matrix.Translation(((a[0]+b2[0])/2, (a[1]+b2[1])/2, .02)) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z'); o.append(r)
    for x in (-1.7, 0): linea((x, -1.25), (x, 1.25))
    linea((1.7, 0), (1.7, 1.25)); linea((-1.7, 0), (1.7, 0)); F1 = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    for s, x, y in (('1', -1.7, 2.05), ('2', -1.7, -2.05), ('3', 0, 2.05), ('4', 0, -2.05), ('5', 1.7, 2.05)): t = texto(s, 0, 0, 0, 1.35, M['blanco'], F1); t.matrix_world = MX @ Matrix.Translation((x, y, .06)); o.append(t)
    return o
# ---------- carcasa
def seccion(extra=0):
    """contorno convexo que envuelve principal, secundario y rieles; regresa r(angulo) desde su centro"""
    P = [(26.5*math.cos(t), 26.5*math.sin(t)) for t in CIR(90)]+[(CX+23.6*math.cos(t), CZ+23.6*math.sin(t)) for t in CIR(90)]+[(-12, 37.5), (12, 37.5)]; P = np.array(P); c = np.array((-9., -3.)); th = CIR(144); d = np.stack([np.cos(th), np.sin(th)], 1)
    from scipy.spatial import ConvexHull
    H = ConvexHull(P).equations; rr = np.min(np.where((H[:, :2] @ d.T) > 1e-6, (-(H[:, 2]+H[:, :2] @ c)[:, None])/np.maximum(H[:, :2] @ d.T, 1e-6), 1e9), 0); k = np.exp(-.5*(np.arange(-6, 7)/2.2)**2); k /= k.sum(); rr = np.convolve(np.concatenate([rr[-6:], rr, rr[:6]]), k, 'valid'); return th, rr+extra, c
def carcasa(M, ventana=True):
    """dos mitades partidas en z = 0. Regresa (abajo, arriba)"""
    th, rr, c = seccion(); G = 2.0; bell = 47.0; cb = (-6., -2.); mez = lambda a, b, k: a+(b-a)*k
    def anl(r, y, cc): return (th, r, y, 0, cc[0], cc[1])
    ext = [anl(12.5, -58.4, (0, 0)), anl(13.4, -58, (0, 0)), anl(14.6, -52, (0, 0))]+[anl(rr-3.4, -50.2, c), anl(rr-.9, -49.6, c), anl(rr, -48.4, c), anl(rr, 38, c)]
    for k in (.15, .4, .7, .9, 1): e = k*k*(3-2*k); ext.append(anl(mez(rr, bell, e), 38+17*k, (mez(c[0], cb[0], e), mez(c[1], cb[1], e))))
    ext += [anl(bell, 58, cb), anl(bell+3.6, 58.4, cb), anl(bell+4, 58.8, cb), anl(bell+4, 61, cb), anl(bell+3.6, 61.4, cb)]
    inn = [anl(bell-G, 61.4, cb)]+[anl(mez(rr, bell, k*k*(3-2*k))-G, 39+16*k, (mez(c[0], cb[0], k*k*(3-2*k)), mez(c[1], cb[1], k*k*(3-2*k)))) for k in (1, .9, .7, .4, .15)]+[anl(rr-G, 38, c), anl(rr-G, -47.0, c), anl(rr-G-1.0, -47.8, c), anl(11.06, -48.0, (0, 0)), anl(11.06, -56.2, (0, 0)), anl(7.6, -56.4, (0, 0)), anl(7.6, -58.4, (0, 0))]
    hueco = lambda: anillos([(th, 1e-4, inn[0][2]+2, 0, *cb)]+[(a, b_, y+(2 if i == 0 else 0), t_, x, z) for i, (a, b_, y, t_, x, z) in enumerate(inn[:9])]+[(th, 1e-4, inn[8][2], 0, *c)], M['pintura'], 'h', 34)
    AB, AR = [], []
    def parte(o, mat_dentro=None):
        for lado, L in ((-1, AB), (1, AR)):
            q = o.copy(); q.data = o.data.copy(); PADRE[0].objects.link(q); h = caja(0, 0, 0 if lado < 0 else -200, 400, 400, 200, M['pintura'], 0, 1); bpy.context.view_layer.update(); resta(q, h); L.append(q)
        bpy.data.objects.remove(o, do_unlink=True)
    cas = anillos(ext+inn, M['pintura'], 'carcasa', 34); parte(cas)
    for y in (-34, -18, -2, 14, 30): parte(anillos([(th, rr-.6, y-1.1, 0, *c), (th, rr+1.0, y-.8, 0, *c), (th, rr+1.0, y+.8, 0, *c), (th, rr-.6, y+1.1, 0, *c)], M['pintura'], 'nervio', 34))
    # pared delantera con los asientos de balero
    pared = anillos([(th, rr-.8, 38.2, 0, *c), (th, rr-.8, 43.6, 0, *c), (th, 11.05, 43.6, 0, 0, 0), (th, 11.05, 38.2, 0, 0, 0)], M['pintura'], 'pared', 34); hc = barra([(10.55, 30), (10.55, 60)], M['pintura'], 'h', CX, CZ); resta(pared, hc); parte(pared)
    # ceja de union con tornillos
    ys = [-48.6, 38]+[38+17*k for k in (.15, .4, .7, .9)]+[57.9]; kk = [0, 0]+[k*k*(3-2*k) for k in (.15, .4, .7, .9)]+[1]; r0 = lambda s, k: None
    xr = [mez(c[0]+np.interp(D(0)+math.asin(3/44), th, rr), cb[0]+bell, k) for k in kk]; xl = [mez(c[0]-np.interp(math.pi-math.asin(3/40), th, rr), cb[0]-bell, k) for k in kk]; w = 4.6; W_ = [w]*(len(ys)-3)+[4.3, 3.9, 3.6]
    pts = [(x+q, y) for x, y, q in zip(xr, ys, W_)]+[(x-q, y) for x, y, q in list(zip(xl, ys, W_))[::-1]]
    pts[0] = (pts[0][0], -51); pts[-1] = (pts[-1][0], -51)
    for z, L in ((-2.15, AB), (.05, AR)):
        o = prisma(pts, z, 2.1, M['pintura'], .3, 2, 'ceja'); h = hueco(); bpy.context.view_layer.update(); L.append(resta(o, h, barra([(11.06, -80), (11.06, -40)], M['pintura'], 'h')))
    for y in (-42, -26, -10, 6, 22, 35):
        for x in (c[0]+np.interp(math.asin(3/44), th, rr)+2.7, c[0]-np.interp(math.pi-math.asin(3/40), th, rr)-2.7): AR.append(rev([(2.1, 2.0), (2.1, 2.5), (1.2, 2.5), (1.2, 2.0)], M['zinc'], 'rondana', 0, 0)); q = AR[-1]; q.rotation_euler = (D(90), 0, 0); q.location = (x, y, 0); AR.append(hexa(x, y, 2.4, 1.75, 1.6, M['zinc']))
    # torre de la palanca
    AR.append(torno([(9.5, 35.4), (9.5, 38), (8.4, 39), (6.6, 42.4), (6.2, 43.2), (5.3, 43.2), (5.3, 35.4), (9.5, 35.4)], M['pintura'], 0, YL, 0, 72, 'torre')); bota = torno([(6.7, 41.8), (6.9, 42.4), (6.0, 43.4), (6.3, 43.6), (5.0, 45.2), (5.3, 45.9), (3.9, 47.6), (4.1, 48.2), (2.3, 50.4), (1.4, 50.6), (1.4, 41.8), (6.7, 41.8)], M['junta'], 0, YL-.9, 0, 64, 'bota', 'z', 60); AR.append(bota)
    AR.append(texto('KAPRI', 5.6, 6, 38.35, 4.4, M['blanco'], '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', D(90)))
    if ventana:  # corte de exhibicion en la mitad de arriba, con el canto pintado de claro
        for o in [q for q in AR if q.name.startswith(('carcasa', 'nervio'))]:
            g = .2 if o.name.startswith('nervio') else 0; v = caja(-33+g, 7, 5.5-g, 60, 45+2*g, 60, M['corte'], 3.0, 5, 'v'); md = o.modifiers.new('v', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.material_mode = 'TRANSFER'; md.object = v; bpy.context.view_layer.update()
            me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; [setattr(q, 'use_smooth', True) for q in me.polygons]; me.set_sharp_from_angle(angle=D(30)); bpy.data.objects.remove(v, do_unlink=True)
    return AB, AR
# ---------- revision: que nada se atraviese
def choca(a, b):
    from mathutils.bvhtree import BVHTree; dg = bpy.context.evaluated_depsgraph_get(); T = []
    for o in (a, b): e = o.evaluated_get(dg); me = e.to_mesh(); T.append(BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons], epsilon=0)); e.to_mesh_clear()
    return len(T[0].overlap(T[1]))
