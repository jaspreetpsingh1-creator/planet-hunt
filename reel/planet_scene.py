"""Artist's impression of TIC 141423461's candidate companion: a warm (~470 K) giant, ~1.7 Jupiter radii,
lit by its 6,070 K host star. Pale water-cloud bands (warm-giant models), thin lit-side haze, slow rotation.
Usage: blender -b -P reel/planet_scene.py -a -- OUT_PREFIX F0 F1 [PCT]   (SAMPLES env var, default 24)"""
import math, os, sys
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//frames/planet/f_"
F0, F1 = (int(argv[1]), int(argv[2])) if len(argv) > 2 else (1, 150)
PCT = int(argv[3]) if len(argv) > 3 else 100

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------------- planet ----------------
bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=1.0)
pl = bpy.context.object; bpy.ops.object.shade_smooth()
pl.rotation_euler = (math.radians(12), math.radians(-8), 0)
m = bpy.data.materials.new("bands"); m.use_nodes = True
N, L = m.node_tree.nodes, m.node_tree.links
bsdf = N["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = 0.95
tc = N.new("ShaderNodeTexCoord")
turb = N.new("ShaderNodeTexNoise"); turb.inputs["Scale"].default_value = 2.2; turb.inputs["Detail"].default_value = 10
turb2 = N.new("ShaderNodeTexNoise"); turb2.inputs["Scale"].default_value = 14.0; turb2.inputs["Detail"].default_value = 6
mixv = N.new("ShaderNodeVectorMath"); mixv.operation = "MULTIPLY_ADD"
mixv.inputs[1].default_value = (0.12, 0.12, 0.06)
L.new(turb.outputs["Color"], mixv.inputs[0]); L.new(tc.outputs["Object"], mixv.inputs[2])
mixv2 = N.new("ShaderNodeVectorMath"); mixv2.operation = "MULTIPLY_ADD"
mixv2.inputs[1].default_value = (0.02, 0.02, 0.02)
L.new(turb2.outputs["Color"], mixv2.inputs[0]); L.new(mixv.outputs[0], mixv2.inputs[2])
L.new(tc.outputs["Object"], turb.inputs["Vector"]); L.new(tc.outputs["Object"], turb2.inputs["Vector"])
wave = N.new("ShaderNodeTexWave"); wave.wave_type = "BANDS"; wave.bands_direction = "Z"
wave.inputs["Scale"].default_value = 0.42; wave.inputs["Distortion"].default_value = 1.6
wave.inputs["Detail"].default_value = 2; wave.inputs["Detail Scale"].default_value = 1.2
L.new(mixv2.outputs[0], wave.inputs["Vector"])
ramp = N.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
stops = [(0.0, (0.80, 0.70, 0.55)), (0.25, (0.93, 0.88, 0.78)), (0.45, (0.70, 0.60, 0.48)),
         (0.62, (0.95, 0.92, 0.86)), (0.80, (0.74, 0.76, 0.78)), (1.0, (0.88, 0.80, 0.66))]
cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*stops[-1][1], 1)
for p, c in stops[1:-1]:
    e = cr.elements.new(p); e.color = (*c, 1)
L.new(wave.outputs["Fac"], ramp.inputs["Fac"]); L.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
pl.data.materials.append(m)
pl.keyframe_insert("rotation_euler", frame=F0)
pl.rotation_euler[2] = math.radians(28); pl.keyframe_insert("rotation_euler", frame=F1)
for fc in pl.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = "LINEAR"

# ---------------- haze: thin shell, glows only on the lit side ----------------
SUN_DIR = (0.78, -0.42, 0.46)  # direction towards the star (world)
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1.022)
hz = bpy.context.object; bpy.ops.object.shade_smooth()
h = bpy.data.materials.new("haze"); h.use_nodes = True; h.blend_method = "BLEND"
HN, HL = h.node_tree.nodes, h.node_tree.links
for n in list(HN): HN.remove(n)
out = HN.new("ShaderNodeOutputMaterial"); geo = HN.new("ShaderNodeNewGeometry")
lw = HN.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
d = HN.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = SUN_DIR
HL.new(geo.outputs["Normal"], d.inputs[0])
lit = HN.new("ShaderNodeMapRange"); lit.inputs["From Min"].default_value = -0.25; lit.inputs["From Max"].default_value = 0.6
HL.new(d.outputs["Value"], lit.inputs["Value"])
rim = HN.new("ShaderNodeMath"); rim.operation = "POWER"; rim.inputs[1].default_value = 3.5
HL.new(lw.outputs["Facing"], rim.inputs[0])
amt = HN.new("ShaderNodeMath"); amt.operation = "MULTIPLY"
front = HN.new("ShaderNodeMath"); front.operation = "SUBTRACT"; front.inputs[0].default_value = 1.0
HL.new(geo.outputs["Backfacing"], front.inputs[1])   # Cycles flips normals on the shell's inside
litf = HN.new("ShaderNodeMath"); litf.operation = "MULTIPLY"
HL.new(lit.outputs["Result"], litf.inputs[0]); HL.new(front.outputs[0], litf.inputs[1])
HL.new(rim.outputs[0], amt.inputs[0]); HL.new(litf.outputs[0], amt.inputs[1])
em = HN.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.55, 0.75, 1.0, 1)
st = HN.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = 1.6
HL.new(amt.outputs[0], st.inputs[0]); HL.new(st.outputs[0], em.inputs["Strength"])
tr = HN.new("ShaderNodeBsdfTransparent"); mix = HN.new("ShaderNodeMixShader")
HL.new(amt.outputs[0], mix.inputs["Fac"]); HL.new(tr.outputs[0], mix.inputs[1]); HL.new(em.outputs[0], mix.inputs[2])
HL.new(mix.outputs[0], out.inputs["Surface"])
hz.data.materials.append(h)
hz.visible_shadow = False

# ---------------- light from the host star (F9-G0, ~6070 K: near-white) ----------------
sun = bpy.data.lights.new("star", "SUN"); sun.energy = 5.0; sun.angle = math.radians(0.9)
sun.color = (1.0, 0.95, 0.88)
so = bpy.data.objects.new("star", sun); sc.collection.objects.link(so)
so.rotation_mode = "QUATERNION"
from mathutils import Vector
so.rotation_quaternion = Vector(SUN_DIR).to_track_quat("Z", "Y")

# ---------------- world: faint starfield ----------------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
WN, WL = w.node_tree.nodes, w.node_tree.links
bg = WN["Background"]
wc = WN.new("ShaderNodeTexCoord"); vor = WN.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 700
vor.feature = "F1"; vor.distance = "EUCLIDEAN"
WL.new(wc.outputs["Generated"], vor.inputs["Vector"])
mr = WN.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.035
mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
WL.new(vor.outputs["Distance"], mr.inputs["Value"])
thr = WN.new("ShaderNodeMath"); thr.operation = "POWER"; thr.inputs[1].default_value = 6
WL.new(mr.outputs["Result"], thr.inputs[0])
sel = WN.new("ShaderNodeMath"); sel.operation = "GREATER_THAN"; sel.inputs[1].default_value = 0.93
WL.new(vor.outputs["Color"], sel.inputs[0])
sm = WN.new("ShaderNodeMath"); sm.operation = "MULTIPLY"
WL.new(thr.outputs[0], sm.inputs[0]); WL.new(sel.outputs[0], sm.inputs[1])
WL.new(sm.outputs[0], bg.inputs["Strength"]); bg.inputs["Color"].default_value = (0.9, 0.92, 1.0, 1)

# ---------------- camera: slow push-in ----------------
cd = bpy.data.cameras.new("cam"); cd.lens = 50; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.rotation_euler = (math.radians(90), 0, 0)
cam.location = (0.0, -6.6, 0.0); cam.keyframe_insert("location", frame=F0)
cam.location = (0.0, -6.0, 0.0); cam.keyframe_insert("location", frame=F1)
if os.environ.get("CAMD"):  # fixed camera distance for stills
    cam.animation_data_clear(); cam.location = (0.0, -float(os.environ["CAMD"]), 0.0)

# ---------------- render ----------------
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 24)); sc.cycles.use_denoising = False
sc.cycles.max_bounces = 2; sc.cycles.diffuse_bounces = 1; sc.cycles.transparent_max_bounces = 4
RX, RY = map(int, os.environ.get("RES", "1080x1920").split("x"))  # e.g. RES=2000x800 for a wide still
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RX, RY, PCT
cd.shift_x = float(os.environ.get("SHIFTX", 0))  # move the subject sideways in the frame
sc.render.fps = 30; sc.frame_start, sc.frame_end = F0, F1
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
sc.render.image_settings.file_format = "PNG"; sc.render.filepath = OUT
sc.use_nodes = True
CN, CL_ = sc.node_tree.nodes, sc.node_tree.links
rl = CN["Render Layers"]; comp = CN["Composite"]
gl = CN.new("CompositorNodeGlare"); gl.glare_type = "FOG_GLOW"; gl.size = 8; gl.threshold = 0.9; gl.mix = -0.7
CL_.new(rl.outputs["Image"], gl.inputs["Image"]); CL_.new(gl.outputs["Image"], comp.inputs["Image"])
