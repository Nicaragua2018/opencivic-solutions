"""Blocking T6 «Quitar el velo» (cierre en loop), formas simples, 12 s.
0-3 s  la cámara está pegada a un velo con luces de ciudades (Centroamérica de noche, abstracto) y retrocede:
       el velo flota y Honey (esfera amarilla, SIN marcador) lo sostiene del borde derecho.
3-7 s  medio orbit hacia la derecha hasta un plano medio de Honey, el velo a su lado.
7-9 s  Honey jala el velo hacia la izquierda y se descubre un muro de panal (hexágonos ámbar).
9-12 s la cámara pasa junto a Honey y entra en una celda del panal: macro de hexágonos = primer cuadro de T0 (loop).
Uso: python3 t6_quitar_el_velo.py SALIDA_DIR"""
import bpy, math, sys, os, random
import numpy as np
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
FPS = 24; F = 12*FPS
VW, VH = 8.0, 5.0   # velo grande: tapa el panal hasta que se descorre
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F
sc.render.resolution_x, sc.render.resolution_y = 854, 480
def pmat(name, rgb, emit=0.0, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    return m
AMBER, AMBER_D, BG = pmat('amber',(1,.62,.05),rough=.35), pmat('amber_d',(.35,.18,.02)), pmat('bg',(.03,.03,.04))
# ---- velo con luces de ciudad (textura procedural)
W, H = 1024, 640; rng = np.random.default_rng(7)
img = np.zeros((H, W, 4), np.float32); img[..., :3] = (0.02, 0.04, 0.10); img[..., 3] = 1
def blob(cx, cy, n, spread, br):
    xs = np.clip(rng.normal(cx, spread, n).astype(int), 0, W-1); ys = np.clip(rng.normal(cy, spread*0.7, n).astype(int), 0, H-1)
    for x, y in zip(xs, ys):
        img[max(0,y-1):y+2, max(0,x-1):x+2, :3] = (1.0*br, 0.75*br, 0.3*br)
# franja diagonal tipo istmo con ciudades
for k in range(9):
    t = k/8; blob(int(120+780*t), int(470-300*t + 40*math.sin(t*9)), 160, 22, 0.8+0.4*rng.random())
for x, y in [(330, 360), (690, 250)]:                       # dos universidades, más brillantes
    img[y-6:y+7, x-6:x+7, :3] = (1.6, 1.3, 0.5)
for i in range(361):                                        # hilo dorado entre ellas
    t = i/360; x = int(330+360*t); y = int(360-110*t - 30*math.sin(t*math.pi)); img[y-1:y+2, x, :3] = (1.4, 1.0, 0.3)
im = bpy.data.images.new('velo', W, H, float_buffer=True); im.pixels.foreach_set(img[::-1].ravel())
vm = bpy.data.materials.new('velo'); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.clear()
tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = im
em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.6
tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs['Color'].default_value = (.15,.2,.35,1)
mix = nt.nodes.new('ShaderNodeMixShader'); mix.inputs['Fac'].default_value = 0.06
out = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs[0], mix.inputs[1])
nt.links.new(tr.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs['Surface'])
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=24, size=1, location=(0, 0, 1.6), rotation=(math.pi/2, 0, 0))
velo = bpy.context.object; velo.scale = (VW, VH, 1); velo.data.materials.append(vm)
bpy.ops.object.modifier_add(type='WAVE'); wv = velo.modifiers['Wave']; wv.height = 0.06; wv.width = 1.2; wv.speed = 0.03; wv.use_normal = True
# ---- muro de panal detrás
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 3.25, 2), rotation=(math.pi/2, 0, 0)); bpy.context.object.data.materials.append(BG)
r = 0.32; dx = r*math.sqrt(3)
for row in range(-6, 10):
    for col in range(-12, 13):
        x = col*dx + (dx/2 if row % 2 else 0); z = 1.6 + row*r*1.5
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r*0.94, depth=0.25, location=(x, 3.0, z), rotation=(math.pi/2, 0, 0))
        o = bpy.context.object; o.data.materials.append(AMBER)
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r*0.74, depth=0.05, location=(x, 2.86, z), rotation=(math.pi/2, 0, 0))
        bpy.context.object.data.materials.append(AMBER_D)
# ---- Honey: esfera amarilla lisa, sin marcador
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, location=(VW/2+0.15, -0.1, 1.6), segments=32, ring_count=16)
honey = bpy.context.object; honey.data.materials.append(pmat('honey', (1, .72, 0)))
# ---- cámara
target = bpy.data.objects.new('target', None); sc.collection.objects.link(target)
cd = bpy.data.cameras.new('cam'); cd.lens = 32; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
c = cam.constraints.new('TRACK_TO'); c.target = target; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
def ease(u): u = max(0, min(1, u)); return u*u*(3-2*u)
def lerp(a, b, u): return tuple(a[i]+(b[i]-a[i])*u for i in range(len(a)))
HON0, HON1 = (VW/2+0.15, -0.1, 1.6), (1.2, -0.25, 1.6)
for f in range(1, F+1):
    t = (f-1)/FPS; bob = 0.04*math.sin(t*2.4)
    hp = lerp(HON0, HON1, ease((t-7)/2)); honey.location = (hp[0], hp[1], hp[2]+bob)
    vx = -(VW+1.5)*ease((t-7)/2); velo.location = (vx, 0, 1.6); velo.rotation_euler = (math.pi/2, 0, -0.5*ease((t-7)/2))
    if t < 3:      # retroceso desde el velo
        u = ease(t/3); cp = lerp((1.0, -0.9, 1.6), (2.6, -4.6, 1.7), u); tg = lerp((1.0, 0, 1.6), (3.0, 0, 1.6), u)
    elif t < 7:    # medio orbit hacia Honey
        u = ease((t-3)/4); h = honey.location; a = math.radians(-8 + 58*u); R = 4.6 - 2.0*u
        cx = h[0]*u + 2.6*(1-u)/0.92
        cp = (cx + R*math.sin(a), -R*math.cos(a), 1.7); tg = lerp((3.0, 0, 1.6), (h[0], h[1], 1.6), u)
    elif t < 9:    # se descorre el velo, la cámara se mantiene en plano medio
        u = ease((t-7)/2); h = honey.location
        a = math.radians(50 - 25*u); cp = (h[0] + 2.6*math.sin(a), h[1] - 2.6*math.cos(a), 1.7); tg = lerp((h[0], h[1], 1.6), (0.2, 3.0, 1.6), u*0.6)
    else:          # entra al panal, pasando junto a Honey: macro de una celda
        u = ease((t-9)/3); h = honey.location
        p0 = (h[0] + 2.6*math.sin(math.radians(25)), h[1] - 2.6*math.cos(math.radians(25)), 1.7)
        mid = (h[0]+0.9, h[1]+0.6, 1.65)          # rodea a Honey por su derecha
        cp = lerp(p0, mid, min(1, u/0.45)) if u < 0.45 else lerp(mid, (0.3, 1.75, 1.6), (u-0.45)/0.55)
        tg = lerp((0.2, 3.0, 1.6), (0.3, 3.0, 1.6), u)
    cam.location = cp; target.location = tg
    for o, p in ((honey, 'location'), (velo, 'location'), (velo, 'rotation_euler'), (cam, 'location'), (target, 'location')): o.keyframe_insert(p, frame=f)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 10; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.02,.02,.03,1)
LW = None
for loc, e, col in [((3, -4, 4), 700, (1, .85, .6)), ((-3, -3, 3), 300, (.6, .7, 1)), ((0, 1.5, 4), 700, (1, .7, .3))]:
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = 4; l.color = col
    if loc[1] > 0: LW = l
    lo = bpy.data.objects.new('l', l); sc.collection.objects.link(lo); lo.location = loc
    tc = lo.constraints.new('TRACK_TO'); tc.target = target; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
for f in range(1, F+1):
    t = (f-1)/FPS; LW.energy = 40 + 900*ease((t-7)/2); LW.keyframe_insert('energy', frame=f)
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.join(OUT, 'f_')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 't6_quitar_el_velo.blend'))
if os.environ.get('TEST'):
    for fr in [int(x) for x in os.environ['TEST'].split(',')]:
        sc.frame_set(fr); sc.render.filepath = os.path.join(OUT, 'test_%03d.png' % fr); bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
