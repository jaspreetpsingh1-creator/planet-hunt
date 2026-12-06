"""One continuous shot: the planet transits its star as a black silhouette, then the camera flies in,
swings past the planet's night side (a crescent against the star) and settles on its lit, banded day side.
Same star and gas-giant materials as transit_scene.py and planet_scene.py. 12 s at 30 fps (360 frames).
Usage: blender -b -P reel/flyby_scene.py -a -- OUT_PREFIX F0 F1 [PCT]     env: SAMPLES (default 24)"""
import math, os, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//frames/flyby/f_"
F0, F1 = (int(argv[1]), int(argv[2])) if len(argv) > 2 else (1, 360)
PCT = int(argv[3]) if len(argv) > 3 else 100
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

STAR_R, PL_R, PL_Y, PL_Z = 10.0, 0.95, -20.0, -1.5   # planet/star = 0.095, close to TIC 141423461's ~0.115


def planet_x(f):  # constant speed across the disc
    return -8.9 + 0.033 * (f - 1)


# ================= star (emissive, granulation, limb darkening; visible to the camera only) =================
def star_material():
    m = bpy.data.materials.new("star"); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    for n in list(N):
        if n.type != "OUTPUT_MATERIAL": N.remove(n)
    out = N["Material Output"]; tc = N.new("ShaderNodeTexCoord")
    vor = N.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = 90.0
    noi = N.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 6.0; noi.inputs["Detail"].default_value = 8.0
    for v in (vor, noi): L.new(tc.outputs["Object"], v.inputs["Vector"])
    gran = N.new("ShaderNodeMapRange"); gran.interpolation_type = "SMOOTHERSTEP"
    gran.inputs["From Max"].default_value = 0.22; gran.inputs["To Min"].default_value = 0.62
    L.new(vor.outputs["Distance"], gran.inputs["Value"])
    big = N.new("ShaderNodeMapRange"); big.inputs["To Min"].default_value = 0.85; big.inputs["To Max"].default_value = 1.1
    L.new(noi.outputs["Fac"], big.inputs["Value"])
    g = N.new("ShaderNodeMath"); g.operation = "MULTIPLY"; L.new(gran.outputs["Result"], g.inputs[0]); L.new(big.outputs["Result"], g.inputs[1])
    geo = N.new("ShaderNodeNewGeometry")
    mu = N.new("ShaderNodeVectorMath"); mu.operation = "DOT_PRODUCT"
    L.new(geo.outputs["Normal"], mu.inputs[0]); L.new(geo.outputs["Incoming"], mu.inputs[1])
    x = N.new("ShaderNodeMath"); x.operation = "SUBTRACT"; x.inputs[0].default_value = 1.0; L.new(mu.outputs["Value"], x.inputs[1])
    x2 = N.new("ShaderNodeMath"); x2.operation = "POWER"; x2.inputs[1].default_value = 2.0; L.new(x.outputs[0], x2.inputs[0])
    t1 = N.new("ShaderNodeMath"); t1.operation = "MULTIPLY"; t1.inputs[1].default_value = 0.60; L.new(x.outputs[0], t1.inputs[0])
    t2 = N.new("ShaderNodeMath"); t2.operation = "MULTIPLY"; t2.inputs[1].default_value = 0.25; L.new(x2.outputs[0], t2.inputs[0])
    ld = N.new("ShaderNodeMath"); ld.operation = "SUBTRACT"; ld.inputs[0].default_value = 1.0; L.new(t1.outputs[0], ld.inputs[1])
    ld2 = N.new("ShaderNodeMath"); ld2.operation = "SUBTRACT"; L.new(ld.outputs[0], ld2.inputs[0]); L.new(t2.outputs[0], ld2.inputs[1])
    inten = N.new("ShaderNodeMath"); inten.operation = "MULTIPLY"; L.new(g.outputs[0], inten.inputs[0]); L.new(ld2.outputs[0], inten.inputs[1])
    bb = N.new("ShaderNodeBlackbody"); bb.inputs["Temperature"].default_value = 4700
    bbl = N.new("ShaderNodeBlackbody"); bbl.inputs["Temperature"].default_value = 3000
    cmix = N.new("ShaderNodeMix"); cmix.data_type = "RGBA"
    L.new(x.outputs[0], cmix.inputs["Factor"]); L.new(bb.outputs[0], cmix.inputs["A"]); L.new(bbl.outputs[0], cmix.inputs["B"])
    em = N.new("ShaderNodeEmission"); L.new(cmix.outputs["Result"], em.inputs["Color"])
    st = N.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = 2.6
    L.new(inten.outputs[0], st.inputs[0]); L.new(st.outputs[0], em.inputs["Strength"]); L.new(em.outputs[0], out.inputs["Surface"])
    return m


bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=192, ring_count=96)
star = bpy.context.object; bpy.ops.object.shade_smooth(); star.scale = (STAR_R,) * 3
star.data.materials.append(star_material())
star.visible_diffuse = star.visible_glossy = star.visible_shadow = star.visible_transmission = False  # lit by the lamp instead
star.rotation_euler = (0, 0, 0); star.keyframe_insert("rotation_euler", frame=F0)
star.rotation_euler = (0, 0, math.radians(6)); star.keyframe_insert("rotation_euler", frame=F1)

# ================= planet: warm giant with pale bands + thin lit-side haze =================
bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=1.0)
pl = bpy.context.object; bpy.ops.object.shade_smooth(); pl.scale = (PL_R,) * 3
m = bpy.data.materials.new("bands"); m.use_nodes = True
N, L = m.node_tree.nodes, m.node_tree.links
bsdf = N["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = 0.95
tc = N.new("ShaderNodeTexCoord")
turb = N.new("ShaderNodeTexNoise"); turb.inputs["Scale"].default_value = 2.2; turb.inputs["Detail"].default_value = 10
turb2 = N.new("ShaderNodeTexNoise"); turb2.inputs["Scale"].default_value = 14.0; turb2.inputs["Detail"].default_value = 6
mixv = N.new("ShaderNodeVectorMath"); mixv.operation = "MULTIPLY_ADD"; mixv.inputs[1].default_value = (0.12, 0.12, 0.06)
L.new(turb.outputs["Color"], mixv.inputs[0]); L.new(tc.outputs["Object"], mixv.inputs[2])
mixv2 = N.new("ShaderNodeVectorMath"); mixv2.operation = "MULTIPLY_ADD"; mixv2.inputs[1].default_value = (0.02, 0.02, 0.02)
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
# orbit motion (straight line across the disc) and spin
pl.location = (planet_x(F0), PL_Y, PL_Z); pl.keyframe_insert("location", frame=F0)
pl.location = (planet_x(F1), PL_Y, PL_Z); pl.keyframe_insert("location", frame=F1)
pl.rotation_euler = (math.radians(12), math.radians(-8), 0); pl.keyframe_insert("rotation_euler", frame=F0)
pl.rotation_euler[2] = math.radians(70); pl.keyframe_insert("rotation_euler", frame=F1)
for fc in pl.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = "LINEAR"

SUN_DIR = Vector((0.0, 1.0, 0.07)).normalized()   # from the planet towards the star (nearly constant over the shot)
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1.022)
hz = bpy.context.object; bpy.ops.object.shade_smooth(); hz.parent = pl
h = bpy.data.materials.new("haze"); h.use_nodes = True
HN, HL = h.node_tree.nodes, h.node_tree.links
for n in list(HN): HN.remove(n)
out = HN.new("ShaderNodeOutputMaterial"); geo = HN.new("ShaderNodeNewGeometry")
lw = HN.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
d = HN.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = SUN_DIR
HL.new(geo.outputs["Normal"], d.inputs[0])
lit = HN.new("ShaderNodeMapRange"); lit.inputs["From Min"].default_value = -0.15; lit.inputs["From Max"].default_value = 0.6
HL.new(d.outputs["Value"], lit.inputs["Value"])
rim = HN.new("ShaderNodeMath"); rim.operation = "POWER"; rim.inputs[1].default_value = 3.5; HL.new(lw.outputs["Facing"], rim.inputs[0])
front = HN.new("ShaderNodeMath"); front.operation = "SUBTRACT"; front.inputs[0].default_value = 1.0
HL.new(geo.outputs["Backfacing"], front.inputs[1])
litf = HN.new("ShaderNodeMath"); litf.operation = "MULTIPLY"; HL.new(lit.outputs["Result"], litf.inputs[0]); HL.new(front.outputs[0], litf.inputs[1])
amt = HN.new("ShaderNodeMath"); amt.operation = "MULTIPLY"; HL.new(rim.outputs[0], amt.inputs[0]); HL.new(litf.outputs[0], amt.inputs[1])
em = HN.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.55, 0.75, 1.0, 1)
st = HN.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = 1.6
HL.new(amt.outputs[0], st.inputs[0]); HL.new(st.outputs[0], em.inputs["Strength"])
tr = HN.new("ShaderNodeBsdfTransparent"); mix = HN.new("ShaderNodeMixShader")
HL.new(amt.outputs[0], mix.inputs["Fac"]); HL.new(tr.outputs[0], mix.inputs[1]); HL.new(em.outputs[0], mix.inputs[2])
HL.new(mix.outputs[0], out.inputs["Surface"]); hz.data.materials.append(h); hz.visible_shadow = False

# ================= starlight: a sun lamp that always points from the star at the planet =================
ld = bpy.data.lights.new("starlight", "SUN"); ld.energy = 5.0; ld.angle = math.radians(20); ld.color = (1.0, 0.93, 0.84)
lamp = bpy.data.objects.new("starlight", ld); sc.collection.objects.link(lamp)
c = lamp.constraints.new("DAMPED_TRACK"); c.target = pl; c.track_axis = "TRACK_NEGATIVE_Z"

# ================= world: faint stars =================
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
WN, WL = w.node_tree.nodes, w.node_tree.links; bg = WN["Background"]
wc = WN.new("ShaderNodeTexCoord"); vor = WN.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 500
WL.new(wc.outputs["Generated"], vor.inputs["Vector"])
mr = WN.new("ShaderNodeMapRange"); mr.inputs["From Max"].default_value = 0.06
mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0; WL.new(vor.outputs["Distance"], mr.inputs["Value"])
pw = WN.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 6; WL.new(mr.outputs["Result"], pw.inputs[0])
sel = WN.new("ShaderNodeMath"); sel.operation = "GREATER_THAN"; sel.inputs[1].default_value = 0.85; WL.new(vor.outputs["Color"], sel.inputs[0])
sm = WN.new("ShaderNodeMath"); sm.operation = "MULTIPLY"; WL.new(pw.outputs[0], sm.inputs[0]); WL.new(sel.outputs[0], sm.inputs[1])
sm2 = WN.new("ShaderNodeMath"); sm2.operation = "MULTIPLY"; sm2.inputs[1].default_value = 3.0; WL.new(sm.outputs[0], sm2.inputs[0])
WL.new(sm2.outputs[0], bg.inputs["Strength"]); bg.inputs["Color"].default_value = (0.9, 0.92, 1.0, 1)
w.cycles_visibility.diffuse = False; w.cycles_visibility.glossy = False

# ================= camera: watch the transit, then fly in and round to the day side =================
tgt = bpy.data.objects.new("aim", None); sc.collection.objects.link(tgt); tgt.location = (0, 0, 0)
cl = tgt.constraints.new("COPY_LOCATION"); cl.target = pl
cl.influence = 0.0; cl.keyframe_insert("influence", frame=110)
cl.influence = 1.0; cl.keyframe_insert("influence", frame=250)
cd = bpy.data.cameras.new("cam"); cd.lens = 50; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.clip_end = 1000
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
tt = cam.constraints.new("TRACK_TO"); tt.target = tgt; tt.track_axis = "TRACK_NEGATIVE_Z"; tt.up_axis = "UP_Y"
P = lambda f: Vector((planet_x(f), PL_Y, PL_Z))
keys = [(1, Vector((0, -80, 0))),
        (120, Vector((0, -75, 0))),                      # slow push while the planet crosses the disc
        (250, P(250) + Vector((5.5, -7.0, 1.2))),        # beside the night side: crescent against the star
        (325, P(325) + Vector((6.2, 3.6, 1.3))),         # round to the day side
        (360, P(360) + Vector((5.5, 3.2, 1.15)))]        # keep drifting in to the end
for f, loc in keys:
    if F0 <= f <= F1 or f in (1, 360):
        cam.location = loc; cam.keyframe_insert("location", frame=f)
for ob in (cam, tgt):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = "BEZIER"; k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"

# ================= render =================
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 24)); sc.cycles.use_denoising = False
sc.cycles.max_bounces = 2; sc.cycles.diffuse_bounces = 1; sc.cycles.transparent_max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.render.fps = 30; sc.frame_start, sc.frame_end = F0, F1
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
sc.render.image_settings.file_format = "PNG"; sc.render.filepath = OUT
sc.use_nodes = True
CN, CL_ = sc.node_tree.nodes, sc.node_tree.links
rl = CN["Render Layers"]; comp = CN["Composite"]
gl = CN.new("CompositorNodeGlare"); gl.glare_type = "FOG_GLOW"; gl.size = 9; gl.threshold = 0.6; gl.mix = -0.5
CL_.new(rl.outputs["Image"], gl.inputs["Image"]); CL_.new(gl.outputs["Image"], comp.inputs["Image"])
