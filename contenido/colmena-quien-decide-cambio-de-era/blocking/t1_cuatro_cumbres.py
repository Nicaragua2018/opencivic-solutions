"""Blocking T1 «Cuatro cumbres, un orbit» — formas simples para usar como referencia de video.
4 escenas x 6 s, medio orbit (120°) frente a Honey en cada una, cámara siempre del mismo lado,
Honey del mismo tamaño en cuadro, wipe con carpeta negra que tapa cada cambio de lugar.
Uso: python3 t1_cuatro_cumbres.py SALIDA_DIR"""
import bpy, math, sys, os
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
FPS, SEC = 24, 6; NS = 4; F = FPS*SEC*NS
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F
sc.render.resolution_x, sc.render.resolution_y = 854, 480
MAT = {}
def mat(name, rgb):
    if name not in MAT:
        m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1); m.use_nodes = True
        b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = (*rgb, 1)
        b.inputs['Roughness'].default_value = 0.7; MAT[name] = m
    return MAT[name]
def box(loc, size, col, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object
    o.scale = [s/2 for s in size]; o.data.materials.append(mat(str(col), col)); return o
def cyl(loc, r, d, col, rot=(0,0,0), v=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot); o = bpy.context.object
    o.data.materials.append(mat(str(col), col)); return o
def sph(loc, r, col):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=16); o = bpy.context.object
    o.data.materials.append(mat(str(col), col)); return o
def cone(loc, r, d, col):
    bpy.ops.mesh.primitive_cone_add(radius1=r, depth=d, location=loc); o = bpy.context.object
    o.data.materials.append(mat(str(col), col)); return o
GREY, DARK, WALL, WOOD = (.30,.30,.32), (.10,.10,.11), (.45,.45,.48), (.28,.18,.10)
SNOW, SKY, WHITE, GREEN, TRUNK = (.82,.88,.98), (.55,.75,.95), (.97,.97,.97), (.15,.5,.2), (.4,.28,.15)
HZ = 1.6  # altura de Honey
def room(ox, window):
    box((ox,0,-0.05),(14,14,0.1),DARK)
    box((ox,4.5,2),(14,0.2,4),WALL); box((ox-7,0,2),(0.2,14,4),WALL); box((ox+7,0,2),(0.2,14,4),WALL)
    w = box((ox,4.38,2.1),(8,0.05,2.6), SNOW if window=='snow' else SKY)
    if window=='snow':
        for dx,h in [(-2.8,0.9),(-1.2,1.3),(0.6,0.8),(2.4,1.1)]: cone((ox+dx,4.34,0.8+h/2),0.8,h,(.92,.94,1))
    elif window=='palm':
        for dx in [-3,-0.5,2.5]:
            cyl((ox+dx,4.3,1.6),0.08,2.4,TRUNK); sph((ox+dx,4.28,2.9),0.6,GREEN)
def chair(x,y,rotz,pushed=False):
    d = 0.5 if pushed else 0
    c,s = math.cos(rotz), math.sin(rotz)
    box((x+s*d,y-c*d,0.45),(0.5,0.5,0.9),GREY,(0,0,rotz+(0.5 if pushed else 0)))
def long_table(ox, cards=True, facedown=None):
    box((ox,0,0.72),(6,1.4,0.08),WOOD); box((ox-2.7,0,0.36),(0.1,1.2,0.72),WOOD); box((ox+2.7,0,0.36),(0.1,1.2,0.72),WOOD)
    seats = [(-2,1.2,math.pi),(0,1.2,math.pi),(2,1.2,math.pi),(-2,-1.2,0),(2,-1.2,0)]
    for i,(x,y,r) in enumerate(seats):
        chair(ox+x,y,r,pushed=(i==facedown))
        if cards: box((ox+x,y*0.45,0.81),(0.3,0.04,0.12), DARK if i==facedown else WHITE)
# ---- escena 1: Davos 2025 (nieve, dos micrófonos en extremos opuestos)
X = [0, 40, 80, 120]
room(X[0],'snow'); long_table(X[0])
for dx in (-2.6, 2.6): cyl((X[0]+dx,0,1.0),0.02,0.5,DARK); sph((X[0]+dx,0,1.27),0.06,(1,.15,.1))
# ---- escena 2: Johannesburgo 2025 (mesa redonda, luz cálida, una silla vacía con placa boca abajo)
room(X[1],'sky'); cyl((X[1],0,0.72),1.6,0.08,WOOD,v=64); cyl((X[1],0,0.36),0.2,0.72,WOOD)
for k in range(8):
    a = k*math.pi/4 + math.pi/8; x,y = 2.1*math.sin(a), 2.1*math.cos(a)
    if y < -1.2: continue  # despejar el lado de la cámara
    pushed = (k==1); chair(X[1]+x,y,-a+math.pi,pushed)
    box((X[1]+x*0.62,y*0.62,0.81),(0.3,0.04,0.12),DARK if pushed else WHITE,(0,0,-a))
# ---- escena 3: Davos 2026 (nieve, pantallas con torres y servidores)
room(X[2],'snow'); long_table(X[2])
for dx in (-5.2, 5.2):
    box((X[2]+dx,4.35,2.2),(2.6,0.05,1.5),(.08,.12,.25))
    for j in range(5): box((X[2]+dx-1+j*0.5,4.32,2.0),(0.25,0.03,0.9),(.35,.6,.95))
# ---- escena 4: Doral 2026 (palmeras, otra silla vacía en otro lugar)
room(X[3],'palm'); long_table(X[3], facedown=3)
# ---- Honey: esfera amarilla + marcador de cara azul, sin alas ni extremidades
honey = sph((0,0,HZ),0.35,(1,.72,0)); face = box((0,-0.33,HZ+0.03),(0.22,0.06,0.16),(.17,.29,.44))
face.parent = honey; face.location = (0,-0.33,0.03)
target = bpy.data.objects.new('target', None); sc.collection.objects.link(target)
cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 35; cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
tr = cam.constraints.new('TRACK_TO'); tr.target = target; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
card = box((0,0,0),(1,1,1),(0,0,0)); card.parent = cam
R, CH = 3.2, 1.75
for f in range(1, F+1):
    t = (f-1)/FPS; i = min(int(t//SEC), NS-1); u = (t - i*SEC)/SEC
    ox = X[i]
    ang = math.radians(-60 + 120*u)          # orbit hacia la izquierda, velocidad constante
    bob = 0.04*math.sin(t*2.2)
    honey.location = (ox, 0, HZ+bob); honey.keyframe_insert('location', frame=f)
    honey.rotation_euler = (0,0, ang*0.5); honey.keyframe_insert('rotation_euler', frame=f)  # mira a medias hacia la cámara
    cam.location = (ox + R*math.sin(ang), -R*math.cos(ang), CH); cam.keyframe_insert('location', frame=f)
    target.location = (ox, 0, HZ+bob*0.5); target.keyframe_insert('location', frame=f)
    # wipe: carpeta negra cruza el lente de derecha a izquierda, centrada en cada cambio (0.8 s)
    dc = min([abs(t - k*SEC) for k in range(1,NS)])
    sgn = 1 if any(0 <= k*SEC - t < 0.4 for k in range(1,NS)) else -1
    x = sgn*(dc/0.4)*0.9 if dc < 0.4 else 3
    card.location = (x, 0, -0.3); card.scale = (0.45, 0.6, 0.01); card.keyframe_insert('location', frame=f)
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        try:
            for fc in o.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
        except AttributeError: pass
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3; sc.render.use_persistent_data = True
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5,.5,.55,1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.35
sun = bpy.data.lights.new('sun','SUN'); sun.energy = 2.0; so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(50), 0, math.radians(30))
for i,ox in enumerate(X):  # luz de sala; cálida en Johannesburgo
    l = bpy.data.lights.new('a%d'%i,'AREA'); l.energy = 250; l.size = 5
    if i==1: l.color = (1,.8,.6)
    lo = bpy.data.objects.new('a%d'%i, l); sc.collection.objects.link(lo); lo.location = (ox,-1,3.8)
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.join(OUT, 'f_')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 't1_cuatro_cumbres.blend'))
bpy.ops.render.render(animation=True)
