"""TESS in its high Earth orbit with Earth turning behind it; the camera then rises over the spacecraft, looks out
along its cameras and zooms into one star, which becomes the opening frame of flyby_scene.py (the candidate's
host star with its companion starting to transit). 7.5 s at 30 fps (225 frames). Artist's impression.
The spacecraft, lights and Milky Way come from tess_scene.py; Earth is procedural (no texture download needed).
Usage: blender -b -P reel/tess_earth_scene.py -a -- OUT_PREFIX F0 F1 [PCT]     env: SAMPLES (default 24)"""
import math, os, sys
import bpy
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shaders import star_material

NF = 225
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//frames/tess_earth/f_"
PCT = argv[3] if len(argv) > 3 else "100"
# build the spacecraft, lights and sky with the TESS scene, keyframed over the whole shot
sys.argv = sys.argv[:sys.argv.index("--") + 1] if "--" in sys.argv else sys.argv + ["--"]
sys.argv += [OUT, "1", str(NF), PCT]
exec(compile(open(os.path.join(HERE, "tess_scene.py")).read(), "tess_scene.py", "exec"))
F0, F1 = 1, NF
sc.frame_start, sc.frame_end = F0, F1
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
Z = Vector((0, 0, 1))


def smooth(t):
    t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)


# ================= camera path =================
C0, C1 = Vector((-7.0, -2.6, 1.4)), Vector((-6.3, -3.3, 2.1))   # wide arc round the spacecraft, Earth behind
V = Vector((0.35, 0.55, 0.76)).normalized()                      # direction TESS is staring: the target star
PERP = V.cross(Z).normalized()
CE = Vector((0, 0, 1.2)) - V * 2.6 + PERP * 1.5                  # beside the camera hoods, looking out along V
F_ARC, F_RISE, F_Z0, F_Z1 = 100, 160, 165, 220                   # arc ends, rise ends, zoom starts / ends
LENS0, LENS1 = 28.0, 2500.0
cam.animation_data_clear()
for f, loc in ((1, C0), (F_ARC, C1), (F_RISE, CE), (NF, CE + V * 0.15)):
    cam.location = loc; cam.keyframe_insert("location", frame=f)
tgt.location = (0, 0, 0.55); tgt.keyframe_insert("location", frame=1); tgt.keyframe_insert("location", frame=F_ARC - 10)
tgt.location = CE + V * 20; tgt.keyframe_insert("location", frame=F_RISE); tgt.keyframe_insert("location", frame=NF)
for ob in (cam, tgt):
    for fc in ob.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"; k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
cd.clip_end = 20000
# telephoto zoom: exponential in focal length (constant perceived speed), eased at both ends
for f in range(F0, NF + 1):
    t = smooth((f - F_Z0) / (F_Z1 - F_Z0))
    cd.lens = LENS0 * (LENS1 / LENS0) ** t; cd.keyframe_insert("lens", frame=f)

# ================= the target star system, placed so the last frame equals flyby_scene frame 1 =================
# flyby: star r=10 at the origin, camera 80 away with a 50 mm lens; planet r=0.95 at 20 in front of the star.
# Here the camera ends with a 2500 mm lens, so the star sits 80*2500/50 = 4000 away; the planet is put at the
# star's distance with its offset and size scaled by 80/60 so it projects exactly where it does in the fly-by.
D = 80.0 * LENS1 / 50.0
UP = (Z - Z.dot(V) * V).normalized(); RIGHT = V.cross(UP)
ROT = Matrix((RIGHT, V, UP)).transposed().to_4x4()             # local x,y,z -> image right, depth, up
sysr = bpy.data.objects.new("target_system", None); sc.collection.objects.link(sysr)
sysr.matrix_world = Matrix.Translation(CE + V * 0.15 + V * D) @ ROT
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=192, ring_count=96)
star = bpy.context.object; bpy.ops.object.shade_smooth(); star.scale = (10,) * 3; star.parent = sysr
star.data.materials.append(star_material())
star.visible_diffuse = star.visible_glossy = star.visible_shadow = star.visible_transmission = False
k = 80.0 / 60.0
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.95 * k, segments=96, ring_count=48)
pln = bpy.context.object; bpy.ops.object.shade_smooth(); pln.parent = sysr
pln.data.materials.append(mat("night_side", (0.0, 0.0, 0.0), rough=1.0))
pln.visible_diffuse = pln.visible_glossy = pln.visible_shadow = False
for f in (F0, NF):  # same speed as in the fly-by, arriving at its frame-1 position on the last frame
    pln.location = (k * (-8.9 + 0.033 * (f - NF)), 0.0, k * -1.5); pln.keyframe_insert("location", frame=f)
for fc in pln.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

# ================= Earth: procedural oceans, continents, ice, clouds, atmosphere (self-lit, camera-only) =================
DIR_E = Vector((0.99, 0.16, -0.50)).normalized()
E_POS = C0 + DIR_E * 125.0; E_R = 30.0
R0 = DIR_E.cross(Z).normalized(); U0 = R0.cross(DIR_E)            # image right / up as seen from the start
SUN_E = (-DIR_E * math.cos(math.radians(84)) + (-R0 * 0.8 + U0 * 0.6).normalized() * math.sin(math.radians(84))).normalized()


def earth_material():
    m = bpy.data.materials.new("earth"); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); tc = N.new("ShaderNodeTexCoord"); geo = N.new("ShaderNodeNewGeometry")

    def noise(scale, detail, rough=0.55, dist=0.0, vec=None):
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough; n.inputs["Distortion"].default_value = dist
        L.new(vec if vec is not None else tc.outputs["Object"], n.inputs["Vector"]); return n

    def mrange(src, a, b, lo=0.0, hi=1.0, smooth=True):
        r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = a; r.inputs["From Max"].default_value = b
        r.inputs["To Min"].default_value = lo; r.inputs["To Max"].default_value = hi
        if smooth: r.interpolation_type = "SMOOTHSTEP"
        L.new(src, r.inputs["Value"]); return r

    def mix(fac, a, b):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L.new(fac, x.inputs["Factor"])
        for sock, v in (("A", a), ("B", b)):
            if isinstance(v, tuple): x.inputs[sock].default_value = (*v, 1)
            else: L.new(v, x.inputs[sock])
        return x

    def math_(op, a, b):
        x = N.new("ShaderNodeMath"); x.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: L.new(v, x.inputs[i])
        return x

    cont = noise(1.25, 14, 0.62, 0.25)
    land = mrange(cont.outputs["Fac"], 0.515, 0.535)
    shelf = mrange(cont.outputs["Fac"], 0.47, 0.515)
    ocean = mix(shelf.outputs["Result"], (0.004, 0.016, 0.055), (0.012, 0.06, 0.10))
    biome = noise(3.5, 8, 0.6)
    ramp = N.new("ShaderNodeValToRGB"); L.new(biome.outputs["Fac"], ramp.inputs["Fac"]); cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.35, (0.035, 0.07, 0.025, 1)
    cr.elements[1].position, cr.elements[1].color = 0.68, (0.30, 0.22, 0.12, 1)
    cr.elements.new(0.5).color = (0.09, 0.10, 0.045, 1)
    surf = mix(land.outputs["Result"], ocean.outputs["Result"], ramp.outputs["Color"])
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs["Vector"])
    az = math_("ABSOLUTE", sep.outputs["Z"], 0)
    wob = noise(6, 6)
    lat = math_("MULTIPLY_ADD", wob.outputs["Fac"], 0.12); lat.inputs[2].default_value = 0.0
    L.new(az.outputs[0], lat.inputs[2])
    ice = mrange(lat.outputs[0], 0.90, 0.95)
    surf = mix(ice.outputs["Result"], surf.outputs["Result"], (0.80, 0.84, 0.88))
    # clouds: swirled large-scale noise times finer breakup
    swirl = noise(1.6, 4, 0.5, 0.0)
    sw = N.new("ShaderNodeVectorMath"); sw.operation = "MULTIPLY_ADD"; sw.inputs[1].default_value = (0.55, 0.55, 0.25)
    L.new(swirl.outputs["Color"], sw.inputs[0]); L.new(tc.outputs["Object"], sw.inputs[2])
    cl1 = noise(3.2, 12, 0.62, 0.6, sw.outputs[0]); cl2 = noise(11, 8, 0.6, 0.0, sw.outputs[0])
    c1 = mrange(cl1.outputs["Fac"], 0.50, 0.66); c2 = mrange(cl2.outputs["Fac"], 0.35, 0.65, 0.45, 1.0)
    cloud = math_("MULTIPLY", c1.outputs["Result"], c2.outputs["Result"])
    cloud = math_("MULTIPLY", cloud.outputs[0], 0.92)
    surf = mix(cloud.outputs[0], surf.outputs["Result"], (0.86, 0.88, 0.90))
    # lighting from a fixed direction (Earth is far from the spacecraft's own sun lamp geometry)
    d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = SUN_E
    L.new(geo.outputs["Normal"], d.inputs[0])
    lam = mrange(d.outputs["Value"], -0.04, 1.0, 0.0, 1.0, smooth=False)
    lam2 = math_("POWER", lam.outputs["Result"], 0.85)
    term = mrange(d.outputs["Value"], -0.08, 0.12)            # soft terminator
    lit = math_("MULTIPLY", lam2.outputs[0], term.outputs["Result"])
    shade = N.new("ShaderNodeVectorMath"); shade.operation = "SCALE"
    L.new(surf.outputs["Result"], shade.inputs[0]); L.new(lit.outputs[0], shade.inputs["Scale"])
    # blue scattering over the lit disc, strongest towards the limb
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    rim = math_("POWER", lw.outputs["Facing"], 2.2)
    rlit = mrange(d.outputs["Value"], -0.25, 0.45)
    sky = math_("MULTIPLY", rim.outputs[0], rlit.outputs["Result"])
    sky = math_("MULTIPLY_ADD", sky.outputs[0], 0.9); L.new(lit.outputs[0], sky.inputs[2])
    sky.inputs[2].default_value = 0.0
    skyl = math_("MULTIPLY", sky.outputs[0], 0.12)
    skyc = N.new("ShaderNodeVectorMath"); skyc.operation = "SCALE"; skyc.inputs[0].default_value = (0.25, 0.5, 1.0)
    L.new(skyl.outputs[0], skyc.inputs["Scale"])
    tot = N.new("ShaderNodeVectorMath"); tot.operation = "ADD"; L.new(shade.outputs[0], tot.inputs[0]); L.new(skyc.outputs[0], tot.inputs[1])
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 2.1
    L.new(tot.outputs[0], em.inputs["Color"]); L.new(em.outputs[0], out.inputs["Surface"])
    return m


bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=256, ring_count=128)
earth = bpy.context.object; bpy.ops.object.shade_smooth(); earth.scale = (E_R,) * 3; earth.location = E_POS
earth.data.materials.append(earth_material())
earth.visible_diffuse = earth.visible_glossy = earth.visible_shadow = earth.visible_transmission = False
earth.rotation_mode = "XYZ"
earth.rotation_euler = (math.radians(23.4), math.radians(-10), math.radians(0)); earth.keyframe_insert("rotation_euler", frame=F0)
earth.rotation_euler[2] = math.radians(32); earth.keyframe_insert("rotation_euler", frame=NF)
for fc in earth.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
# thin atmosphere shell: glows only on the lit limb
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=192, ring_count=96)
atm = bpy.context.object; bpy.ops.object.shade_smooth(); atm.scale = (E_R * 1.025,) * 3; atm.location = E_POS
h = bpy.data.materials.new("atmosphere"); h.use_nodes = True
HN, HL = h.node_tree.nodes, h.node_tree.links
for n in list(HN): HN.remove(n)
out = HN.new("ShaderNodeOutputMaterial"); geo = HN.new("ShaderNodeNewGeometry")
lw = HN.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.3
dd = HN.new("ShaderNodeVectorMath"); dd.operation = "DOT_PRODUCT"; dd.inputs[1].default_value = SUN_E
HL.new(geo.outputs["Normal"], dd.inputs[0])
lit = HN.new("ShaderNodeMapRange"); lit.inputs["From Min"].default_value = -0.2; lit.inputs["From Max"].default_value = 0.5
HL.new(dd.outputs["Value"], lit.inputs["Value"])
rim = HN.new("ShaderNodeMath"); rim.operation = "POWER"; rim.inputs[1].default_value = 3.0; HL.new(lw.outputs["Facing"], rim.inputs[0])
front = HN.new("ShaderNodeMath"); front.operation = "SUBTRACT"; front.inputs[0].default_value = 1.0
HL.new(geo.outputs["Backfacing"], front.inputs[1])
a1 = HN.new("ShaderNodeMath"); a1.operation = "MULTIPLY"; HL.new(lit.outputs["Result"], a1.inputs[0]); HL.new(front.outputs[0], a1.inputs[1])
amt = HN.new("ShaderNodeMath"); amt.operation = "MULTIPLY"; HL.new(rim.outputs[0], amt.inputs[0]); HL.new(a1.outputs[0], amt.inputs[1])
em = HN.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.30, 0.55, 1.0, 1)
stn = HN.new("ShaderNodeMath"); stn.operation = "MULTIPLY"; stn.inputs[1].default_value = 2.2
HL.new(amt.outputs[0], stn.inputs[0]); HL.new(stn.outputs[0], em.inputs["Strength"])
tr = HN.new("ShaderNodeBsdfTransparent"); mx = HN.new("ShaderNodeMixShader")
HL.new(amt.outputs[0], mx.inputs["Fac"]); HL.new(tr.outputs[0], mx.inputs[1]); HL.new(em.outputs[0], mx.inputs[2])
HL.new(mx.outputs[0], out.inputs["Surface"]); atm.data.materials.append(h)
atm.visible_diffuse = atm.visible_glossy = atm.visible_shadow = atm.visible_transmission = False

# ================= sky fades out during the zoom (magnified procedural stars would turn into blobs) =================
WN, WL = w.node_tree.nodes, w.node_tree.links
bgn = WN["Background"]; src = bgn.inputs["Strength"].links[0].from_socket
fade = WN.new("ShaderNodeMath"); fade.operation = "MULTIPLY"
WL.new(src, fade.inputs[0]); WL.new(fade.outputs[0], bgn.inputs["Strength"])
for f, v in ((F_Z0, 1.0), (F_Z0 + 25, 0.0)):
    fade.inputs[1].default_value = v; fade.inputs[1].keyframe_insert("default_value", frame=f)
