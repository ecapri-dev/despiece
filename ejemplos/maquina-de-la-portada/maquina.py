# La maquina de la portada del Article: estructura de aluminio, tren de engranes, motor, dos brazos de robot, banda con piezas y tablero.
# python maquina.py <salida> [px] [muestras] [--revisa]   Saca maquina.png con fondo transparente. Prueba rapida: python maquina.py salida/portada 760 6
import sys, os; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(AQUI, '..', 'caja-de-cambios'), os.path.join(AQUI, '..', '..', 'blender')]
from caja import *; import base as B; from mecanica import revisa
A_ = [a for a in sys.argv[1:] if not a.startswith('--')]; OUT = os.path.abspath(A_[0]); PX = int(A_[1]) if len(A_) > 1 else 900; SPP = int(A_[2]) if len(A_) > 2 else 8; os.makedirs(OUT, exist_ok=True); nueva(); M = mats_caja(); camara(27, 40); capa('x'); cos, sen, pi = math.cos, math.sin, math.pi
M.update(alu=mat('alu', '#c9ced6', 1, .34, canto=.12), nar=mat('nar', '#ee6a0c', 0, .36, coat=.45, canto=.3), naro=mat('naro', '#c94f05', 0, .4, coat=.3, canto=.2), azul=mat('azul', '#262b45', .1, .38, coat=.35, canto=.25), crema=mat('crema', '#efe6d6', 0, .42, coat=.2, canto=.3), hule=mat('hule', '#25262b', 0, .62), rojo=mat('rojo', '#e0261a', 0, .3, coat=.5, emis='#ff2a12', fuerza=.35), verde=mat('verde', '#1fae5b', 0, .3, coat=.5, emis='#1fd66a', fuerza=.35), ambar=mat('ambar', '#ffb01f', 0, .3, coat=.5, emis='#ffa21a', fuerza=.5))
G_ = {}
def ad(g, *o):
    for q in o: G_.setdefault(g, []).extend(q if isinstance(q, (list, tuple)) else [q])
    return o[0]
def perfil(x, y, z, L, eje='z', s=10):
    h = s/2; P = [(-h+.9, -h), (-1.5, -h), (-1.5, -h+2.6), (1.5, -h+2.6), (1.5, -h), (h-.9, -h)]; pts = [(u*cos(D(a))-v*sen(D(a)), u*sen(D(a))+v*cos(D(a))) for a in (0, 90, 180, 270) for u, v in P]
    o = prisma(pts, 0, L, M['alu'], .22, 1, 'perfil'); o.location = (x, y, z); o.rotation_euler = {'z': (0, 0, 0), 'x': (0, D(90), 0), 'y': (D(-90), 0, 0)}[eje]; return o
def losa(f, h, b, m, n='losa', seg=5):
    """solido con el canto redondeado. f(d) da el contorno metido d hacia adentro, siempre con los mismos puntos"""
    A = [(b*(1-sen(q*pi/2/seg)), b*(1-cos(q*pi/2/seg))) for q in range(seg+1)]; A += [(d, h-z) for d, z in A[::-1]]; bm = bmesh.new(); R_ = [[bm.verts.new((x, y, z)) for x, y in f(d)] for d, z in A]; K = len(R_[0])
    for a, c in zip(R_, R_[1:]): [bm.faces.new((a[i], a[(i+1) % K], c[(i+1) % K], c[i])) for i in range(K)]
    bm.faces.new(R_[0][::-1]); bm.faces.new(R_[-1]); return de_bm(bm, n, m, 40)
def rec(x0, x1, y0, y1, r, N=14):
    def f(d): return [(cx+(r-d)*cos(D(a+90*i/N)), cy_+(r-d)*sen(D(a+90*i/N))) for cx, cy_, a in ((x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180), (x1-r, y0+r, 270)) for i in range(N+1)]
    return f
def cy(x, z, r, y0, y1, m, b=.5, n='cil'): return cil(x, y0, z, r, y1-y0, m, b, 64, 'y', n)
def eslabon(p0, p1, r0, r1, g, m, b=1.4):
    dx, dz = p1[0]-p0[0], p1[1]-p0[1]; d = math.hypot(dx, dz); t = math.atan2(dz, dx); f = math.acos((r0-r1)/d); N = 30
    c_ = lambda d: [(p1[0]+(r1-d)*cos(t-f+2*f*i/N), p1[1]+(r1-d)*sen(t-f+2*f*i/N)) for i in range(N+1)]+[(p0[0]+(r0-d)*cos(t+f+(2*pi-2*f)*i/N), p0[1]+(r0-d)*sen(t+f+(2*pi-2*f)*i/N)) for i in range(N+1)]
    o = losa(c_, g, b, m, 'eslabon'); o.location = (0, g/2, 0); o.rotation_euler = (D(90), 0, 0); return o
def brazo(a1, a2, L1=44, L2=42, pieza=17, mat_pieza='ruta'):
    """brazo de robot en el plano xz. a1 y a2: angulos del brazo y del antebrazo. La pinza siempre apunta hacia abajo"""
    H = (0, 25); E_ = (H[0]+L1*cos(D(a1)), H[1]+L1*sen(D(a1))); W = (E_[0]+L2*cos(D(a2)), E_[1]+L2*sen(D(a2))); O = []; k = M
    O += [cil(0, 0, 0, 14, 5, k['oscuro'], .8), cil(0, 0, 5, 11.6, 9, k['nar'], 1.4), cil(0, 0, 14, 10.4, 1.6, k['hule'], .3)]+[hexa(11.9*cos(q*pi/4+.3)*.98, 11.9*sen(q*pi/4+.3)*.98, 5, 1.25, 1.2, k['zinc']) for q in range(8)]
    O += [caja(0, s*8.6, 15, 15, 4.6, 14, k['nar'], 1.6, 3, 'horq') for s in (1, -1)]+[cy(*H, 9.2, 6.3*s if s > 0 else -11.6, 11.6 if s > 0 else 6.3*s, k['nar'], 1.2) for s in (1, -1)]+[cy(*H, 6.2, -13.2, -11.6, k['oscuro'], .4), cy(*H, 2.6, -14.2, -13.2, k['zinc'], .3)]+[cy(H[0]+7.7*cos(pi/3*q+.3), H[1]+7.7*sen(pi/3*q+.3), .95, -12.3, -11.5, k['zinc'], .25) for q in range(6)]
    O += [eslabon(H, E_, 8.4, 6.6, 12, k['nar']), eslabon([H[i]+(E_[i]-H[i])*.24 for i in (0, 1)], [H[i]+(E_[i]-H[i])*.76 for i in (0, 1)], 3.6, 2.9, 12.8, k['naro'], .5)]
    O += [cy(*E_, 7.6, -10.6, -6.4, k['oscuro'], .8), cy(*E_, 7.6, 6.4, 10.6, k['oscuro'], .8), cy(*E_, 4.4, -11.8, -10.6, k['zinc'], .4), cy(*E_, 1.9, -12.6, -11.8, k['oscuro'], .2)]+[cy(E_[0]+6.0*cos(pi/3*q+.3), E_[1]+6.0*sen(pi/3*q+.3), .75, -11.2, -10.5, k['zinc'], .2) for q in range(6)]
    f = [E_[i]+(W[i]-E_[i])*.38 for i in (0, 1)]; O += [eslabon(E_, f, 6.4, 5.6, 11, k['nar']), eslabon(f, W, 4.6, 3.9, 9, k['nar']), cy(*W, 4.9, -7.6, 7.6, k['oscuro'], .8), cy(*W, 2.6, -8.6, -7.6, k['zinc'], .3)]
    x, z = W; O += [cil(x, 0, z-10.5, 3.7, 6.5, k['nar'], .6), cil(x, 0, z-12.2, 4.8, 1.7, k['zinc'], .3), caja(x, 0, z-17.4, 15, 7, 5.2, k['oscuro'], .8, 3, 'pinza')]+[caja(x+s*5.6, 0, z-27, 2.4, 5, 10.2, k['zinc'], .5, 2, 'dedo') for s in (1, -1)]
    if pieza: O += [engrane(10, 0, 6.4, k[mat_pieza], 1, 0, x, z-26, 1.9, 3.2)]
    d = Vector((E_[0]-H[0], 0, E_[1]-H[1])).normalized(); n_ = Vector((-d.z, 0, d.x))*(1 if d.x*0-d.z < 0 else -1); a = lambda P, q, r: (P[0]+n_.x*q, r, P[1]+n_.z*q)
    O += [tubo([(9, 7.5, 8), (13.5, 9, 14), a(H, 13, 7.5), a([(H[i]+E_[i])/2 for i in (0, 1)], 11.5, 7), a(E_, 11, 6.5), (f[0], 6.6, f[1]+8.2), (W[0]-3, 5.5, W[1]+6)], 1.15, k['hule'], 'manguera')]; return O
def lleva(L, x, y, z, giro=0, q=1): bpy.context.view_layer.update(); mx = Matrix.Translation((x, y, z)) @ Matrix.Rotation(D(giro), 4, 'Z') @ Matrix.Scale(q, 4); [setattr(o, 'matrix_world', mx @ o.matrix_world) for o in L]; return L
# ---------- estructura
X0, X1, Y0, Y1, ZT = -68, 74, -36, 54, 96
for x in (X0, X1):
    for y in (Y0, Y1): ad('marco', perfil(x, y, 4, ZT-14), cil(x, y, 0, 7, 4, M['hule'], .8), caja(x, y, ZT-10.4, 13.4, 13.4, 13.4, M['nar'], 1.6, 3, 'esquina'))
    ad('marco', perfil(x, Y0+6.7, ZT-4, Y1-Y0-13.4, 'y'), perfil(x, Y0+5, 13, Y1-Y0-10, 'y'))
for y in (Y0, Y1): ad('marco', perfil(X0+6.7, y, ZT-4, X1-X0-13.4, 'x'), perfil(X0+5, y, 13, X1-X0-10, 'x'))
for x in (X0, X1):
    for y in (Y0, Y1): ad('torn', cil(x, y, ZT+3.0, 2.3, .9, M['oscuro'], .25), cil(x, y, ZT+3.7, 1.1, .3, M['negro'], .05), *([cy(x, ZT-3.7, 2.3, y-7.5, y-6.6, M['oscuro'], .25)] if y == Y0 else []), *([cil(x-7.5, y, ZT-3.7, 2.3, .9, M['oscuro'], .25, 48, 'x')] if x == X0 else []))
M['led'] = mat('led', '#ffffff', 0, .4, emis='#fff1dc', fuerza=9.0); ad('led', caja((X0+X1)/2, Y0+4.6, ZT-10.1, X1-X0-30, 3.2, 1.1, M['led'], .3, 2, 'led'))
for x, s in ((X0+5, 1), (X1-5, -1)):
    for z, t in ((18, 1), (ZT-9, -1)):
        o = prisma([(0, 0), (s*13, 0), (0, t*13)][::s*t], 0, 4, M['oscuro'], .5, 2, 'escuadra'); o.location = (x, Y0+2, z); o.rotation_euler = (D(90), 0, 0); ad('marco', o)
# ---------- placa, engranes y motor
yp = Y0+9; pl = caja((X0+X1)/2, yp+2.5, 19, X1-X0-11, 5, ZT-29, M['azul'], .8, 3, 'placa'); ad('placa', pl)
def chueca(cx, cz, ang, Zi, Zj): d = (Zi+Zj)/2; return cx+d*cos(D(ang)), cz+d*sen(D(ang))
def fase(fi, ang, Zi, Zj): t = D(ang); return t+pi-((fi-t)*Zi/2+pi/2)/(Zj/2)
yg = Y0+1.2; an = 9.6; R1 = (35, 54.5); g1 = engrane(60, yg, an, M['ruta'], 1, .02, *R1, 5.3, 10); resta(g1, *[barra([(5.4, yg-9), (5.4, yg+9)], None, 'h', R1[0]+18.4*cos(pi/3*q+.25), R1[1]+18.4*sen(pi/3*q+.25)) for q in range(6)]); ad('g1', g1)
E2 = chueca(*R1, 160, 60, 24); f2 = fase(.02, 160, 60, 24); ad('g2', engrane(24, yg, an, M['laton'], -1, f2, *E2, 4.4)); E3 = chueca(*E2, 205, 24, 36); f3 = fase(f2, 205, 24, 36); ad('g3', engrane(36, yg, an, M['acero'], 1, f3, *E3, 5.3))
E4 = chueca(*R1, 215, 60, 17); ad('g4', engrane(17, yg, an, M['acero'], -1, fase(.02, 215, 60, 17), *E4, 3.6)); E5 = chueca(*E3, 252, 36, 20); ad('g5', engrane(20, yg, an, M['ruta2'], -1, fase(f3, 252, 36, 20), *E5, 4.0))
for k, (c, r) in enumerate(((R1, 5.15), (E2, 4.25), (E3, 5.15), (E4, 3.45), (E5, 3.85))): ad('ejes', barra([(r, yp-.1), (r, yg-an/2-3), (r-.6, yg-an/2-3.6)][::-1], M['eje'], 'eje', *c), rev([(r+.1, yg-an/2-1.4), (r+2.6, yg-an/2-1.4), (r+2.6, yg-an/2-.15), (r+.1, yg-an/2-.15)], M['zinc'], 'rondana', *c), cy(*c, r+3.4, yp-1.7, yp-.05, M['zinc'], .3))
mo = [(6, 0), (15.5, 0), (16.5, 1), (16.5, 5)]; y = 6
while y < 40: mo += [(14.4, y), (14.4, y+1.3), (17.3, y+1.6), (17.3, y+2.6)]; y += 3
mo += [(16.5, 43), (16.5, 48), (13, 51), (6, 51)]; ad('motor', barra([(r, yp+5.2+y) for r, y in mo], M['oscuro'], 'motor', *E3), caja(E3[0], yp+30, E3[1]+16, 14, 18, 7, M['nar'], 1, 3, 'conexion'))
ad('placa', caja(-14, 9, ZT+1.1, 84, 62, 4, M['azul'], .8, 3, 'techo'))
for x in (X0+9.5, X1-9.5):
    for z in (24, ZT-15): ad('torn', cy(x, z, 1.9, yp-1.0, yp, M['zinc'], .3))
# ---------- brazos
ad('brazo', lleva(brazo(112, -8, 42, 44), -24, 14, ZT+5.2, -40, .98)); ad('brazo2', lleva(brazo(88, 4, 33, 47, mat_pieza='laton'), 107, -15, 0, 262, .92))
# ---------- banda
bx0, bx1, by, bz, bw = -34, 98, -74, 19, 25; rr = 6.2; o = losa(lambda d: [(bx1+(rr-d)*cos(D(q)), bz-rr+(rr-d)*sen(D(q))) for q in range(-90, 91, 6)]+[(bx0+(rr-d)*cos(D(q)), bz-rr+(rr-d)*sen(D(q))) for q in range(90, 271, 6)], bw, .5, M['hule'], 'banda'); o.location = (0, by+bw/2, 0); o.rotation_euler = (D(90), 0, 0); ad('banda', o)
for s in (1, -1): ad('banda', caja((bx0+bx1)/2, by+s*(bw/2+1.9), bz-10.4, bx1-bx0+4, 3.2, 8.6, M['nar'] if s < 0 else M['alu'], .7, 3, 'riel'), *[cy(x, bz-rr, 3.1, *sorted((by+s*(bw/2+3.6), by+s*(bw/2+5))), M['zinc'], .3) for x in (bx0, bx1)])
M['tira'] = mat('tira', '#3a3c44', 0, .6); ad('tiras', *[caja(bx0+5+i*8.2, by, bz-.05, .9, bw-1.4, .32, M['tira'], .1, 1, 'tira') for i in range(16)], *[cy(bx0+8+i*20, bz-6.1, 1.15, by-bw/2-4.2, by-bw/2-3.45, M['zinc'], .25) for i in range(7) if i not in (2, 3, 4)])
for x in (bx0+12, bx1-12):
    for s in (1, -1): ad('banda', caja(x, by+s*(bw/2+1.9), 0, 5, 3, bz-10.2, M['oscuro'], .5, 2, 'pata'), caja(x, by+s*(bw/2+1.9), 0, 9, 6, 1.6, M['oscuro'], .4, 2, 'pie'))
def plano(L, x, y, h, rz=0): bpy.context.view_layer.update(); mx = Matrix.Translation((x, y, h)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(D(90), 4, 'X'); [setattr(o, 'matrix_world', mx @ o.matrix_world) for o in L]; return L
for i, (x, Z_, m, w) in enumerate(((-22, 17, 'ruta', 7), (8, 20, 'acero', 7), (38, 17, 'laton', 7), (68, 20, 'ruta', 7))): ad('piezas', plano([engrane(Z_, 0, w, M[m], 1, 0, 0, 0, 3.4)], x, by, bz+w/2+.1, i*.7))
# ---------- tablero
def lamina_(n, tex, v, emis=0):
    me = bpy.data.meshes.new(n); me.from_pydata(v, [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='uv'); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; m = mat_img('m'+n, tex, rug=.5, coat=.0)
    if emis: nt = m.node_tree; b = nt.nodes['Principled BSDF']; im = next(q for q in nt.nodes if q.type == 'TEX_IMAGE'); [nt.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (.01, .01, .012, 1); nt.links.new(im.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emis; b.inputs['Specular IOR Level'].default_value = .08
    return pon(me, m)
tx, ty, tw = -92, -52, 38; per = [(0, 0), (24, 0), (24, 50), (15, 50), (0, 33)]; o = prisma([(u, v) for u, v in per], 0, tw, M['crema'], 1.1, 3, 'tablero'); o.matrix_world = Matrix.Translation((tx-tw/2, ty-12, 0)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); ad('tablero', o, caja(tx, ty, -.0, tw+3, 27, 3, M['oscuro'], .8, 3, 'zocalo'))
n_ = Vector((0, -17, 15)).normalized(); t_ = Vector((0, 15, 17)).normalized(); c_ = Vector((tx, ty-12+7.5, 41.5)); w2, h2 = tw/2-3.4, 9.2; ad('tablero', lamina_('tab', AQUI+'/tablero.png', [tuple(c_+Vector((sx*w2, 0, 0))+t_*sy*h2+n_*.35) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .9))
for i, m in enumerate(('verde', 'ambar', 'rojo')): ad('tablero', cil(tx-10+i*10, ty-14.6, 25, 0.1, .1, M[m], .01) if 0 else torno([(0, 0), (3.1, 0), (3.1, 1.6), (2.4, 2.3), (0, 2.5)], M[m], tx-10+i*10, ty-12, 25, 48, 'boton', 'y'))
bpy.context.view_layer.update()
for o in G_['tablero']:
    if o.name.startswith('boton'): o.rotation_euler = (D(90), 0, 0)
ad('tablero', *[caja(tx, ty-12.2, 8+i*3.6, 22, .8, 1.5, M['oscuro'], .2, 2, 'rejilla') for i in range(3)])
ad('tablero', cil(tx+9, ty+7, 50, 4.6, 1.2, M['ambar'], .3), torno([(0, 0), (1.9, 0), (1.9, 2.2), (3.7, 2.6), (3.9, 3.8), (3.0, 4.9), (0, 5.2)], M['rojo'], tx+9, ty+7, 51.2, 48, 'paro'))
F_ = next((f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf', 'C:/Windows/Fonts/arialbd.ttf') if os.path.exists(f)), '')
le = texto('KAPRI', 32, by-bw/2-3.62, bz-6.2, 5.6, M['blanco'], F_, 0, 'letrero'); le.rotation_euler = (D(90), 0, 0); ad('letrero', le)
# ---------- torreta de luces, tuberia y mangueras
for i, m in enumerate(('verde', 'ambar', 'rojo')): ad('luz_', cil(X0, Y1, ZT+15+i*7.4, 4.2, 7, M[m], .7))
ad('luz_', cil(X0, Y1, ZT+3, 1.7, 12, M['zinc'], .2), cil(X0, Y1, ZT+37.2, 4.4, 1.8, M['oscuro'], .5), cil(X0, Y1, ZT+3, 4.6, 1.6, M['oscuro'], .4))
ad('tubos', tubo([(tx+8, ty+13, 40), (tx+10, ty+24, 46), (X0-8, -8, 62), (X0-3, 2, 82), (X0+10, 8, ZT-2)], 1.5, M['nar'], 'cable1'), tubo([(tx-6, ty+13, 34), (tx-5, ty+27, 36), (X0-14, 6, 30), (X0-2, 20, 34), (X0+16, 24, 50)], 1.3, M['hule'], 'cable2'))
for x, y in ((-52, -18), (24, -18), (-52, 36), (24, 36)): ad('placa', hexa(x, y, ZT+5, 2.6, 2, M['zinc']), cil(x, y, ZT+5, 3.5, .5, M['zinc'], .1))
ad('placa', caja(11, 24, ZT+5, 22, 15, 11, M['crema'], 1.2, 3, 'caja_e'), caja(11, 16.4, ZT+8, 14, .8, 4.4, M['oscuro'], .3, 2, 'rejilla'), cil(4.5, 26, ZT+16, 2.0, 1.4, M['verde'], .4))
ad('tubos', tubo([(20, 25, ZT+12), (32, 27, ZT+17), (44, 38, ZT+12), (52, Y1-3, ZT+4)], 1.4, M['hule'], 'cable3'))
ad('sueltas', *plano([engrane(29, 0, 7, M['acero'], 1, 0, 0, 0, 5.3)], -95, 12, 3.55, .1), *plano([aro(-2.1, 1, M)], -95, -85, 1.5), *plano([engrane(17, 0, 8, M['ruta2'], 1, 0, 0, 0, 3.6)], -92, 40, 4.05, .3))
# ---------- revision, texturas y escena
maq = [o for L in G_.values() for o in L]
if '--revisa' in sys.argv: print('CHOQUES', len(revisa({k: [o for o in L if o.type == 'MESH' and o.name[:3] != 'tab'] for k, L in G_.items() if k in ('g1', 'g2', 'g3', 'g4', 'g5', 'placa', 'motor', 'brazo', 'brazo2', 'piezas', 'banda', 'marco')})))
bx = (-116, 125, -101, 82); la = losa(rec(*bx, 18), 9, 1.9, mat('base', '#e9e0d2', 0, .55), 'base'); la.location.z = -9; M['linea'] = mat('linea', '#d3c5ab', 0, .6); X_, Y_ = bx[0], bx[2]
sc = [la]+maq+[caja(X_+20+i*25.1, (bx[2]+bx[3])/2, -.02, .55, bx[3]-bx[2]-8-(28 if i in (0, 8) else 0), .06, M['linea'], 0, 1, 'linea') for i in range(9)]+[caja((bx[0]+bx[1])/2, Y_+16+i*25.2, -.02, bx[1]-bx[0]-8-(28 if i in (0, 6) else 0), .55, .06, M['linea'], 0, 1, 'linea') for i in range(7)]
def placa_v(n, tex, w, h, c, eje, emis=0):
    cx, cy_, cz = c; return lamina_(n, tex, [(cx, cy_+w/2, cz-h/2), (cx, cy_-w/2, cz-h/2), (cx, cy_-w/2, cz+h/2), (cx, cy_+w/2, cz+h/2)] if eje == 'x' else [(cx-w/2, cy_, cz-h/2), (cx+w/2, cy_, cz-h/2), (cx+w/2, cy_, cz+h/2), (cx-w/2, cy_, cz+h/2)], emis)
sx, sy, sz, sw, sh = 116, -10, 92, 108, 71; sc += [caja(sx+2.1, sy, sz-sh/2-2.4, 4, sw+4.8, sh+4.8, mat('marco', '#17181d', .2, .35), 1.6, 4, 'marco_p'), placa_v('pant', AQUI+'/pantalla.png', sw, sh, (sx-.02, sy, sz), 'x', .95)]
dx, dy, dz, dw, dh = -78, 80, 104, 60, 77; sc += [caja(dx, dy+1.6, dz-dh/2-4, dw+7, 3, dh+8, mat('tabla', '#a8653a', 0, .5), 1.2, 4, 'tabla'), placa_v('dib', AQUI+'/dibujo.png', dw, dh, (dx, dy-.02, dz), 'y'), caja(dx, dy-1.6, dz+dh/2-3.5, 23, 3.4, 8.5, M['acero'], 1.2, 4, 'clip')]
bpy.context.view_layer.update(); u = [1e9, 1e9, -1e9, -1e9]
for o in sc:
    for c in o.bound_box: p = o.matrix_world @ Vector(c); a, w = p.dot(B.R), p.dot(B.U); u = [min(u[0], a), min(u[1], w), max(u[2], a), max(u[3], w)]
estudio(tuple(B.R*(u[0]+u[2])/2+B.U*(u[1]+u[3])/2), max(u[2]-u[0], u[3]-u[1])*1.05, PX, -9); s = bpy.context.scene; bb = caja_px(sc, 10); k = PX/s['mm']; sb = [max(0, int(bb[0]-10*k)), bb[1], min(PX, int(bb[2]+40*k)), min(PX, int(bb[3]+30*k))]; print('LIMITES', [round(q) for q in u], len(sc), 'piezas')
foto(f'{OUT}/maquina.png', sc, muestras=SPP, caja=bb)
