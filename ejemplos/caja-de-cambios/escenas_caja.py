# Escenas de "Learn Gearboxes". python escenas_caja.py <n> <salida> [px] [muestras] [--previa]
# Mismo formato que escenas_pi.py: sprites PNG recortados + capas.json {mm, px, capas:[{id, x, y, w, h, off, t, aparece?}]}
import sys; from caja import *
ARG = [a for a in sys.argv[1:] if not a.startswith('--')]; N = ARG[0]; OUT = ARG[1]; PX = int(ARG[2]) if len(ARG) > 2 else 2000; SPP = int(ARG[3]) if len(ARG) > 3 else 28; PREVIA = '--previa' in sys.argv
os.makedirs(OUT, exist_ok=True); CAPAS = []; SOLO = os.environ.get('SOLO')
def pr(v): v = Vector(v); return [round(v.dot(B.R), 4), round(v.dot(B.U), 4)]
def sale(id, ob, off=(0, 0, 0), t=(0, 1), proyectan=(), **k):
    if SOLO and id != SOLO: return
    ap = k.pop('aparece', None); f = f'{OUT}/{id}.png'; b = foto(f, ob, proyectan=proyectan, muestras=SPP, **k); CAPAS.append(dict(id=id, x=b[0], y=b[1], w=b[2]-b[0], h=b[3]-b[1], off=pr(off), t=t, **(dict(aparece=1) if ap else {}))); return b
def sombra(id, ob, off=(0, 0, 0), t=(0, 1)):
    if SOLO: return
    s = bpy.context.scene; b = caja_px(ob, 14); k = PX/s['mm']; b = [max(0, int(b[0]-14*k)), max(0, int(b[1]-6*k)), min(PX, int(b[2]+50*k)), min(PX, int(b[3]+44*k))]
    s.render.resolution_percentage = 34; foto(f'{OUT}/{id}.png', [bpy.data.objects['piso']], sombra=True, proyectan=ob, muestras=64, caja=b); s.render.resolution_percentage = 100
    CAPAS.append(dict(id=id, x=b[0], y=b[1], w=b[2]-b[0], h=b[3]-b[1], off=pr(off), t=t, sombra=1))
def fin(junto=None, **k):
    if junto: sale('todo_junto', junto)
    if SOLO: d = json.load(open(f'{OUT}/capas.json')); d['capas'] = [c for c in d['capas'] if c['id'] != SOLO]+CAPAS; json.dump(d, open(f'{OUT}/capas.json', 'w')); return
    json.dump(dict(mm=bpy.context.scene['mm'], px=PX, capas=CAPAS, **k), open(f'{OUT}/capas.json', 'w'))
def encuadra(C, off, aire=1.1, piso=-3):
    bpy.context.view_layer.update(); a = b = 1e9; c = d = -1e9
    for k, ob in C.items():
        for o in ob:
            for q in o.bound_box:
                for f in ((0, 0, 0), off.get(k, (0, 0, 0))): p = o.matrix_world @ Vector(q)+Vector(f); a, c = min(a, p.dot(B.R)), max(c, p.dot(B.R)); b, d = min(b, p.dot(B.U)), max(d, p.dot(B.U))
    return estudio(tuple(B.R*(a+c)/2+B.U*(b+d)/2), max(c-a, d-b)*aire, PX, piso)
def escena(C, off, T_, aire, piso, junto=()):
    """C en orden de atras hacia adelante. junto: capas que llevan version con la sombra de las demas"""
    todo = [o for q in C.values() for o in q]; encuadra(C, off, aire, piso)
    if PREVIA:
        foto(f'{OUT}/a.png', todo, muestras=SPP, caja=[0, 0, PX, PX]); [mueve(C[k], off[k]) for k in off]; foto(f'{OUT}/b.png', todo, muestras=SPP, caja=[0, 0, PX, PX]); return
    sombra('sombra', todo)
    for k, q in C.items():
        if k in junto: sale(k+'_junto', q, off.get(k, (0, 0, 0)), T_.get(k, (0, 1)), proyectan=[o for o in todo if o not in q])
        sale(k, q, off.get(k, (0, 0, 0)), T_.get(k, (0, 1)))
    fin(todo)
def ligero(rebotes=4, bisel=2):
    """para series de cuadros en movimiento: menos rebotes y menos muestras de bisel. A la vista casi no cambia y tarda la mitad"""
    c = bpy.context.scene.cycles; c.max_bounces, c.glossy_bounces, c.diffuse_bounces, c.transmission_bounces = rebotes, 3, 2, 2; c.adaptive_threshold = .05
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.node_tree else []):
            if n.type == 'BEVEL': n.samples = bisel
nueva(); M = mats_caja()
if N == '1':
    capa('x'); T = Tren(M); H = [o for k in RIEL for o in horquilla(k, M)+riel(k, M)]; P = palanca(M); AB, AR = carcasa(M)
    escena(dict(abajo=AB, tren=T.todos+H, arriba=AR, palanca=P), dict(tren=(0, 0, 46), arriba=(0, 0, 104), palanca=(0, 0, 134)), dict(palanca=(0, .72), arriba=(.06, .86), tren=(.2, 1)), 1.05, -47, ('abajo',))
if N == '2':
    camara(30, 27); capa('x'); f = D(202); x, z = CD*math.cos(f), CD*math.sin(f); W = 9
    gr = [engrane(43, 0, W, M['acero'], 1, f, 0, 0, 5.3), barra([(4.7, 13), (5.2, 12.5), (5.2, -10.5), (4.7, -11)], M['eje'], 'eje')]; ch = [engrane(17, 0, W, M['ruta'], -1, f+math.pi+math.pi/17, x, z, 3.6, n='chico'), barra([(3.1, 13), (3.6, 12.5), (3.6, -12.5), (3.1, -13)], M['eje'], 'eje', x, z)]
    C = dict(grande=gr, chico=ch); off = dict(chico=(18*math.cos(f), -6, 18*math.sin(f)))
    if PREVIA: escena(C, off, {}, 1.12, -25)
    else:
        encuadra(C, off, 1.12, -25); sombra('sombra', gr+ch); sale('grande', gr); sale('chico', ch, off['chico'], (0, 1)); ligero(); K = 10; bb = caja_px(gr+ch, 14); bpy.context.view_layer.update(); m0 = {o: o.matrix_world.copy() for o in gr+ch}
        for i in range(K):
            q = i/K
            for L, cx, cz, a in ((ch, x, z, 2*math.pi/17*q), (gr, 0, 0, -2*math.pi/43*q)):
                for o in L: o.matrix_world = Matrix.Translation((cx, 0, cz)) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation((-cx, 0, -cz)) @ m0[o]
            if not SOLO: foto(f'{OUT}/g_{i:02d}.png', gr+ch, muestras=int(os.environ.get('SG', 9)), caja=bb)
        fin(giro=bb, n=K)
if N == '3':
    capa('x'); T = Tren(M); b = T.fijo; q = len(b)//4; G = T.G
    escena(dict(entrada=G['ent']+b[:q], abajo=G['sec']+b[2*q:], salida=G['sal']+G[1]+G[2]+G[3]+G[5]+b[q:2*q]), dict(entrada=(0, 30, 6), abajo=(-22, 0, -12), salida=(0, -4, 26)), dict(salida=(0, .8), entrada=(.1, .9), abajo=(.18, 1)), 1.06, -52)
if N == '4':
    capa('x'); T = Tren(M); C = {f'r{i}': T.rebanada(i) for i in range(5)}; assert sum(map(len, C.values())) == len(T.todos)
    escena(C, {f'r{i}': (0, v, 0) for i, v in enumerate((52, 25, 0, -22, -48))}, {f'r{i}': t for i, t in enumerate(((0, .86), (.08, .94), (0, 1), (.08, .94), (0, .86)))}, 1.05, -40)
if N == '5':
    camara(36, 32); capa('x'); y = -2.4
    escena(dict(engrane=[engrane(29, 8, 6.4, M['acero2'], 1, 0, hueco=5.35), acople(4.8, -1, M)], aro=[aro(4.8, -1, M)], cubo=[cubo_sinc(y, M['acero2'])], collar=[collar(y, M['acero'])]), dict(engrane=(0, 26, 0), aro=(0, 9, 0), cubo=(0, -7, 0), collar=(0, -27, 0)), dict(collar=(0, .85), cubo=(.12, .95), aro=(.2, 1), engrane=(.05, .9)), 1.14, -16.6)
if N == '6':
    capa('x'); dy = -SINC['34']; c0 = lambda a, b, n: collar(0, M['acero'], a, b, n); eje = lambda a, b: barra([(5.2, a), (5.2, b)], M['eje'], 'eje')
    atras = [eje(26, -1.6), c0(-1.6, 4, 'c1'), cubo_sinc(0, M['acero2'], -1.6, 3)]; frente = [eje(-1.6, -26), c0(-4, -1.6, 'c2'), cubo_sinc(0, M['acero2'], -3, -1.6)]
    h = horquilla('34', M, M['ruta'], dy); bl = caja(0, -14, RZ-4.5, 10, 12, 11.5, M['ruta'], .8, 3, 'bloque'); bpy.context.view_layer.update(); resta(bl, caja(0, -14, RZ+1.2, 20, 5.2, 20, M['ruta'], .4, 2, 'r')); rl = h[1:]+[bl, barra([(2.1, 26), (2.5, 25.5), (2.5, -25.5), (2.1, -26)], M['eje'], 'riel', 0, RZ)]
    P = palanca(M, 36); mueve(P, (0, -14-YL-1.1, 1.4))
    escena(dict(atras=atras, horq=h[:1], frente=frente, riel=rl, palanca=P), dict(horq=(0, 0, 24), riel=(0, 0, 24), palanca=(0, 0, 44)), dict(palanca=(0, .8), horq=(.15, 1), riel=(.15, 1)), 1.1, -15.4)
if N in ('7', '8'):
    capa('x'); T = Tren(M); G = T.G; nom = lambda L, *p: [o for o in L if o.name.startswith(p)]
    C = dict(todo=T.todos); encuadra(C, {}, 1.06, -40); e = lambda L, m: [[o.data.materials.clear(), o.data.materials.append(m)] for o in L]
if N == '7':
    T.pose(0, 0, 1, {'12': VIAJE[1][1]}); bpy.context.view_layer.update()
    ruta = [('p1', nom(G['ent'], 'eje', 'pri', 'acople')), ('p2', nom(G['sec'], 'sece')), ('p3', nom(G['sec'], 'eje_c', 'sec1')), ('p4', nom(G[1], 'pri', 'acople')), ('p5', [T.collares['12'], T.cubos['12']]+nom(G['sal'], 'eje', 'brida'))]
    if PREVIA: foto(f'{OUT}/a.png', T.todos, muestras=SPP, caja=[0, 0, PX, PX]); [e(L, M['ruta']) for _, L in ruta]; foto(f'{OUT}/b.png', T.todos, muestras=SPP, caja=[0, 0, PX, PX])
    else:
        sombra('sombra', T.todos); sale('todo', T.todos)
        for i, (id, L) in enumerate(ruta):   # cada tramo se pinta y sale solo, tapado por lo que tiene enfrente (holdout)
            e(L, M['ruta']); resto = [o for o in T.todos if o not in L]; bb = caja_px(L, 14)
            for o in resto: o.is_holdout = True
            foto(f'{OUT}/{id}.png', T.todos, muestras=SPP, caja=bb); CAPAS.append(dict(id=id, x=bb[0], y=bb[1], w=bb[2]-bb[0], h=bb[3]-bb[1], off=[0, 0], t=[i*.19, i*.19+.22], aparece=1))
            for o in resto: o.is_holdout = False
        fin()
if N == '8':
    BEAT = 60/124; PLAN = [1, 2, 3, 4, 5, 5, 4, 3, 2, 1, 1]; W = 2*math.pi*.45/1.5; su = lambda x: max(0, min(1, x))**2*(3-2*max(0, min(1, x)))
    vel = lambda n: PLAN[max(0, min(len(PLAN)-1, n))]; dt = 1/480; tab = [(0., 0.)]; ntot = int(11.2*BEAT/dt)
    for i in range(ntot):                       # integra el giro de la salida con la relacion de cada velocidad
        t = i*dt; n = int(t/BEAT+1e-9); q = su((t-n*BEAT)/.12); w0 = (W*1.5/relacion(vel(n-1)) if n else 0); w1 = W*1.5/relacion(vel(n)); s = su(t/.18); a, b = tab[-1]; tab.append((a+W*s*dt, b+(w0+(w1-w0)*q)*(s if n == 0 else 1)*dt))
    orig = {o.name: o.data.materials[0] for o in T.todos}
    def pon(t):
        i = min(len(tab)-1, int(round(t/dt))); n = int(t/BEAT+1e-6); q = su((t-n*BEAT)/.12); v = vel(n); u = vel(n-1) if n else 0; cols = {}
        if u and u != v: cols[VIAJE[u][0]] = VIAJE[u][1]*(1-q)
        cols[VIAJE[v][0]] = VIAJE[v][1]*(q if u != v else 1)+(VIAJE[u][1]*(1-q) if u and u != v and VIAJE[u][0] == VIAJE[v][0] else 0)
        T.pose(tab[i][0], tab[i][1], v, cols); [e([o], orig[o.name]) for o in T.todos]; a = T.par['e']; L = [a[1], T.collares[VIAJE[v][0]]]+([a[0], T.par[v][0], T.par[v][1]] if v != 4 else []); e(L, M['ruta'])
    if PREVIA: pon(.3); foto(f'{OUT}/a.png', T.todos, muestras=SPP, caja=[0, 0, PX, PX]); pon(4.4*BEAT); foto(f'{OUT}/b.png', T.todos, muestras=SPP, caja=[0, 0, PX, PX])
    else:
        # h/: cuadros grandes a 60 fps mientras la escena esta en primer plano. l/: chicos a 30 fps para la miniatura del cierre
        F1 = int(3*BEAT*60)+2; FT = int(math.ceil(11*BEAT*30)); sc = bpy.context.scene; todo_ = T.todos; p1 = float(os.environ.get('P1', 56)); p2 = float(os.environ.get('P2', 28))
        if not os.path.exists(f'{OUT}/capas.json'): sombra('sombra', todo_); pon(0); sale('todo', todo_); fin(h=F1+1, l0=F1//2-1, l1=FT)
        ligero()
        for d, R_, fps, pc in (('h', range(F1+1), 60, p1), ('l', range(F1//2-1, FT+1), 30, p2)):
            os.makedirs(f'{OUT}/{d}', exist_ok=True)
            for i in R_:
                f = f'{OUT}/{d}/{i:03d}.png'
                if os.path.exists(f): continue
                pon(i/fps); sc.render.resolution_percentage = int(pc); foto(f, todo_, muestras=int(os.environ.get('SG', 9)), caja=[0, 0, PX, PX])
