# Base del estudio en Blender (bpy): unidades en mm, geometria, materiales, luz de producto, camara ortografica y render por capas.
import bpy, bmesh, math, json, os, time
from mathutils import Vector, Matrix
EL, PHI = math.radians(50), math.radians(38)
R = Vector((math.cos(PHI), -math.sin(PHI), 0)); F = Vector((math.sin(PHI)*math.cos(EL), math.cos(PHI)*math.cos(EL), -math.sin(EL))); U = R.cross(F)
D = math.radians
def nueva():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); PADRE[0] = None
MATS, PADRE = {}, [None]
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c) + (1,)
def mat(nombre, color='#888888', metal=0, rug=.45, ruido=0, escala=8, coat=0, trans=0, ior=1.5, sss=0, emis=None, fuerza=0, spec=.5, var=0, canto=0):
    if nombre in MATS: return MATS[nombre]
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; i = b.inputs
    i['Base Color'].default_value = srgb(color); i['Metallic'].default_value = metal; i['Roughness'].default_value = rug; i['IOR'].default_value = ior
    i['Coat Weight'].default_value = coat; i['Coat Roughness'].default_value = .12; i['Transmission Weight'].default_value = trans; i['Specular IOR Level'].default_value = spec
    i['Subsurface Weight'].default_value = sss; i['Subsurface Radius'].default_value = (1.2, .8, .6); i['Subsurface Scale'].default_value = .6
    if emis: i['Emission Color'].default_value = srgb(emis); i['Emission Strength'].default_value = fuerza
    if canto and not ruido:
        bv = nt.nodes.new('ShaderNodeBevel'); bv.samples = 6; bv.inputs['Radius'].default_value = canto; nt.links.new(bv.outputs['Normal'], i['Normal'])
    if ruido or var:
        tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = escala; n.inputs['Detail'].default_value = 4; nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
        if ruido:
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = ruido; bp.inputs['Distance'].default_value = .05; nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], i['Normal'])
            if canto: bv = nt.nodes.new('ShaderNodeBevel'); bv.samples = 6; bv.inputs['Radius'].default_value = canto; nt.links.new(bv.outputs['Normal'], bp.inputs['Normal'])
        if var:
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = max(.02, rug-var); mr.inputs['To Max'].default_value = rug+var; nt.links.new(n.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], i['Roughness'])
    MATS[nombre] = m; return m
def mat_img(nombre, col, metal=None, alto=None, rug=.35, coat=.35, fuerza=.35, dist=.04, metal_rug=.22):
    if nombre in MATS: return MATS[nombre]
    m = mat(nombre, rug=rug, coat=coat); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    def img(p, data):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.abspath(p)); n.interpolation = 'Cubic'; n.extension = 'EXTEND'
        if data: n.image.colorspace_settings.name = 'Non-Color'
        return n
    nt.links.new(img(col, 0).outputs['Color'], b.inputs['Base Color'])
    if metal:
        g = img(metal, 1); nt.links.new(g.outputs['Color'], b.inputs['Metallic']); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rug; mr.inputs['To Max'].default_value = metal_rug
        nt.links.new(g.outputs['Color'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    if alto:
        h = img(alto, 1); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = fuerza; bp.inputs['Distance'].default_value = dist; nt.links.new(h.outputs['Color'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); nt.links.new(bp.outputs['Normal'], b.inputs['Coat Normal'])
    return m
# ---------- geometria
def capa(nombre):
    c = bpy.data.collections.new(nombre); bpy.context.scene.collection.children.link(c); PADRE[0] = c; return c
def pon(me, m, ang=35):
    o = bpy.data.objects.new(me.name, me); (PADRE[0] or bpy.context.scene.collection).objects.link(o)
    if m and not me.materials: me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=D(ang)); return o
def de_bm(bm, n, m, ang=35):
    me = bpy.data.meshes.new(n); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return pon(me, m, ang)
def caja(x, y, z, sx, sy, sz, m, b=.25, seg=3, n='caja', rot=0):
    """x,y centro; z base"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if b: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(b, .49*min(sx, sy, sz)), segments=seg, profile=.5, affect='EDGES')
    o = de_bm(bm, n, m); o.location = (x, y, z+sz/2); o.rotation_euler.z = rot; return o
def torno(perfil, m, x=0, y=0, z=0, seg=64, n='torno', eje='z', ang=35):
    bm = bmesh.new(); rs = []
    for r, h in perfil: rs.append([bm.verts.new((0, 0, h))] if r < 1e-6 else [bm.verts.new((r*math.cos(2*math.pi*k/seg), r*math.sin(2*math.pi*k/seg), h)) for k in range(seg)])
    for a, b in zip(rs, rs[1:]):
        for k in range(seg):
            q = (k+1) % seg
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1: bm.faces.new((a[0], b[k], b[q]))
            elif len(b) == 1: bm.faces.new((a[k], a[q], b[0]))
            else: bm.faces.new((a[k], a[q], b[q], b[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)   # si el perfil cierra sobre si mismo, une la costura
    o = de_bm(bm, n, m, ang); o.location = (x, y, z)
    if eje == 'x': o.rotation_euler = (0, D(90), 0)
    if eje == 'y': o.rotation_euler = (D(-90), 0, 0)
    return o
def cil(x, y, z, r, h, m, b=.15, seg=64, eje='z', n='cil'):
    b = min(b, r*.45, h*.45); p = [(0, 0), (r-b, 0)] + [(r-b+b*math.sin(a), b-b*math.cos(a)) for a in (D(30), D(60), D(90))] + [(r-b+b*math.cos(a), h-b+b*math.sin(a)) for a in (0, D(30), D(60), D(90))] + [(0, h)]
    return torno(p, m, x, y, z, seg, n, eje)
def prisma(pts, z, h, m, b=.2, seg=2, n='prisma', hoyos=()):
    bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for x, y in pts]; f = bm.faces.new(vs); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, h), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
    if b: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=b, segments=seg, profile=.5, affect='EDGES')
    o = de_bm(bm, n, m); o.location.z = z; return o
def tubo(pts, r, m, n='tubo', suave=True, res=12, seg=8):
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = seg; c.resolution_u = res; c.use_fill_caps = True
    if suave:
        s = c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
        for q, p in zip(s.bezier_points, pts): q.co = p; q.handle_left_type = q.handle_right_type = 'AUTO'
    else:
        s = c.splines.new('POLY'); s.points.add(len(pts)-1)
        for q, p in zip(s.points, pts): q.co = (*p, 1)
    o = bpy.data.objects.new(n, c); (PADRE[0] or bpy.context.scene.collection).objects.link(o); c.materials.append(m); return o
def lamina(pts, ancho, grueso, m, eje='y', n='lamina', b=.04):
    """tira de metal doblada: pts en el plano (u,z) y extruida 'ancho' en el otro eje"""
    bm = bmesh.new(); L = []; N = len(pts)
    for i, (u, z) in enumerate(pts):
        a = Vector(pts[max(0, i-1)]); c = Vector(pts[min(N-1, i+1)]); t = (c-a).normalized(); k = Vector((-t.y, t.x))*grueso/2
        fila = []
        for s in (1, -1):
            for w in (-ancho/2, ancho/2):
                q = Vector((u, z))+k*s; fila.append(bm.verts.new((q.x, w, q.y) if eje == 'y' else (w, q.x, q.y)))
        L.append(fila)
    for p, q in zip(L, L[1:]):
        for a, b2 in ((0, 1), (1, 3), (3, 2), (2, 0)): bm.faces.new((p[a], p[b2], q[b2], q[a]))
    for e in (L[0], L[-1]): bm.faces.new((e[0], e[1], e[3], e[2]))
    return de_bm(bm, n, m, 50)
def resta(o, *herr):
    for h in herr:
        md = o.modifiers.new('b', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = h
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=D(30))
    for h in herr: bpy.data.objects.remove(h, do_unlink=True)
    return o
def mueve(objs, v=(0, 0, 0), rz=0, piv=(0, 0, 0)):
    M = Matrix.Translation(Vector(v)+Vector(piv)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Translation(-Vector(piv))
    bpy.context.view_layer.update()
    for o in objs: o.matrix_world = M @ o.matrix_world
def texto(s, x, y, z, tam, m, fuente, rz=0, n='texto', al='CENTER'):
    c = bpy.data.curves.new(n, 'FONT'); c.body = s; c.size = tam; c.align_x = al; c.align_y = 'CENTER'; c.extrude = .004; c.font = bpy.data.fonts.load(fuente) if os.path.exists(fuente) else c.font
    o = bpy.data.objects.new(n, c); (PADRE[0] or bpy.context.scene.collection).objects.link(o); c.materials.append(m); o.location = (x, y, z); o.rotation_euler.z = rz; return o
# ---------- estudio
def estudio(centro=(0, 0, 0), mm=120, px=2400, piso=-3.5, luz=1.0):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
    c.max_bounces = 8; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 8; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; s.render.use_persistent_data = True
    s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = px; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.filter_size = 1.2
    s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.exposure = 0
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); ra = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; nt.links.new(sp.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], ra.inputs['Fac']); nt.links.new(ra.outputs['Color'], bg.inputs['Color'])
    e = ra.color_ramp.elements; e[0].position = .0; e[0].color = (.80, .74, .71, 1); e[1].position = 1; e[1].color = (.62, .62, .66, 1); q = e.new(.5); q.color = (.50, .46, .45, 1); bg.inputs['Strength'].default_value = 1.0*luz
    C = Vector(centro); k = bpy.data.collections.new('luces'); s.collection.children.link(k)
    def panel(dir, dist, sx, sy, f, col='#ffffff'):
        me = bpy.data.meshes.new('luz'); me.from_pydata([(-sx/2, -sy/2, 0), (sx/2, -sy/2, 0), (sx/2, sy/2, 0), (-sx/2, sy/2, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('luz', me); k.objects.link(o)
        d = Vector(dir).normalized(); o.location = C+d*dist; o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False
        m = bpy.data.materials.new('luz'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); em = n.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = f*luz; em.inputs['Color'].default_value = srgb(col); ou = n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(em.outputs[0], ou.inputs[0]); me.materials.append(m)
    P = lambda r, f, z: R*r + Vector((math.sin(PHI), math.cos(PHI), 0))*f + Vector((0, 0, z))
    panel(P(-1.0, .55, 1.25), 420, 300, 240, 10.5, '#fffaf2')     # principal: arriba, atras a la izquierda
    panel(P(1.2, .2, .75), 420, 200, 360, 5.5, '#eef3ff')        # relleno frio a la derecha
    panel(P(.1, 1.3, .55), 460, 460, 130, 7, '#ffffff')         # contraluz para los metales
    panel(P(-.25, -1.2, .55), 460, 300, 130, 3.2, '#fff6ee')     # frente suave: da brillo a las caras negras
    cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = mm; cd.clip_end = 3000; co = bpy.data.objects.new('cam', cd); s.collection.objects.link(co); co.location = C-F*900; co.rotation_euler = (-F).to_track_quat('Z', 'Y').to_euler(); s.camera = co
    me = bpy.data.meshes.new('piso'); me.from_pydata([(-600, -600, 0), (600, -600, 0), (600, 600, 0), (-600, 600, 0)], [], [(0, 1, 2, 3)]); pi = bpy.data.objects.new('piso', me); s.collection.objects.link(pi); pi.location = (C.x, C.y, piso); pi.is_shadow_catcher = True
    pm = bpy.data.materials.new('piso'); pm.use_nodes = True; pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = srgb('#f3e8e3'); pm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(pm)
    s['mm'] = mm; s['centro'] = tuple(C); return pi
def en_px(p):
    s = bpy.context.scene; v = Vector(p)-Vector(s['centro']); px = s.render.resolution_x; k = px/s['mm']; return (px/2+v.dot(R)*k, px/2-v.dot(U)*k)
def caja_px(objs, mar=14):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); X, Y = [], []
    for o in objs:
        for c in o.evaluated_get(dg).bound_box: a, b = en_px(o.matrix_world @ Vector(c)); X.append(a); Y.append(b)
    px = bpy.context.scene.render.resolution_x; f = lambda v: max(0, min(px, v)); return [math.floor(f(min(X)-mar)), math.floor(f(min(Y)-mar)), math.ceil(f(max(X)+mar)), math.ceil(f(max(Y)+mar))]
def foto(ruta, objs, sombra=False, proyectan=(), muestras=96, caja=None, mar=14):
    """renderiza solo objs (recortado). 'proyectan' no salen pero si dan sombra y reflejo. sombra=True: solo la sombra en el piso"""
    s = bpy.context.scene; V = set(objs); Q = set(proyectan); piso = bpy.data.objects['piso']
    for o in s.objects:
        if o.name.startswith('luz') or o.type == 'CAMERA': continue
        if o == piso: o.hide_render = not sombra; continue
        o.hide_render = not (o in V or o in Q); o.visible_camera = o in V and not sombra
    b = caja or caja_px(objs, mar); px = s.render.resolution_x; r = s.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x = b[0]/px, b[2]/px; r.border_min_y, r.border_max_y = 1-b[3]/px, 1-b[1]/px
    s.cycles.samples = muestras; r.filepath = ruta; t = time.time(); bpy.ops.render.render(write_still=True); print(f'FOTO {os.path.basename(ruta)} {b[2]-b[0]}x{b[3]-b[1]} {time.time()-t:.0f}s', flush=True); return b
def objs(*cs): return [o for c in cs for o in (c.all_objects if hasattr(c, 'all_objects') else [c])]
