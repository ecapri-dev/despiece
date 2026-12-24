# Piezas mecanicas por codigo: engranes helicoidales con evolvente, ejes, estrias, baleros, tuercas. Modulo 1 = 1 unidad.
import base as B
from base import *
import numpy as np
HEL, AP = math.tan(D(22)), D(20)    # angulo de helice (tangente) y angulo de presion
def mats_metal():
    """materiales listos: acero, acero2, eje, oscuro, laton, zinc, negro, jaula, pintura, ruta"""
    m = mat
    return dict(acero=m('ac', '#c3c7cd', 1, .27, var=.05, escala=.6, canto=.14), acero2=m('ac2', '#8d939c', 1, .30, var=.05, escala=.6, canto=.14), eje=m('eje', '#d9dbde', 1, .2, var=.04, escala=.5, canto=.1), oscuro=m('osc', '#4a4e57', 1, .36, var=.05, escala=.6, canto=.14),
        laton=m('lat', '#dca23a', 1, .24, var=.05, escala=.8, canto=.1), zinc=m('zin', '#d6d6d2', 1, .28, canto=.12), negro=m('neg', '#1b1c20', 0, .34, coat=.3, canto=.2), jaula=m('jau', '#b98a3a', 1, .35), pintura=m('pin', '#e9680a', 0, .42, ruido=.16, escala=2.6, coat=.30, canto=.35, var=.05), ruta=m('rut', '#ff7d10', .55, .28, coat=.45, canto=.14))
def fase_par(Z2, ang):
    """fases para que dos engranes embonen. ang: direccion del centro 1 al centro 2. Regresa (fase1, fase2)"""
    return ang, ang+math.pi+math.pi/Z2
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
    me = bpy.data.meshes.new(n); me.from_pydata(V, [], Fc); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES'); return de_bm(bm, n, m, ang)
CIR = lambda N=128: np.linspace(0, 2*math.pi, N, endpoint=False)
def rev(perfil, m, n='rev', cx=0, cz=0, N=128, ang=32):
    """solido de revolucion con hueco: perfil cerrado [(r, y)]"""
    t = CIR(N); return anillos([(t, r, y, 0, cx, cz) for r, y in perfil], m, n, ang)
def barra(perfil, m, n='barra', cx=0, cz=0, N=96):
    """solido de revolucion macizo: perfil abierto [(r, y)] de un extremo al otro"""
    return rev([(1e-6, perfil[0][1])]+perfil+[(1e-6, perfil[-1][1])], m, n, cx, cz, N)   # 1e-6: el centro se cierra en un punto, asi al usarla para hacer un hoyo no deja un hilo adentro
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
def balero(y, M, ri=5.4, ro=11, w=5.6, cx=0, cz=0):
    h = w/2; rm = (ri+ro)/2; g = (ro-ri)*.17; b = .35; o = []
    o.append(rev([(ro-b, y-h), (ro, y-h+b), (ro, y+h-b), (ro-b, y+h), (rm+g+.1, y+h), (rm+g, y+h-.2), (rm+g, y-h+.2), (rm+g+.1, y-h)], M['eje'], 'balero', cx, cz))
    o.append(rev([(rm-g-.1, y-h), (rm-g, y-h+.2), (rm-g, y+h-.2), (rm-g-.1, y+h), (ri+b, y+h), (ri, y+h-b), (ri, y-h+b), (ri+b, y-h)], M['eje'], 'balero', cx, cz)); rb = g*1.45; K = 10
    for k in range(K):
        a = 2*math.pi*k/K+.2; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=rb); q = de_bm(bm, 'bola', M['zinc'], 180); q.location = (cx+rm*math.cos(a), y, cz+rm*math.sin(a)); o.append(q)
    o.append(rev([(rm+g*.55, y-h*.62), (rm+g*.55, y+h*.62), (rm-g*.55, y+h*.62), (rm-g*.55, y-h*.62)], M['jaula'], 'jaula', cx, cz)); return o
def hexa(x, y, z, r, h, m, eje='z', n='tuerca'):
    pts = [(r*math.cos(D(60*k+30)), r*math.sin(D(60*k+30))) for k in range(6)]; o = prisma(pts, 0, h, m, .18, 2, n); o.location = (x, y, z)
    if eje == '-y': o.rotation_euler = (D(90), 0, 0)
    return o
# ---------- revision: lo que un render no te dice
def choca(a, b):
    from mathutils.bvhtree import BVHTree; dg = bpy.context.evaluated_depsgraph_get(); T = []
    for o in (a, b): e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); T.append(BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [tuple(t.vertices) for t in me.loop_triangles], all_triangles=True, epsilon=0)); e.to_mesh_clear()   # en triangulos: una cara plana con hoyos partida a la ligera da choques falsos
    return len(T[0].overlap(T[1]))
def revisa(grupos, permitidos=()):
    """grupos: {nombre: [objetos]}. Revisa que piezas de grupos distintos no se atraviesen y que cada malla sea un solido cerrado. Regresa la lista de problemas"""
    bpy.context.view_layer.update(); P = []; N = list(grupos)
    for i, a in enumerate(N):
        for b in N[i+1:]:
            if (a, b) in permitidos or (b, a) in permitidos: continue
            for o in grupos[a]:
                for q in grupos[b]:
                    c = choca(o, q)
                    if c: P.append(f'CHOQUE {a}/{o.name} con {b}/{q.name}: {c} caras')
    for a in N:
        for o in grupos[a]:
            if o.type != 'MESH': continue
            bm = bmesh.new(); bm.from_mesh(o.data); ab = sum(not e.is_manifold for e in bm.edges); bm.free()
            if ab: P.append(f'MALLA ABIERTA {a}/{o.name}: {ab} aristas')
    print('\n'.join(P) if P else 'REVISION OK: 0 choques, mallas cerradas', flush=True); return P
