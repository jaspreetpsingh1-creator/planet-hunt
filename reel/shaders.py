"""Shared materials for the reel scenes."""
import bpy


def star_material():
    """Emissive photosphere: granulation, slow large-scale mottling, quadratic limb darkening, redder limb."""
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
