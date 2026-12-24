# Las maquinas para practicar, en movimiento. Cada una sale como un loop de cuadros.
# python ejemplos/ocho_maquinas.py <bomba|leva|piston|cerradura|planetario|diferencial> <salida> [px] [muestras] [--previa]
# Los dos engranes estan en reductor.py y la caja de cambios en caja-de-cambios/.
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A_, os.path.join(A_, '..', 'blender')]
from capas import *
import bomba as BO
sen, cos = math.sin, math.cos
def gx(a): return Matrix.Rotation(a, 4, 'X')
def gy(a, x=0, z=0): return Matrix.Translation((x, 0, z)) @ Matrix.Rotation(-a, 4, 'Y') @ Matrix.Translation((-x, 0, -z))   # a crece contra el reloj visto de frente
def tr(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def mitad(o, y=0, lado=-1):
    """corta todo lo que queda enfrente de y, para ver por dentro"""
    bpy.context.view_layer.update(); return resta(o, caja(0, y+lado*200, -300, 600, 400, 600, None, 0, 1))
def resorte(r, g, L, n, m, x=0, y=0, z=0):
    p = [(x+r*cos(t), y+r*sen(t), z+L*t/(2*math.pi*n)) for t in np.linspace(0, 2*math.pi*n, int(14*n))]; return tubo(p, g, m, 'resorte', True, 3, 3)
# ---------- cada maquina regresa (piezas, pose, cuadros, camara, aire, piso). pose(q) da la posicion de cada grupo en el momento q (0 a 1)
def bomba(M):
    P = BO.arma(M); P = {k: P[k] for k in ('cuerpo', 'libre', 'motor')}; p = 2*math.pi/BO.Z
    return P, lambda q: dict(motor=gy(p*q, BO.XA), libre=gy(-p*q, BO.XB)), 10, (32, 30), 1.1, -24
def leva(M):
    RB, SUBE = 8, 7.5; s = lambda f: ((1+cos(f))/2)**3; ds = lambda f: -3*((1+cos(f))/2)**2*sen(f)/2; h = lambda f: RB+SUBE*s(f)              # alto del seguidor para cada angulo
    cont = [(h(f)*cos(f)-SUBE*ds(f)*sen(f), h(f)*sen(f)+SUBE*ds(f)*cos(f)) for f in CIR(76)]                                     # la rueda que da ese alto (tipo huevo)
    lv = prisma([(x, -z) for x, z in cont], 0, 9, mat('leva', '#ff7d10', .55, .30, coat=.4), .3, 2, 'leva'); lv.rotation_euler = (D(-90), 0, 0); lv.location = (0, -4.5, 0); bpy.context.view_layer.update(); resta(lv, barra([(3.1, -9), (3.1, 9)], None, 'h'), barra([(1.7, -9), (1.7, 9)], None, 'h', 8.2, 0))
    ej = barra([(2.5, 17), (3, 16.5), (3, -11.5), (2.5, -12)], M['eje'], 'eje'); pie = torno([(0, .03), (8.4, .03), (9, .6), (9, 2.4), (8.4, 3), (3.4, 3), (2.6, 3.8), (2.6, 32), (2.1, 32.6), (0, 32.6)], M['acero'], 0, 0, 0, 72, 'pie')
    gu = torno([(2.72, 25), (6, 25), (6.6, 25.6), (6.6, 32.4), (6, 33), (2.72, 33), (2.72, 25)], M['laton'], 0, 0, 0, 72, 'guia'); pl = caja(0, 13, -18, 40, 5, 58, M['pintura'], 1.6, 4, 'placa'); br = caja(0, 8.4, 26.2, 14, 6.4, 5.6, M['pintura'], .8, 3, 'brazo'); bpy.context.view_layer.update(); resta(pl, barra([(3.12, 0), (3.12, 30)], None, 'h')); resta(br, cil(0, 0, 0, 6.68, 60, None, .2, 72))
    L0 = 25-3-h(math.pi/2); re_ = resorte(4.6, .55, L0-.7, 5, M['zinc'], 0, 0, 3.6)
    def pose(q): a = -2*math.pi*q; z = h(math.pi/2-a); k = (25-3-z)/L0; return dict(leva=gy(a), pie=tr(0, 0, z), resorte=tr(0, 0, z+3.05) @ Matrix.Diagonal((1, 1, k, 1)) @ tr(0, 0, -3.05))
    return dict(placa=[pl, br, gu], leva=[lv, ej], pie=[pie], resorte=[re_]), pose, 36, (28, 32), 1.08, -18.5
def piston(M):
    R1, L = 8, 27; zp = lambda a: R1*sen(a)+math.sqrt(L*L-(R1*cos(a))**2)
    dk = barra([(10.4, 8.6), (11, 8), (11, 4), (10.4, 3.4)], M['acero2'], 'disco'); ej = barra([(3.4, 20), (3.9, 19.5), (3.9, 8)], M['eje'], 'eje'); pn = barra([(2.95, 6), (2.95, -3.2), (2.5, -3.6)], M['eje'], 'perno', R1, 0)
    bi = [rev([(3.08, -2.4), (5.2, -2.4), (5.5, -2.1), (5.5, 2.1), (5.2, 2.4), (3.08, 2.4)], M['ruta'], 'biela'), rev([(1.98, -2.4), (3.6, -2.4), (3.9, -2.1), (3.9, 2.1), (3.6, 2.4), (1.98, 2.4)], M['ruta'], 'biela', 0, L), caja(0, 0, 5.1, 4.4, 3.4, L-8.7, M['ruta'], .7, 3, 'biela')]
    pi_ = torno([(0, 7.4), (8.4, 7.4), (9, 6.8), (9, 5.6), (8.5, 5.6), (8.5, 4.7), (9, 4.7), (9, 3.6), (8.5, 3.6), (8.5, 2.7), (9, 2.7), (9, -7), (7.2, -7), (7.2, 4.4), (0, 4.4)], M['acero'], 0, 0, 0, 96, 'piston'); pp = barra([(1.9, 7.0), (1.9, -7.0)], M['eje'], 'pasador')
    ci = mitad(torno([(9.12, 11), (13, 11), (13, 13.4)]+[p for i in range(5) for p in ((13, 15+5.4*i), (16.4, 15.4+5.4*i), (16.4, 16.9+5.4*i), (13, 17.3+5.4*i))]+[(13, 45), (9.12, 45), (9.12, 11)], M['pintura'], 0, 0, 0, 96, 'cilindro'), .013); ta = mitad(torno([(0, 45.05), (15.4, 45.05), (16, 45.6), (16, 49.4), (15.4, 50), (0, 50)], M['zinc'], 0, 0, 0, 96, 'tapa'), .013)
    def pose(q): a = 2*math.pi*q+math.pi/2; z = zp(a); f = math.atan2(z-R1*sen(a), -R1*cos(a))-math.pi/2; return dict(ciguenal=gy(a), biela=tr(R1*cos(a), 0, R1*sen(a)) @ gy(f), piston=tr(0, 0, z))
    return dict(cilindro=[ci, ta], ciguenal=[dk, ej, pn], biela=bi, piston=[pi_, pp]), pose, 36, (24, 30), 1.08, -13
def cerradura(M):
    RP = 7.6; X = [-12, -6, 0, 6, 12]; FO = -3.0; K = [-1.2, 1.3, -.4, 2.0, .3]; giro = D(30)                                      # radio del cilindro, donde va cada perno y que tan alto es cada corte de la llave
    per = [(-18.5, FO+.2)]; [per.extend([(x-1.5-.0, k), (x+1.5, k)]) for x, k in zip(X, K)]; per += [(17, 2.6), (19, 2.6)]
    alto = lambda x: float(np.interp(x, [p[0] for p in per], [p[1] for p in per])) if x > per[0][0] else FO
    top = [(p[0], p[1]) for p in per]; ll = prisma([(x, -z) for x, z in [(-19.5, FO-1.2), (-19.2, FO-.2)]+top+[(19, FO-2.4), (-18, FO-2.4)]], 0, 1.8, M['laton'], .12, 1, 'llave'); ll.rotation_euler = (D(-90), 0, 0); ll.location = (0, -.9, 0)
    ca = barra([(9.6, 1.3), (10, .9), (10, -.9), (9.6, -1.3)], M['laton'], 'cabeza', 28, -1); bpy.context.view_layer.update(); resta(ca, barra([(3, -5), (3, 5)], None, 'h', 32, -1))
    cz = [mitad(caja(0, 0, -11, 36, 22, 38, M['pintura'], 1.4, 4, 'cuerpo'), .013)]; bpy.context.view_layer.update(); h = cil(-30, 0, 0, RP+.12, 60, None, .1, 128, 'x'); resta(cz[0], h); [resta(cz[0], cil(x, 0, 2, 2.15, 21, None, .1, 48)) for x in X]
    pl = mitad(cil(-18, 0, 0, RP, 36, M['acero2'], .4, 128, 'x', 'cilindro'), .013); bpy.context.view_layer.update(); resta(pl, caja(0, 0, FO-2.6, 60, 2.2, 30, None, 0, 1)); [resta(pl, cil(x, 0, FO-.2, 2.12, 20, None, .1, 48)) for x in X]
    ab = [cil(x, 0, 0, 1.95, RP-k-.24, M['laton'], .5, 48, 'z', f'p{i}') for i, (x, k) in enumerate(zip(X, K))]; ar = [cil(x, 0, RP-.0, 1.95, 6, M['acero'], .5, 48, 'z', f'c{i}') for i, x in enumerate(X)]; T = 22.6; L0 = T-RP-6; rs = [resorte(1.35, .28, L0-.3, 6, M['zinc'], x, 0, 0) for x in X]
    P = dict(cuerpo=cz, cilindro=[pl], llave=[ll, ca]); P.update({f'a{i}': [o] for i, o in enumerate(ab)}); P.update({f'b{i}': [o] for i, o in enumerate(ar)}); P.update({f'r{i}': [o] for i, o in enumerate(rs)}); su = lambda v: v*v*(3-2*v) if 0 < v < 1 else float(v >= 1)
    def pose(q):
        e = su(q/.36)*(1-su((q-.68)/.3)); dx = 33*(1-e); g = giro*su((q-.40)/.12)*(1-su((q-.55)/.12)); R_ = gx(-g); d = dict(cilindro=R_, llave=R_ @ tr(dx)); 
        for i, x in enumerate(X): z = max([FO]+[alto(x-dx+w)-(0 if abs(w) <= 1.45 else .5-math.sqrt(.25-(abs(w)-1.45)**2)) for w in np.linspace(-1.95, 1.95, 27)]); t = z+RP-K[i]; d[f'a{i}'] = R_ @ tr(0, 0, z+.02); d[f'b{i}'] = tr(0, 0, t-RP); d[f'r{i}'] = tr(0, 0, t+6.05) @ Matrix.Diagonal((1, 1, (T-t-6)/L0, 1))
        return d
    return P, pose, 44, (26, 24), 1.05, -11.5
def interior(Z, juego=.10):
    """contorno de los dientes de adentro del aro: el hueco tiene la forma de un engrane de Z dientes, un poco mas grande"""
    rp, rb, ra, rf = Z/2, Z/2*cos(AP), Z/2+1.25, Z/2-.98; inv = lambda a: math.tan(a)-a; med = math.pi/(2*Z)+juego/(2*rp); psi = lambda r: med+inv(AP)-(inv(math.acos(min(1, rb/r))) if r > rb else 0); r0 = max(rb, rf); paso = math.pi/Z
    lado = [(-paso, rf), (-psi(r0), r0)]+[(-psi(r), r) for r in np.linspace(r0, ra, 7)[1:]]; un = lado+[(0, ra)]+[(-a, r) for a, r in lado[:0:-1]]; return np.array([2*math.pi*k/Z+a for k in range(Z) for a, r in un]), np.array([r for k in range(Z) for a, r in un])
def planetario(M):
    ZS, ZP = 18, 12; ZR = ZS+2*ZP; d = (ZS+ZP)/2; W = 8; T, r = interior(ZR); T = T+math.pi/ZR; RE = ZR/2+5.4                       # el aro tiene los dientes del centro mas dos veces los del planeta
    ar = anillos([(T, r, -W/2, 0, 0, 0), (T, r, W/2, 0, 0, 0), (T, RE-.5, W/2, 0, 0, 0), (T, RE, W/2-.5, 0, 0, 0), (T, RE, -W/2+.5, 0, 0, 0), (T, RE-.5, -W/2, 0, 0, 0)], M['pintura'], 'aro', 30)
    so = [engrane(ZS, 0, W, M['laton'], 0, 0, 0, 0, 3.5), barra([(3, 12), (3.45, 11.5), (3.45, -11.5), (3, -12)], M['eje'], 'eje')]; an = [2*math.pi*k/3 for k in range(3)]; f = lambda a: a+math.pi+a*ZS/ZP-math.pi/ZP; P = dict(aro=[ar], sol=so)
    for k, a in enumerate(an): P[f'p{k}'] = [engrane(ZP, 0, W, M['acero'], 0, f(a), d*cos(a), d*sen(a), 2.4)]
    pts = [(q*cos(t), -q*sen(t)) for t in CIR(66) for q in [13.6+5.2*max(0, cos(3*t))**1.5]]; bz = prisma(pts, 0, 3, M['oscuro'], .5, 3, 'brazo'); bz.rotation_euler = (D(-90), 0, 0); bz.location = (0, W/2+.6, 0); bpy.context.view_layer.update(); resta(bz, barra([(3.6, 0), (3.6, 12)], None, 'h'))
    P['brazo'] = [bz]+[barra([(1.9, W/2+2), (2.3, W/2+1.6), (2.3, -W/2-1.2), (1.9, -W/2-1.6)], M['eje'], 'perno', d*cos(a), d*sen(a)) for a in an]; tot = 2*math.pi/3
    def pose(q): c = tot*q; s = c*(1+ZR/ZS); d_ = dict(sol=gy(s), brazo=gy(c)); d_.update({f'p{k}': gy(c) @ gy(-(s-c)*ZS/ZP, d*cos(a), d*sen(a)) for k, a in enumerate(an)}); return d_
    return P, pose, 36, (24, 26), 1.06, -27
def conico(Z, m, a, e1, k1=.60, fase=0, hueco=2.6, n='conico', juego=.22):
    """engrane conico de 45 grados. a: hacia donde apunta su eje (al centro), e1: direccion donde queda el diente cero"""
    T, r = diente(Z, juego); a, e1 = Vector(a), Vector(e1); e2 = a.cross(e1); R0 = Z/2; c = math.sqrt(.5); V, Fc, N = [], [], len(T)
    def anillo(rad, ax): V.extend([tuple(a*(ax_-R0)+(e1*cos(t)+e2*sen(t))*q) for t, q, ax_ in zip((T+fase).tolist(), np.broadcast_to(rad, (N,)).tolist(), np.broadcast_to(ax, (N,)).tolist())])
    for k in (1, k1): anillo(k*(R0+(r-R0)*c), (1-k)*R0+k*(r-R0)*c)
    q1 = (1-k1)*R0-k1*1.25*c; anillo(np.full(N, max(hueco+.8, k1*(R0-1.25*c)-1)), q1); anillo(hueco, q1); anillo(hueco, -2.6); anillo(np.full(N, R0-2.6), -2.6); K = 6
    for i in range(K):
        for j in range(N): Fc.append((i*N+j, i*N+(j+1) % N, ((i+1) % K)*N+(j+1) % N, ((i+1) % K)*N+j))
    me = bpy.data.meshes.new(n); me.from_pydata(V, [], Fc); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); return de_bm(bm, n, m, 30)
def diferencial(M):
    Z, ZC, ZN = 16, 48, 12; q2 = Matrix.Rotation(D(90), 4, 'Z')                                                                   # planetarios y satelites, corona y pinon. Se arma con el eje en Y y al final se acuesta
    ej = lambda s: barra([(2.1, s*4.2), (2.5, s*4.7), (2.5, s*37)][::1 if s > 0 else -1], M['eje'], 'eje'); iz = [conico(Z, M['ruta'], (0, 1, 0), (0, 0, 1), hueco=2.45), ej(-1)]; de_ = [conico(Z, M['acero'], (0, -1, 0), (0, 0, 1), hueco=2.45), ej(1)]
    ar = [conico(Z, M['laton'], (0, 0, -1), (0, -1, 0), fase=math.pi/Z)]; ab = [conico(Z, M['laton'], (0, 0, 1), (0, -1, 0), fase=math.pi/Z)]
    def rueda(y): return [rev([(9.6, y-3.4), (14.6, y-3.4), (15.6, y-2.4), (15.6, y+2.4), (14.6, y+3.4), (9.6, y+3.4)], M['negro'], 'llanta', N=160), rueda_(y)]
    def rueda_(y): o = barra([(9.0, y-2), (9.5, y-1.5), (9.5, y+1.5), (9.0, y+2)], M['zinc'], 'rin'); bpy.context.view_layer.update(); resta(o, *[barra([(1.7, y-5), (1.7, y+5)], None, 'h', 5.9*cos(2*math.pi*k/8), 5.9*sen(2*math.pi*k/8)) for k in range(8)]); return o
    iz += rueda(-37); de_ += rueda(37); co = engrane(ZC, 15.6, 5, M['acero2'], 0, 0, 0, 0, 4.4, 9); jl = [co]+[caja(0, .4, s*13.4-1.6, 9, 25.8, 3.2, M['oscuro'], .8, 3, 'jaula') for s in (1, -1)]+[rev([(3, -15), (8, -15), (8.6, -14.4), (8.6, -12.6), (8, -12), (3, -12)], M['oscuro'], 'jaula')]+[caja(0, -13.5, s*10-3.6, 7, 3, 7.2, M['oscuro'], .5, 2, 'jaula') for s in (1, -1)]
    jl += [cil(0, 0, -13, 2.3, 26, M['eje'], .4, 64, 'z', 'eje_s')]; dp = (ZC+ZN)/2; pi_ = [engrane(ZN, 15.6, 6, M['ruta'], 0, math.pi+math.pi/ZN, dp, 0, 3), barra([(2.5, 24), (2.95, 23.5), (2.95, 11), (2.5, 10.5)], M['eje'], 'eje', dp, 0)]; om, be = math.pi, math.pi/4; P = dict(jaula=jl, izq=iz, der=de_, sat1=ar, sat2=ab, pinon=pi_)
    bpy.context.view_layer.update(); inv = q2.inverted()
    def pose(q): w, b = om*q, be*q; Ry = lambda a: Matrix.Rotation(a, 4, 'Y'); Rz = lambda a: Matrix.Rotation(a, 4, 'Z'); return {k: q2 @ m for k, m in dict(jaula=Ry(w), izq=Ry(w+b), der=Ry(w-b), sat1=Ry(w) @ Rz(b), sat2=Ry(w) @ Rz(-b), pinon=tr(dp, 0, 0) @ Ry(-w*ZC/ZN) @ tr(-dp, 0, 0)).items()}
    return P, pose, 40, (26, 24), 1.05, -26
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; previa = '--previa' in sys.argv; n = a[0]; config(a[1], int(a[2]) if len(a) > 2 else 480, int(a[3]) if len(a) > 3 else 7, previa); nueva(); M = mats_metal(); capa('x')
    fn = globals()[n]; P, pose, K, cam, aire, piso = fn(M); camara(*cam); bpy.context.view_layer.update(); m0 = {o: o.matrix_world.copy() for L in P.values() for o in L}
    def pon_(q):
        d = pose(q)
        for k, L in P.items():
            for o in L: o.matrix_world = d.get(k, Matrix.Identity(4)) @ m0[o]
        bpy.context.view_layer.update()
    todo = [o for L in P.values() for o in L]; mal = 0
    for q in (0, .21, .47, .77): pon_(q); mal += len(revisa({k: [o for o in L if o.type == 'MESH' and o.name[:7] != 'resorte'] for k, L in P.items()}))
    print('TOTAL', n, 'problemas en 4 posiciones:', mal); lim = [1e9, 1e9, -1e9, -1e9]
    for i in range(12):
        pon_(i/12)
        for o in todo:
            for c in o.bound_box: p = o.matrix_world @ Vector(c); u, v = p.dot(B.R), p.dot(B.U); lim = [min(lim[0], u), min(lim[1], v), max(lim[2], u), max(lim[3], v)]
    pon_(0); estudio(tuple(B.R*(lim[0]+lim[2])/2+B.U*(lim[1]+lim[3])/2), max(lim[2]-lim[0], lim[3]-lim[1])*aire, C_.PX, piso); c = bpy.context.scene.cycles; c.max_bounces, c.glossy_bounces, c.diffuse_bounces = 4, 3, 2; c.adaptive_threshold = .05
    for m in bpy.data.materials:
        for d in (m.node_tree.nodes if m.node_tree else []):
            if d.type == 'BEVEL': d.samples = 2
    F_ = [0, .21, .47, .77] if previa else [i/K for i in range(K)]
    for i, q in enumerate(F_): pon_(q); foto(f'{C_.OUT}/{"p" if previa else "c"}{i:02d}.png', todo, muestras=C_.SPP, caja=[0, 0, C_.PX, C_.PX])
    if not previa: json.dump(dict(n=K, px=C_.PX), open(f'{C_.OUT}/cuadros.json', 'w'))
