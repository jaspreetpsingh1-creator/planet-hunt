"""TESS in space, imaging the sky: gold-foil bus, four cameras fanned to cover a 24x96 deg strip, two solar
wings, high-gain dish, Milky Way background and faint camera fields of view. ~3.5 s (105 frames).
Usage: blender -b -P reel/tess_scene.py -a -- OUT_PREFIX F0 F1 [PCT]    env: SAMPLES (24), BEAMS (0)"""
import math, os, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//frames/tess/f_"
F0, F1 = (int(argv[1]), int(argv[2])) if len(argv) > 2 else (1, 105)
PCT = int(argv[3]) if len(argv) > 3 else 100
BEAMS = os.environ.get("BEAMS", "0") == "1"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
rig = bpy.data.objects.new("tess", None); sc.collection.objects.link(rig)


def mat(name, base, metal=0.0, rough=0.5, bump=0.0, bscale=6.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if bump:
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bscale; n.inputs["Detail"].default_value = 10
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        L.new(n.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def add(obj, m, parent=rig):
    obj.data.materials.append(m); obj.parent = parent
    bpy.ops.object.shade_smooth() if obj.type == "MESH" and len(obj.data.polygons) > 12 else None
    return obj


GOLD = mat("mli_gold", (1.0, 0.66, 0.25), metal=1.0, rough=0.5, bump=0.22, bscale=4)
SILVER = mat("mli_silver", (0.80, 0.81, 0.83), metal=0.5, rough=0.55, bump=0.06, bscale=3)
WHITE = mat("white_paint", (0.82, 0.82, 0.80), rough=0.55)
BLACK = mat("black_anodised", (0.015, 0.015, 0.017), rough=0.35)
GREY = mat("structure", (0.35, 0.35, 0.37), metal=0.8, rough=0.4)

# ---------- bus: hexagonal prism in gold MLI, white radiator band ----------
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.72, depth=1.25, location=(0, 0, 0))
add(bpy.context.object, GOLD)
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.735, depth=0.28, location=(0, 0, -0.5))
add(bpy.context.object, WHITE)
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.74, depth=0.04, location=(0, 0, 0.64))
add(bpy.context.object, SILVER)

# ---------- camera assembly: four cameras fanned in one plane (24 deg apart) ----------
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.78)); pl = bpy.context.object
pl.scale = (0.95, 0.38, 0.2); add(pl, SILVER)
boresights = []
for i, ang in enumerate((-36, -12, 12, 36)):
    a = math.radians(ang)
    d = Vector((math.sin(a), 0, math.cos(a)))
    base = Vector((0, 0, 0.82)) + Vector((math.sin(a), 0, 0)) * 0.42
    cam_body_c = base + d * 0.22
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.125, depth=0.42, location=cam_body_c)
    o = add(bpy.context.object, WHITE); o.rotation_euler = (0, a, 0)
    hood_c = base + d * 0.6
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.13, radius2=0.19, depth=0.38, end_fill_type="NOTHING", location=hood_c)
    o = add(bpy.context.object, BLACK); o.rotation_euler = (0, a, 0)
    o.modifiers.new("thick", "SOLIDIFY").thickness = 0.008
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.12, fill_type="NGON", location=base + d * 0.44)  # lens
    o = bpy.context.object; o.rotation_euler = (0, a, 0)
    o.data.materials.append(mat(f"lens{i}", (0.02, 0.03, 0.05), metal=0.0, rough=0.05)); o.parent = rig
    boresights.append((base + d * 0.79, d, a))

# ---------- solar wings: two panels per side, cells on the sun-facing side ----------
cells = bpy.data.materials.new("cells"); cells.use_nodes = True
N, L = cells.node_tree.nodes, cells.node_tree.links; b = N["Principled BSDF"]
tc = N.new("ShaderNodeTexCoord"); br = N.new("ShaderNodeTexBrick")
br.inputs["Scale"].default_value = 9.0; br.inputs["Mortar Size"].default_value = 0.012; br.offset = 0.0
br.inputs["Color1"].default_value = (0.012, 0.02, 0.07, 1); br.inputs["Color2"].default_value = (0.02, 0.03, 0.10, 1)
br.inputs["Mortar"].default_value = (0.55, 0.56, 0.6, 1)
L.new(tc.outputs["Object"], br.inputs["Vector"]); L.new(br.outputs["Color"], b.inputs["Base Color"])
b.inputs["Metallic"].default_value = 0.4; b.inputs["Roughness"].default_value = 0.22
for side in (1, -1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.025, depth=0.6, location=(0, side * 1.0, 0.05))
    o = add(bpy.context.object, GREY); o.rotation_euler = (math.radians(90), 0, 0)
    for k in range(2):
        y = side * (1.3 + 0.82 * k + 0.4)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y, 0.05)); o = bpy.context.object
        o.scale = (1.15, 0.78, 0.025); o.rotation_euler = (math.radians(0), math.radians(-25), 0)
        o.data.materials.append(cells); o.parent = rig
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y, 0.05)); o = bpy.context.object  # frame
        o.scale = (1.19, 0.81, 0.018); o.rotation_euler = (0, math.radians(-25), 0); add(o, GREY)

# ---------- high-gain antenna on a boom below the bus ----------
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.03, depth=0.5, location=(0.35, 0, -0.85))
o = add(bpy.context.object, GREY); o.rotation_euler = (0, math.radians(30), 0)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.36, location=(0.55, 0, -1.12))
dish = bpy.context.object; dish.scale = (1, 1, 0.28); dish.rotation_euler = (0, math.radians(30), 0); add(dish, WHITE)

# ---------- faint fields of view: four thin pyramids along the boresights, fading with distance ----------
if BEAMS:
    bm = bpy.data.materials.new("beam"); bm.use_nodes = True; bm.blend_method = "BLEND"
    N, L = bm.node_tree.nodes, bm.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); tco = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tco.outputs["Generated"], sep.inputs["Vector"])
    fade = N.new("ShaderNodeMath"); fade.operation = "POWER"; fade.inputs[1].default_value = 1.6
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    L.new(sep.outputs["Z"], inv.inputs[1]); L.new(inv.outputs[0], fade.inputs[0])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.55, 0.75, 1.0, 1)
    k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 0.35
    L.new(fade.outputs[0], k.inputs[0]); L.new(k.outputs[0], em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent"); add_ = N.new("ShaderNodeAddShader")
    L.new(tr.outputs[0], add_.inputs[0]); L.new(em.outputs[0], add_.inputs[1]); L.new(add_.outputs[0], out.inputs["Surface"])
    LEN = 7.0
    for tip, d, a in boresights:
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.0, radius2=LEN * math.tan(math.radians(12)) * 1.414,
                                        depth=LEN, end_fill_type="NOTHING", location=tip + d * LEN / 2)
        o = bpy.context.object; o.rotation_euler = (0, a, math.radians(45)); o.rotation_mode = "XYZ"
        o.data.materials.append(bm); o.parent = rig
        o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False

# ---------- spacecraft motion: slow drift ----------
rig.rotation_euler = (math.radians(8), math.radians(-6), math.radians(-30)); rig.keyframe_insert("rotation_euler", frame=F0)
rig.rotation_euler = (math.radians(8), math.radians(-6), math.radians(-18)); rig.keyframe_insert("rotation_euler", frame=F1)

# ---------- lights: the Sun, plus faint blue fill ----------
for name, en, col, v in (("sun", 6.0, (1.0, 0.97, 0.92), (-1.0, -0.45, 0.7)), ("fill", 0.35, (0.6, 0.7, 1.0), (1.0, 0.6, -0.4))):
    ld = bpy.data.lights.new(name, "SUN"); ld.energy = en; ld.color = col; ld.angle = math.radians(0.53)
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo)
    lo.rotation_mode = "QUATERNION"; lo.rotation_quaternion = Vector(v).normalized().to_track_quat("Z", "Y")

# ---------- world: Milky Way band + three layers of stars ----------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
N, L = w.node_tree.nodes, w.node_tree.links; bg = N["Background"]
tco = N.new("ShaderNodeTexCoord")
mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (math.radians(62), math.radians(15), math.radians(20))
L.new(tco.outputs["Generated"], mp.inputs["Vector"])
total = None
for scale, thresh, power, gain in ((300, 0.90, 6, 14.0), (700, 0.78, 8, 6.0), (1600, 0.55, 10, 2.5)):
    v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = scale
    L.new(mp.outputs["Vector"], v.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Max"].default_value = 0.11
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
    L.new(v.outputs["Distance"], mr.inputs["Value"])
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = power
    L.new(mr.outputs["Result"], pw.inputs[0])
    sel = N.new("ShaderNodeMath"); sel.operation = "GREATER_THAN"; sel.inputs[1].default_value = thresh
    L.new(v.outputs["Color"], sel.inputs[0])
    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; L.new(pw.outputs[0], m1.inputs[0]); L.new(sel.outputs[0], m1.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = gain; L.new(m1.outputs[0], m2.inputs[0])
    if total is None:
        total = m2
    else:
        a2 = N.new("ShaderNodeMath"); a2.operation = "ADD"; L.new(total.outputs[0], a2.inputs[0]); L.new(m2.outputs[0], a2.inputs[1]); total = a2
# galactic band: brightness falls off with distance from a plane, mottled by noise, cut by dust lanes
# band plane chosen to cross the sky above the spacecraft diagonally in the camera's view
U = Vector((0.88, 0.32, 0.36)).normalized(); W = Vector((0.6, -0.5, 1.0))
NRM = U.cross(W).normalized()
dp = N.new("ShaderNodeVectorMath"); dp.operation = "DOT_PRODUCT"; dp.inputs[1].default_value = NRM
L.new(tco.outputs["Generated"], dp.inputs[0])
az = N.new("ShaderNodeMath"); az.operation = "ABSOLUTE"; L.new(dp.outputs["Value"], az.inputs[0])
band = N.new("ShaderNodeMapRange"); band.inputs["From Max"].default_value = 0.22
band.inputs["To Min"].default_value = 1.0; band.inputs["To Max"].default_value = 0.0; band.interpolation_type = "SMOOTHSTEP"
L.new(az.outputs[0], band.inputs["Value"])
cl = N.new("ShaderNodeTexNoise"); cl.inputs["Scale"].default_value = 7; cl.inputs["Detail"].default_value = 12
L.new(mp.outputs["Vector"], cl.inputs["Vector"])
dust = N.new("ShaderNodeTexNoise"); dust.inputs["Scale"].default_value = 14; dust.inputs["Detail"].default_value = 12
L.new(mp.outputs["Vector"], dust.inputs["Vector"])
dr = N.new("ShaderNodeMapRange"); dr.inputs["From Min"].default_value = 0.45; dr.inputs["From Max"].default_value = 0.62
dr.inputs["To Min"].default_value = 1.0; dr.inputs["To Max"].default_value = 0.05
L.new(dust.outputs["Fac"], dr.inputs["Value"])
fine = N.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 260; fine.inputs["Detail"].default_value = 2
L.new(mp.outputs["Vector"], fine.inputs["Vector"])
fr = N.new("ShaderNodeMapRange"); fr.inputs["From Min"].default_value = 0.30; fr.inputs["From Max"].default_value = 0.85
L.new(fine.outputs["Fac"], fr.inputs["Value"])
clc = N.new("ShaderNodeMapRange"); clc.inputs["From Min"].default_value = 0.40; clc.inputs["From Max"].default_value = 0.70
L.new(cl.outputs["Fac"], clc.inputs["Value"])
g0 = N.new("ShaderNodeMath"); g0.operation = "MULTIPLY"; L.new(clc.outputs["Result"], g0.inputs[0]); L.new(fr.outputs["Result"], g0.inputs[1])
g1 = N.new("ShaderNodeMath"); g1.operation = "MULTIPLY"; L.new(band.outputs["Result"], g1.inputs[0]); L.new(g0.outputs[0], g1.inputs[1])
g2 = N.new("ShaderNodeMath"); g2.operation = "MULTIPLY"; L.new(g1.outputs[0], g2.inputs[0]); L.new(dr.outputs["Result"], g2.inputs[1])
g3 = N.new("ShaderNodeMath"); g3.operation = "MULTIPLY"; g3.inputs[1].default_value = 0.30; L.new(g2.outputs[0], g3.inputs[0])
# more faint stars inside the band
g4 = N.new("ShaderNodeMath"); g4.operation = "MULTIPLY_ADD"; g4.inputs[2].default_value = 1.0
L.new(band.outputs["Result"], g4.inputs[0]); g4.inputs[1].default_value = 3.0
st2 = N.new("ShaderNodeMath"); st2.operation = "MULTIPLY"; L.new(total.outputs[0], st2.inputs[0]); L.new(g4.outputs[0], st2.inputs[1])
tot = N.new("ShaderNodeMath"); tot.operation = "ADD"; L.new(st2.outputs[0], tot.inputs[0]); L.new(g3.outputs[0], tot.inputs[1])
sm1 = N.new("ShaderNodeMath"); sm1.operation = "MULTIPLY"; L.new(band.outputs["Result"], sm1.inputs[0]); L.new(clc.outputs["Result"], sm1.inputs[1])
sm2 = N.new("ShaderNodeMath"); sm2.operation = "MULTIPLY"; sm2.inputs[1].default_value = 0.06; L.new(sm1.outputs[0], sm2.inputs[0])
tot2 = N.new("ShaderNodeMath"); tot2.operation = "ADD"; L.new(tot.outputs[0], tot2.inputs[0]); L.new(sm2.outputs[0], tot2.inputs[1])
L.new(tot2.outputs[0], bg.inputs["Strength"]); bg.inputs["Color"].default_value = (1.0, 0.94, 0.86, 1)
# stars do not light the spacecraft
w.light_settings.distance = 0
w.cycles_visibility.diffuse = False; w.cycles_visibility.glossy = False

# ---------- camera: slow arc and push-in ----------
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt); tgt.location = (0, 0, 0.55)
cd = bpy.data.cameras.new("cam"); cd.lens = 28; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
cam.location = (-7.0, -2.6, 1.4); cam.keyframe_insert("location", frame=F0)
cam.location = (-6.3, -2.1, 1.9); cam.keyframe_insert("location", frame=F1)
for ob in (cam, rig):
    for fc in ob.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.easing = "EASE_IN_OUT"

# ---------- render ----------
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 24)); sc.cycles.use_denoising = False
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
sc.cycles.sample_clamp_indirect = 2.0
RX, RY = map(int, os.environ.get("RES", "1080x1920").split("x"))  # e.g. RES=2000x800 for a wide still
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RX, RY, PCT
cd.shift_x = float(os.environ.get("SHIFTX", 0))  # move the subject sideways in the frame
sc.render.fps = 30; sc.frame_start, sc.frame_end = F0, F1
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
sc.render.image_settings.file_format = "PNG"; sc.render.filepath = OUT
sc.use_nodes = True
CN, CL_ = sc.node_tree.nodes, sc.node_tree.links
rl = CN["Render Layers"]; comp = CN["Composite"]
gl = CN.new("CompositorNodeGlare"); gl.glare_type = "FOG_GLOW"; gl.size = 7; gl.threshold = 1.2; gl.mix = -0.75
CL_.new(rl.outputs["Image"], gl.inputs["Image"]); CL_.new(gl.outputs["Image"], comp.inputs["Image"])
