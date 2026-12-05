"""Photoreal-style transit: a Sun-like star (granulation, limb darkening, blackbody colour) with a planet
crossing it, rendered with Cycles on the CPU. Run: blender -b -P reel/transit_scene.py -- OUT_PREFIX FRAME_START FRAME_END [PCT]
"""
import sys, math, bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//transit_"
F0, F1 = (int(argv[1]), int(argv[2])) if len(argv) > 2 else (1, 300)
PCT = int(argv[3]) if len(argv) > 3 else 100

sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

# --- star -------------------------------------------------------------------
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=128, ring_count=64)
star = bpy.context.object
bpy.ops.object.shade_smooth()
m = bpy.data.materials.new("star"); m.use_nodes = True
nt = m.node_tree; N = nt.nodes; L = nt.links
for n in list(N):
    if n.type != "OUTPUT_MATERIAL":
        N.remove(n)
out = N["Material Output"]
tc = N.new("ShaderNodeTexCoord")
# slowly evolving granulation: two Voronoi scales + noise, animated through the 4th dimension
vor = N.new("ShaderNodeTexVoronoi"); vor.voronoi_dimensions = "3D"; vor.feature = "DISTANCE_TO_EDGE"
vor.inputs["Scale"].default_value = 90.0
vor2 = N.new("ShaderNodeTexVoronoi"); vor2.voronoi_dimensions = "3D"; vor2.inputs["Scale"].default_value = 18.0
noi = N.new("ShaderNodeTexNoise"); noi.noise_dimensions = "3D"; noi.inputs["Scale"].default_value = 6.0
noi.inputs["Detail"].default_value = 8.0
for v in (vor, vor2, noi):
    L.new(tc.outputs["Object"], v.inputs["Vector"])
drv_w = [vor, vor2, noi]
gran = N.new("ShaderNodeMapRange"); gran.interpolation_type = "SMOOTHERSTEP"; gran.inputs["From Min"].default_value = 0.0; gran.inputs["From Max"].default_value = 0.22
gran.inputs["To Min"].default_value = 0.62; gran.inputs["To Max"].default_value = 1.0
L.new(vor.outputs["Distance"], gran.inputs["Value"])
mix1 = N.new("ShaderNodeMath"); mix1.operation = "MULTIPLY"
L.new(gran.outputs["Result"], mix1.inputs[0])
big = N.new("ShaderNodeMapRange"); big.inputs["To Min"].default_value = 0.85; big.inputs["To Max"].default_value = 1.1
L.new(noi.outputs["Fac"], big.inputs["Value"]); L.new(big.outputs["Result"], mix1.inputs[1])
# limb darkening: I(mu) = 1 - u1 (1-mu) - u2 (1-mu)^2 with mu from the facing ratio
geo = N.new("ShaderNodeNewGeometry")
one_minus = N.new("ShaderNodeVectorMath"); one_minus.operation = "DOT_PRODUCT"   # mu = cos(angle to line of sight)
L.new(geo.outputs["Normal"], one_minus.inputs[0]); L.new(geo.outputs["Incoming"], one_minus.inputs[1])
x = N.new("ShaderNodeMath"); x.operation = "SUBTRACT"; x.inputs[0].default_value = 1.0
L.new(one_minus.outputs["Value"], x.inputs[1])                # x = 1 - mu
x2 = N.new("ShaderNodeMath"); x2.operation = "POWER"; x2.inputs[1].default_value = 2.0; L.new(x.outputs[0], x2.inputs[0])
t1 = N.new("ShaderNodeMath"); t1.operation = "MULTIPLY"; t1.inputs[1].default_value = 0.60; L.new(x.outputs[0], t1.inputs[0])
t2 = N.new("ShaderNodeMath"); t2.operation = "MULTIPLY"; t2.inputs[1].default_value = 0.25; L.new(x2.outputs[0], t2.inputs[0])
ld = N.new("ShaderNodeMath"); ld.operation = "SUBTRACT"; ld.inputs[0].default_value = 1.0; L.new(t1.outputs[0], ld.inputs[1])
ld2 = N.new("ShaderNodeMath"); ld2.operation = "SUBTRACT"; L.new(ld.outputs[0], ld2.inputs[0]); L.new(t2.outputs[0], ld2.inputs[1])
spn = N.new("ShaderNodeTexNoise"); spn.inputs["Scale"].default_value = 2.2; spn.inputs["Detail"].default_value = 4.0
L.new(tc.outputs["Object"], spn.inputs["Vector"])
spr = N.new("ShaderNodeMapRange"); spr.interpolation_type = "SMOOTHSTEP"
spr.inputs["From Min"].default_value = 0.70; spr.inputs["From Max"].default_value = 0.76
spr.inputs["To Min"].default_value = 1.0; spr.inputs["To Max"].default_value = 0.25
L.new(spn.outputs["Fac"], spr.inputs["Value"])
spot = N.new("ShaderNodeMath"); spot.operation = "MULTIPLY"
L.new(mix1.outputs[0], spot.inputs[0]); L.new(spr.outputs["Result"], spot.inputs[1])
inten = N.new("ShaderNodeMath"); inten.operation = "MULTIPLY"
L.new(spot.outputs[0], inten.inputs[0]); L.new(ld2.outputs[0], inten.inputs[1])
# colour: blackbody at the photosphere, redder at the limb (cooler layers)
bb = N.new("ShaderNodeBlackbody"); bb.inputs["Temperature"].default_value = 4700
bbl = N.new("ShaderNodeBlackbody"); bbl.inputs["Temperature"].default_value = 3000
cmix = N.new("ShaderNodeMix"); cmix.data_type = "RGBA"
L.new(x.outputs[0], cmix.inputs["Factor"]); L.new(bb.outputs[0], cmix.inputs["A"]); L.new(bbl.outputs[0], cmix.inputs["B"])
em = N.new("ShaderNodeEmission")
L.new(cmix.outputs["Result"], em.inputs["Color"])
strength = N.new("ShaderNodeMath"); strength.operation = "MULTIPLY"; strength.inputs[1].default_value = 2.6
L.new(inten.outputs[0], strength.inputs[0]); L.new(strength.outputs[0], em.inputs["Strength"])
L.new(em.outputs[0], out.inputs["Surface"])
star.data.materials.append(m)
# animate the granulation (W) and a slow rotation
star.rotation_euler = (0, 0, 0); star.keyframe_insert("rotation_euler", frame=1)
star.rotation_euler = (0, 0, math.radians(10)); star.keyframe_insert("rotation_euler", frame=400)
for fc in (m.node_tree.animation_data.action.fcurves if m.node_tree.animation_data else []):
    for k in fc.keyframe_points:
        k.interpolation = "LINEAR"

# --- planet: dark night side with a thin lit atmosphere rim ------------------
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, segments=96, ring_count=48)
pl = bpy.context.object; bpy.ops.object.shade_smooth()
pm = bpy.data.materials.new("planet"); pm.use_nodes = True
pn = pm.node_tree.nodes; plk = pm.node_tree.links
for n in list(pn):
    if n.type != "OUTPUT_MATERIAL":
        pn.remove(n)
fr = pn.new("ShaderNodeLayerWeight"); fr.inputs["Blend"].default_value = 0.08
ramp = pn.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.85; ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
ramp.color_ramp.elements[1].position = 1.0; ramp.color_ramp.elements[1].color = (1.0, 0.55, 0.3, 1)
plk.new(fr.outputs["Facing"], ramp.inputs["Fac"])
pe = pn.new("ShaderNodeEmission"); pe.inputs["Strength"].default_value = 1.5
plk.new(ramp.outputs["Color"], pe.inputs["Color"])
plk.new(pe.outputs[0], pn["Material Output"].inputs["Surface"])
pl.data.materials.append(pm)
# crosses the disc from left to right, slightly below centre (impact parameter ~0.3)
pl.location = (-1.45, -2.0, -0.30); pl.keyframe_insert("location", frame=1)
pl.location = (1.45, -2.0, -0.22); pl.keyframe_insert("location", frame=300)
for fc in pl.animation_data.action.fcurves:
    for k in fc.keyframe_points:
        k.interpolation = "LINEAR"

# --- background stars (procedural, very faint) -------------------------------
w = bpy.data.worlds.new("space"); sc.world = w; w.use_nodes = True
wn = w.node_tree.nodes; wl = w.node_tree.links
bg = wn["Background"]
wt = wn.new("ShaderNodeTexCoord")
sv = wn.new("ShaderNodeTexVoronoi"); sv.inputs["Scale"].default_value = 900; sv.feature = "F1"
wl.new(wt.outputs["Generated"], sv.inputs["Vector"])
sr = wn.new("ShaderNodeValToRGB"); sr.color_ramp.elements[0].position = 0.0; sr.color_ramp.elements[0].color = (1, 1, 1, 1)
sr.color_ramp.elements[1].position = 0.035; sr.color_ramp.elements[1].color = (0, 0, 0, 1)
wl.new(sv.outputs["Distance"], sr.inputs["Fac"]); wl.new(sr.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.35

# --- camera: telephoto, star filling most of the vertical frame --------------
bpy.ops.object.camera_add(location=(0, -12.0, 0.25), rotation=(math.radians(90), 0, 0))
cam = bpy.context.object; sc.camera = cam
cam.data.lens = 80; cam.data.sensor_fit = "VERTICAL"
cam.location.z = 0.0; cam.keyframe_insert("location", frame=1)
cam.location = (0.06, -11.4, 0.0); cam.keyframe_insert("location", frame=300)   # slow push in

# --- render + compositor glow -----------------------------------------------
r = sc.render
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; import os; sc.cycles.samples = int(os.environ.get("SAMPLES", 24)); sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, PCT
r.fps = 30; sc.frame_start, sc.frame_end = F0, F1
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
sc.view_settings.exposure = 0.0
sc.use_nodes = True
ct = sc.node_tree; cn = ct.nodes
for n in list(cn):
    cn.remove(n)
rl = cn.new("CompositorNodeRLayers"); co = cn.new("CompositorNodeComposite")
g1 = cn.new("CompositorNodeGlare"); g1.glare_type = "FOG_GLOW"; g1.quality = "HIGH"; g1.size = 9; g1.threshold = 0.6; g1.mix = -0.5
g2 = cn.new("CompositorNodeGlare"); g2.glare_type = "STREAKS"; g2.streaks = 6; g2.threshold = 3.0; g2.mix = -0.95; g2.fade = 0.9
ct.links.new(rl.outputs["Image"], g1.inputs["Image"]); ct.links.new(g1.outputs["Image"], g2.inputs["Image"])
hs = cn.new("CompositorNodeHueSat"); hs.inputs["Saturation"].default_value = 1.35
ct.links.new(g2.outputs["Image"], hs.inputs["Image"]); ct.links.new(hs.outputs["Image"], co.inputs["Image"])
r.image_settings.file_format = "PNG"
r.filepath = OUT
