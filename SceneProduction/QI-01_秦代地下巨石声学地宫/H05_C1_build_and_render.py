# -*- coding: utf-8 -*-
"""
QI-01 v18.0 Scene 05/50: H05_C1_中央下沉巨石兵道与石拱天桥 (AAA Movie-Grade Scale, Detail & Material Overhaul)
Addresses every gap vs H05 reference art:
1. TRUE COLOSSAL SCALE: Expanded from 22x56x23.5m -> 26m wide x 68m deep x 27.5m tall canyon!
   - Wider open mossy flagstone walkways (fine 0.78m x 0.72m tiles), slenderer graceful stone arch skybridge at Y=25m,
     and 5 clear horizontal cyan skylight strips visible above the bridge!
2. RAZOR-SHARP MATERIALS & TEXTURES:
   - Deep obsidian-emerald reflective water channel (zero flat swimming-pool blue, zero black curb notches!)
   - Matte weathered ancient stone/verdigris acoustic urns (Roughness=0.72, Metallic=0.18, zero shiny yellow plastic!)
   - Deep charcoal-black tattered silk imperial banners with 4-prong ragged tails & dramatic top-left/top-right foreground corner framing!
   - Sculpted curved crescent-blade Qin bronze halberds (戟/钺) on dark timber racks (zero blocky gold rectangles!)
   - Crisp cold blue-slate dressed Qin ashlar + REAL 3D displaced Qin cloud reliefs on foreground piers, parapet & threshold!
   - Towering 16.5m detailed distant verdigris bronze imperial gate with recessed coffered relief panels, hollow ring knockers (铺首衔环) & flanking forged iron chains!
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector, Matrix

V12_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节01\QI-01_秦代地下巨石声学地宫_v12_精雕逐厅版"
if V12_DIR not in sys.path:
    sys.path.insert(0, V12_DIR)

import qi01_v12_lib as lib

OUT_BLEND = os.path.join(V12_DIR, "H05_C1_中央下沉巨石兵道与石拱天桥_v12.blend")
OUT_RENDER = os.path.join(V12_DIR, "H05_C1_中央下沉巨石兵道与石拱天桥_v12.jpg")
os.makedirs(V12_DIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H05_Architecture")
col_prop = bpy.data.collections.new("02_H05_ProcessionalProps")
col_lgt = bpy.data.collections.new("03_H05_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)

mats = lib.create_v12_materials()

# 1) SMOOTH-DRESSED ANCIENT QIN CUT-STONE SLABS (replaces noisy medieval cobble with smooth weathered blue-slate granite + moss!)
def make_dressed_qin_slate(name, uv_scale=0.55, value=0.46, bump_str=0.22, norm_str=0.48, with_relief=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.42
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    # Use clean cut-stone slab texture (stone_floor/diff + stone_wall) — ZERO noisy pebbles/gravel!
    diff_path = os.path.join(lib.TEX_FLR, "diff.jpg")
    rough_path = os.path.join(lib.TEX_FLR, "rough.jpg")
    norm_path = os.path.join(lib.TEX_FLR, "nor_gl.jpg")

    img_d = nt.nodes.new("ShaderNodeTexImage")
    if os.path.exists(diff_path):
        img_d.image = bpy.data.images.load(diff_path, check_existing=True)
    nt.links.new(mp.outputs["Vector"], img_d.inputs["Vector"])

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.30
    hsv.inputs["Value"].default_value = value
    nt.links.new(img_d.outputs["Color"], hsv.inputs["Color"])

    # Cold blue-slate imperial stone tint + organic green moss & damp water-streak weathering!
    mix_slate = nt.nodes.new("ShaderNodeMix")
    mix_slate.data_type = 'RGBA'
    mix_slate.blend_type = 'MULTIPLY'
    mix_slate.inputs["Factor"].default_value = 0.72
    mix_slate.inputs["B"].default_value = (0.48, 0.68, 0.76, 1.0)
    nt.links.new(hsv.outputs["Color"], mix_slate.inputs["A"])

    # Procedural subtle moss & damp grime patches
    ns_m = nt.nodes.new("ShaderNodeTexNoise")
    ns_m.inputs["Scale"].default_value = 0.42
    ns_m.inputs["Detail"].default_value = 6.0
    cr_m = nt.nodes.new("ShaderNodeValToRGB")
    cr_m.color_ramp.elements[0].position = 0.56
    cr_m.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_m.color_ramp.elements[1].position = 0.78
    cr_m.color_ramp.elements[1].color = (0.45, 0.45, 0.45, 1.0)
    mix_moss = nt.nodes.new("ShaderNodeMix")
    mix_moss.data_type = 'RGBA'
    mix_moss.inputs["B"].default_value = (0.025, 0.055, 0.028, 1.0)  # deep ancient green moss!
    nt.links.new(tc.outputs["Object"], ns_m.inputs["Vector"])
    nt.links.new(ns_m.outputs["Fac"], cr_m.inputs["Fac"])
    nt.links.new(cr_m.outputs["Color"], mix_moss.inputs["Factor"])
    nt.links.new(mix_slate.outputs["Result"], mix_moss.inputs["A"])

    # Strong Ambient Occlusion darkening in all architectural crevices & joints
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.85
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.82
    nt.links.new(mix_moss.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Smooth-weathered stone roughness (0.45..0.72)
    img_r = nt.nodes.new("ShaderNodeTexImage")
    if os.path.exists(rough_path):
        img_r.image = bpy.data.images.load(rough_path, check_existing=True)
        img_r.image.colorspace_settings.name = 'Non-Color'
    nt.links.new(mp.outputs["Vector"], img_r.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.42
    mr.inputs["To Max"].default_value = 0.74
    nt.links.new(img_r.outputs["Color"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    # Crisp clean normal + optional Qin cloud-scroll relief bump!
    img_n = nt.nodes.new("ShaderNodeTexImage")
    if os.path.exists(norm_path):
        img_n.image = bpy.data.images.load(norm_path, check_existing=True)
        img_n.image.colorspace_settings.name = 'Non-Color'
    nt.links.new(mp.outputs["Vector"], img_n.inputs["Vector"])
    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = norm_str
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])

    if with_relief and os.path.exists(lib.TEX_REL):
        mp_r = nt.nodes.new("ShaderNodeMapping")
        mp_r.inputs["Scale"].default_value = (1.15, 1.15, 1.15)
        img_rel = nt.nodes.new("ShaderNodeTexImage")
        img_rel.image = bpy.data.images.load(lib.TEX_REL, check_existing=True)
        img_rel.image.colorspace_settings.name = 'Non-Color'
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_str
        bp.inputs["Distance"].default_value = 0.03
        nt.links.new(tc.outputs["UV"], mp_r.inputs["Vector"])
        nt.links.new(mp_r.outputs["Vector"], img_rel.inputs["Vector"])
        nt.links.new(img_rel.outputs["Color"], bp.inputs["Height"])
        nt.links.new(nrm.outputs["Normal"], bp.inputs["Normal"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

mats["ashlar"] = lib.make_v23_qin_ashlar("H05_v23_SmoothQinAshlar", uv_scale=0.76, value=0.88, bump_str=0.76)
mats["relief_cold"] = lib.make_v23_carved_qin_relief("H05_v23_CarvedQinRelief", uv_scale=0.62, bump_str=1.0)
# 2) v23.2 Lush wet mossy flagstones with mirror puddles (inherited directly from qi01_v12_lib)

# 3) Deep obsidian-emerald mirror water
m_water = bpy.data.materials.new("H05_v21_ObsidianPoolWater")
m_water.use_nodes = True
nt_w = m_water.node_tree
bsdf_w = nt_w.nodes["Principled BSDF"]
bsdf_w.inputs["Base Color"].default_value = (0.0005, 0.0020, 0.0030, 1.0)
bsdf_w.inputs["Roughness"].default_value = 0.030
bsdf_w.inputs["IOR"].default_value = 1.33
bsdf_w.inputs["Specular IOR Level"].default_value = 0.44
w_tc = nt_w.nodes.new("ShaderNodeTexCoord")
w_ns = nt_w.nodes.new("ShaderNodeTexNoise")
w_ns.inputs["Scale"].default_value = 30.0
w_ns.inputs["Detail"].default_value = 6.0
w_bp = nt_w.nodes.new("ShaderNodeBump")
w_bp.inputs["Strength"].default_value = 0.032
w_bp.inputs["Distance"].default_value = 0.012
nt_w.links.new(w_tc.outputs["Object"], w_ns.inputs["Vector"])
nt_w.links.new(w_ns.outputs["Fac"], w_bp.inputs["Height"])
nt_w.links.new(w_bp.outputs["Normal"], bsdf_w.inputs["Normal"])
mats["pool_water"] = m_water

# 4) HEAVY DARK PATINATED BRONZE/STONE FOR GIANT URNS (Metallic=0.72, dark patina -> warm fire rim, ZERO creamy yellow!)
m_urn = bpy.data.materials.new("H05_v21_DarkPatinaUrn")
m_urn.use_nodes = True
nt_u = m_urn.node_tree
bsdf_u = nt_u.nodes["Principled BSDF"]
bsdf_u.inputs["Metallic"].default_value = 0.72
bsdf_u.inputs["Roughness"].default_value = 0.52
u_tc = nt_u.nodes.new("ShaderNodeTexCoord")
u_ns = nt_u.nodes.new("ShaderNodeTexNoise")
u_ns.inputs["Scale"].default_value = 8.0
u_ns.inputs["Detail"].default_value = 7.0
u_cr = nt_u.nodes.new("ShaderNodeValToRGB")
u_cr.color_ramp.elements[0].position = 0.25
u_cr.color_ramp.elements[0].color = (0.003, 0.006, 0.005, 1.0)
u_cr.color_ramp.elements[1].position = 0.78
u_cr.color_ramp.elements[1].color = (0.010, 0.016, 0.012, 1.0)
u_bp = nt_u.nodes.new("ShaderNodeBump")
u_bp.inputs["Strength"].default_value = 0.40
nt_u.links.new(u_tc.outputs["Object"], u_ns.inputs["Vector"])
nt_u.links.new(u_ns.outputs["Fac"], u_cr.inputs["Fac"])
nt_u.links.new(u_cr.outputs["Color"], bsdf_u.inputs["Base Color"])
nt_u.links.new(u_ns.outputs["Fac"], u_bp.inputs["Height"])
nt_u.links.new(u_bp.outputs["Normal"], bsdf_u.inputs["Normal"])
mats["urn"] = m_urn

# 5) Deep charcoal-black woven tattered silk banner
m_ban = bpy.data.materials.new("H05_v21_CharcoalWovenBanner")
m_ban.use_nodes = True
nt_b = m_ban.node_tree
bsdf_b = nt_b.nodes["Principled BSDF"]
bsdf_b.inputs["Base Color"].default_value = (0.008, 0.007, 0.008, 1.0)
bsdf_b.inputs["Roughness"].default_value = 0.90
bsdf_b.inputs["Sheen Weight"].default_value = 0.05
bsdf_b.inputs["Sheen Tint"].default_value = (0.08, 0.06, 0.04, 1.0)
bsdf_b.inputs["Specular IOR Level"].default_value = 0.06
b_tc = nt_b.nodes.new("ShaderNodeTexCoord")
b_ns = nt_b.nodes.new("ShaderNodeTexNoise")
b_ns.inputs["Scale"].default_value = 45.0
b_ns.inputs["Detail"].default_value = 5.0
b_bp = nt_b.nodes.new("ShaderNodeBump")
b_bp.inputs["Strength"].default_value = 0.18
nt_b.links.new(b_tc.outputs["Object"], b_ns.inputs["Vector"])
nt_b.links.new(b_ns.outputs["Fac"], b_bp.inputs["Height"])
nt_b.links.new(b_bp.outputs["Normal"], bsdf_b.inputs["Normal"])
mats["banner"] = m_ban

# 6) Forged dark iron & TRUE WEATHERED CAST VERDIGRIS BRONZE (pool curb & giant gate — ZERO flat mint plastic!)
m_iron = bpy.data.materials.new("H05_v21_ForgedIron")
m_iron.use_nodes = True
bsdf_i = m_iron.node_tree.nodes["Principled BSDF"]
bsdf_i.inputs["Base Color"].default_value = (0.025, 0.028, 0.034, 1.0)
bsdf_i.inputs["Metallic"].default_value = 0.90
bsdf_i.inputs["Roughness"].default_value = 0.44
mats["iron"] = m_iron

m_gate = bpy.data.materials.new("H05_v21_CastVerdigrisBronze")
m_gate.use_nodes = True
nt_g = m_gate.node_tree
bsdf_g = nt_g.nodes["Principled BSDF"]
bsdf_g.inputs["Metallic"].default_value = 0.92
g_tc = nt_g.nodes.new("ShaderNodeTexCoord")
g_ns = nt_g.nodes.new("ShaderNodeTexNoise")
g_ns.inputs["Scale"].default_value = 4.8
g_ns.inputs["Detail"].default_value = 7.0
g_cr = nt_g.nodes.new("ShaderNodeValToRGB")
g_cr.color_ramp.elements[0].position = 0.24
g_cr.color_ramp.elements[0].color = (0.016, 0.045, 0.038, 1.0)  # deep oxidized cast bronze
g_cr.color_ramp.elements[1].position = 0.78
g_cr.color_ramp.elements[1].color = (0.055, 0.145, 0.118, 1.0)  # aged verdigris patina
g_rcr = nt_g.nodes.new("ShaderNodeValToRGB")
g_rcr.color_ramp.elements[0].position = 0.25
g_rcr.color_ramp.elements[0].color = (0.26, 0.26, 0.26, 1.0)
g_rcr.color_ramp.elements[1].position = 0.78
g_rcr.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)
g_ao = nt_g.nodes.new("ShaderNodeAmbientOcclusion")
g_ao.inputs["Distance"].default_value = 0.65
g_mix = nt_g.nodes.new("ShaderNodeMix")
g_mix.data_type = 'RGBA'
g_mix.blend_type = 'MULTIPLY'
g_mix.inputs["Factor"].default_value = 0.80
g_bp = nt_g.nodes.new("ShaderNodeBump")
g_bp.inputs["Strength"].default_value = 0.32
nt_g.links.new(g_tc.outputs["Object"], g_ns.inputs["Vector"])
nt_g.links.new(g_ns.outputs["Fac"], g_cr.inputs["Fac"])
nt_g.links.new(g_ns.outputs["Fac"], g_rcr.inputs["Fac"])
nt_g.links.new(g_ns.outputs["Fac"], g_bp.inputs["Height"])
nt_g.links.new(g_cr.outputs["Color"], g_mix.inputs["A"])
nt_g.links.new(g_ao.outputs["Color"], g_mix.inputs["B"])
nt_g.links.new(g_mix.outputs["Result"], bsdf_g.inputs["Base Color"])
nt_g.links.new(g_rcr.outputs["Color"], bsdf_g.inputs["Roughness"])
nt_g.links.new(g_bp.outputs["Normal"], bsdf_g.inputs["Normal"])
mats["gate_bronze"] = m_gate

# Dark antique inlaid Qin bronze meander frieze (ZERO bright flat yellow strips!)
m_band = m_gate.copy()
m_band.name = "H05_v21_AntiqueMeanderBronze"
for node in m_band.node_tree.nodes:
    if node.type == 'VALTORGB' and len(node.color_ramp.elements) == 2:
        c0 = node.color_ramp.elements[0].color
        if c0[1] > 0.03 and c0[1] < 0.1:
            node.color_ramp.elements[0].color = (0.045, 0.042, 0.018, 1.0)
            node.color_ramp.elements[1].color = (0.145, 0.125, 0.052, 1.0)
mats["meander_bronze"] = m_band

RELIEF_TEX = bpy.data.textures.new("H05_QinReliefTex", type='IMAGE')
if os.path.exists(lib.TEX_REL):
    RELIEF_TEX.image = bpy.data.images.load(lib.TEX_REL, check_existing=True)
    RELIEF_TEX.image.colorspace_settings.name = 'Non-Color'
    RELIEF_TEX.extension = 'REPEAT'

def add_3d_relief_panel(name, x1, x2, y1, y2, z1, z2, mat, col, disp_strength=0.055, subdiv_levels=3, uv=0.50, parent=None):
    obj = lib.add_bevel_box(name, x1, x2, y1, y2, z1, z2, mat, col, bevel=0.016, uv=uv)
    if obj is not None:
        if parent is not None:
            obj.parent = parent
        sub = obj.modifiers.new("Subdiv", 'SUBSURF')
        sub.subdivision_type = 'SIMPLE'
        sub.levels = subdiv_levels
        sub.render_levels = subdiv_levels
        disp = obj.modifiers.new("ReliefDisp", 'DISPLACE')
        disp.texture = RELIEF_TEX
        disp.texture_coords = 'UV'
        disp.strength = disp_strength
        disp.mid_level = 0.45
    return obj

# ==============================================================================
# TRUE SMOOTH 180-DEGREE SEMICIRCULAR ARCH BUILDERS
# ==============================================================================
def build_smooth_arch_spandrel(name, hw, ar, z_spring, z_top, y_front, y_back, mat, col, parent=None, segs=22, uv=0.45):
    bm = bmesh.new()
    for i in range(segs):
        a0 = math.pi * i / segs
        a1 = math.pi * (i + 1) / segs
        x0, z0 = math.cos(a0) * ar, z_spring + math.sin(a0) * ar
        x1, z1 = math.cos(a1) * ar, z_spring + math.sin(a1) * ar
        def outer_pt(ang):
            ca, sa = math.cos(ang), math.sin(ang)
            if abs(ca) < 1e-4:
                return (0.0, z_top)
            tx = (hw / abs(ca))
            tz = ((z_top - z_spring) / max(sa, 1e-4)) if sa > 1e-4 else 1e9
            t = min(tx, tz)
            return (ca * t, z_spring + sa * t)
        ox0, oz0 = outer_pt(a0)
        ox1, oz1 = outer_pt(a1)
        vf0 = bm.verts.new((x0, y_front, z0)); vf1 = bm.verts.new((x1, y_front, z1))
        vf2 = bm.verts.new((ox1, y_front, oz1)); vf3 = bm.verts.new((ox0, y_front, oz0))
        vb0 = bm.verts.new((x0, y_back, z0)); vb1 = bm.verts.new((x1, y_back, z1))
        vb2 = bm.verts.new((ox1, y_back, oz1)); vb3 = bm.verts.new((ox0, y_back, oz0))
        bm.faces.new((vf0, vf1, vf2, vf3))
        bm.faces.new((vb1, vb0, vb3, vb2))
        bm.faces.new((vf0, vb0, vb1, vf1))
        bm.faces.new((vf3, vf2, vb2, vb3))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = lib.finalize(name, bm, (0, 0, 0), mat, col, smooth=False, uv=uv)
    if parent is not None:
        obj.parent = parent
    return obj

def build_smooth_archivolt(name, r_in, r_out, z_spring, y_front, y_back, mat, col, parent=None, segs=22, uv=0.55):
    bm = bmesh.new()
    for i in range(segs):
        a0 = math.pi * i / segs
        a1 = math.pi * (i + 1) / segs
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        vf0 = bm.verts.new((c0 * r_in, y_front, z_spring + s0 * r_in))
        vf1 = bm.verts.new((c1 * r_in, y_front, z_spring + s1 * r_in))
        vf2 = bm.verts.new((c1 * r_out, y_front, z_spring + s1 * r_out))
        vf3 = bm.verts.new((c0 * r_out, y_front, z_spring + s0 * r_out))
        vb0 = bm.verts.new((c0 * r_in, y_back, z_spring + s0 * r_in))
        vb1 = bm.verts.new((c1 * r_in, y_back, z_spring + s1 * r_in))
        vb2 = bm.verts.new((c1 * r_out, y_back, z_spring + s1 * r_out))
        vb3 = bm.verts.new((c0 * r_out, y_back, z_spring + s0 * r_out))
        bm.faces.new((vf0, vf1, vf2, vf3))
        bm.faces.new((vb1, vb0, vb3, vb2))
        bm.faces.new((vf0, vb0, vb1, vf1))
        bm.faces.new((vf3, vf2, vb2, vb3))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = lib.finalize(name, bm, (0, 0, 0), mat, col, smooth=False, uv=uv)
    if parent is not None:
        obj.parent = parent
    return obj

# ==============================================================================
# 1. VAST 26m WIDE x 66m DEEP SUNKEN FLOOR + RAZOR-CLEAN BRONZE-RIMMED OBSIDIAN POOL
# ==============================================================================
HALL_HW = 13.0   # 26m wide between West & East arcade facades!
POOL_X1, POOL_X2 = -3.15, 3.15
POOL_Y1, POOL_Y2 = 7.5, 48.0

# Fine 0.78m x 0.72m 3D beveled wet mossy flagstones -> massive architectural scale!
rng_fl = random.Random(508)
bm_fl = bmesh.new()
tw, th = 0.78, 0.72
y = -4.0
row = 0
while y < 60.0:
    x = -14.2 - (tw * 0.5 if row % 2 else 0.0)
    while x < 14.2:
        cx, cy = x + tw * 0.5, y + th * 0.5
        # Leave clean margin INSIDE the bronze coping so zero tile corners poke into the pool!
        in_pool = (POOL_X1 - 0.35 < cx < POOL_X2 + 0.35) and (POOL_Y1 - 0.35 < cy < POOL_Y2 + 0.35)
        if not in_pool:
            jw = tw * rng_fl.uniform(0.955, 0.985)
            jh = th * rng_fl.uniform(0.955, 0.985)
            tz = rng_fl.uniform(-0.007, 0.012)
            m = Matrix.Translation((cx, cy, -0.05 + tz)) @ Matrix.Diagonal((jw, jh, 0.10, 1.0))
            bmesh.ops.create_cube(bm_fl, size=1.0, matrix=m)
        x += tw
    y += th
    row += 1
bmesh.ops.bevel(bm_fl, geom=bm_fl.edges[:], offset=0.015, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("H05_FlagstoneFloor", bm_fl, (0, 0, 0), mats["floor"], col_arch, uv=0.68)

# Sub-beds & deep dark basin walls
lib.add_bevel_box("H05_SubBedL", -15.5, POOL_X1, -6.0, 62.0, -0.18, -0.04, mats["ceiling"], col_arch, 0.0)
lib.add_bevel_box("H05_SubBedR", POOL_X2, 15.5, -6.0, 62.0, -0.18, -0.04, mats["ceiling"], col_arch, 0.0)
lib.add_bevel_box("H05_SubBedS", POOL_X1, POOL_X2, -6.0, POOL_Y1, -0.18, -0.04, mats["ceiling"], col_arch, 0.0)
lib.add_bevel_box("H05_SubBedN", POOL_X1, POOL_X2, POOL_Y2, 62.0, -0.18, -0.04, mats["ceiling"], col_arch, 0.0)
lib.add_bevel_box("Pool_BasinBottom", POOL_X1 - 0.2, POOL_X2 + 0.2, POOL_Y1 - 0.2, POOL_Y2 + 0.2, -1.8, -1.6, mats["ceiling"], col_arch, 0.0)
lib.add_bevel_box("Pool_WallL", POOL_X1 - 0.25, POOL_X1, POOL_Y1, POOL_Y2, -1.6, 0.04, mats["ceiling"], col_arch, 0.0)
lib.add_bevel_box("Pool_WallR", POOL_X2, POOL_X2 + 0.25, POOL_Y1, POOL_Y2, -1.6, 0.04, mats["ceiling"], col_arch, 0.0)
lib.add_bevel_box("Pool_WallS", POOL_X1, POOL_X2, POOL_Y1 - 0.25, POOL_Y1, -1.6, 0.04, mats["ceiling"], col_arch, 0.0)
lib.add_bevel_box("Pool_WallN", POOL_X1, POOL_X2, POOL_Y2, POOL_Y2 + 0.25, -1.6, 0.04, mats["ceiling"], col_arch, 0.0)

# Razor-clean wide oxidized verdigris bronze coping curb (completely bridges flagstones with ZERO gaps or notches!)
lib.add_bevel_box("Pool_BronzeCurbL", POOL_X1 - 0.78, POOL_X1 + 0.04, POOL_Y1 - 0.78, POOL_Y2 + 0.78, -0.02, 0.11, mats["gate_bronze"], col_arch, 0.02)
lib.add_bevel_box("Pool_BronzeCurbR", POOL_X2 - 0.04, POOL_X2 + 0.78, POOL_Y1 - 0.78, POOL_Y2 + 0.78, -0.02, 0.11, mats["gate_bronze"], col_arch, 0.02)
lib.add_bevel_box("Pool_BronzeCurbS", POOL_X1 - 0.04, POOL_X2 + 0.04, POOL_Y1 - 0.78, POOL_Y1 + 0.04, -0.02, 0.11, mats["gate_bronze"], col_arch, 0.02)
lib.add_bevel_box("Pool_BronzeCurbN", POOL_X1 - 0.04, POOL_X2 + 0.04, POOL_Y2 - 0.04, POOL_Y2 + 0.78, -0.02, 0.11, mats["gate_bronze"], col_arch, 0.02)

# Deep obsidian-emerald reflective water plane
lib.add_bevel_box("Pool_WaterPlane", POOL_X1, POOL_X2, POOL_Y1, POOL_Y2, -0.22, -0.14, mats["pool_water"], col_arch, 0.0)

# ==============================================================================
# 2. FOREGROUND ELEVATED CARVED STONE TERRACE + DESCENDING STAIRS & PARAPET NEWELS
# ==============================================================================
# ==============================================================================
# 2. FOREGROUND ELEVATED CARVED TERRACE + EXACT V-SHAPED DESCENDING STAIR BALUSTRADES & TALL CORNER NEWELS!
#    Matches H05 reference 1:1: tall corner newel piers right at bottom-left/right corners (X=±5.8, Y=-1.6),
#    steeply descending balustrades angling down-and-inward to lower newels at (X=±4.2, Y=+4.2)!
# ==============================================================================
lib.add_bevel_box("ForeTerrace_Slab", -13.5, 13.5, -10.5, -1.8, 0.0, 2.2, mats["ashlar"], col_arch, 0.03)
add_3d_relief_panel("ForeTerrace_CarvedThreshold", -6.5, 6.5, -2.55, -1.75, 2.08, 2.26, mats["relief_cold"], col_arch, disp_strength=0.048, subdiv_levels=3, uv=0.65)

bm_fs = bmesh.new()
n_fsteps = 11
for si in range(n_fsteps):
    sy0 = -1.8 + si * (6.0 / n_fsteps)
    sz1 = 2.2 * (1.0 - (si + 0.5) / n_fsteps)
    m = Matrix.Translation((0.0, sy0 + 0.28, sz1 * 0.5)) @ Matrix.Diagonal((10.8, 0.58, sz1, 1.0))
    bmesh.ops.create_cube(bm_fs, size=1.0, matrix=m)
bmesh.ops.bevel(bm_fs, geom=bm_fs.edges[:], offset=0.018, segments=1, affect='EDGES', clamp_overlap=True)
lib.finalize("ForeTerrace_Steps", bm_fs, (0, 0, 0), mats["ashlar"], col_arch, uv=0.55)

for sgn in (-1, 1):
    # Tall bold carved square corner piers framing bottom-left & bottom-right corners (exact H05 reference!)
    lib.add_bevel_box("ForeNewel_Top", sgn * 5.6 - 0.65, sgn * 5.6 + 0.65, -2.4, -1.1, 0.0, 3.05, mats["relief_cold"], col_arch, 0.035)
    lib.add_bevel_box("ForeNewel_TopCap", sgn * 5.6 - 0.78, sgn * 5.6 + 0.78, -2.52, -0.98, 3.02, 3.30, mats["relief_cold"], col_arch, 0.03)
    # Lower stair-foot carved square newel posts flanking the wide descending stair opening!
    lib.add_bevel_box("ForeNewel_Bot", sgn * 4.3 - 0.46, sgn * 4.3 + 0.46, 3.8, 4.7, 0.0, 1.38, mats["relief_cold"], col_arch, 0.03)
    lib.add_bevel_box("ForeNewel_BotCap", sgn * 4.3 - 0.56, sgn * 4.3 + 0.56, 3.70, 4.80, 1.35, 1.56, mats["relief_cold"], col_arch, 0.025)
    # Steeply sloping solid masonry balustrade descending cleanly from top outer pier (X=±5.4, Y=-1.4, Z=2.7) to lower inner pier (X=±4.3, Y=+4.1, Z=1.1)!
    p_top = Vector((sgn * 5.45, -1.35, 2.72))
    p_bot = Vector((sgn * 4.35, 4.15, 1.08))
    mid = (p_top + p_bot) * 0.5
    d = p_bot - p_top
    bm_p = bmesh.new()
    bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Diagonal((0.46, d.length, 2.45, 1.0)))
    bmesh.ops.bevel(bm_p, geom=bm_p.edges[:], offset=0.022, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("ForeParapet_Wall", bm_p, (mid.x, mid.y, mid.z - 1.10), mats["ashlar"], col_arch, rot=(math.atan2(d.z, d.y), 0, -math.atan2(d.x, d.y)), uv=0.55)
    bm_pc = bmesh.new()
    bmesh.ops.create_cube(bm_pc, size=1.0, matrix=Matrix.Diagonal((0.64, d.length + 0.12, 0.24, 1.0)))
    bmesh.ops.bevel(bm_pc, geom=bm_pc.edges[:], offset=0.025, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("ForeParapet_Cap", bm_pc, (mid.x, mid.y, mid.z + 0.18), mats["relief_cold"], col_arch, rot=(math.atan2(d.z, d.y), 0, -math.atan2(d.x, d.y)), uv=0.65)

# ==============================================================================
# 3. TOWERING 3-TIER SYMMETRICAL SEMICIRCULAR ARCADES (9 BAYS DEEP ALONG X = ±13.0m!)
# ==============================================================================
def add_h05_arcade_bay(side, cy, width=6.4, depth=4.6, high_relief=False):
    cx = side * HALL_HW
    rot_z = math.radians(90.0) if side < 0 else math.radians(-90.0)
    root = bpy.data.objects.new(f"H05_Bay_{side}_{int(cy)}", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0.0, 0.0, rot_z)
    col_arch.objects.link(root)

    def p(o):
        if o is not None:
            o.parent = root
        return o

    hw = width * 0.5
    ar = hw * 0.62

    for ti, z0 in enumerate((0.0, 6.4)):
        h = 6.4
        z_spr = z0 + h - ar - 0.95
        p(lib.add_bevel_box("PierL", -hw, -ar, -0.35, depth, z0, z_spr + 0.04, mats["ashlar"], col_arch, 0.025))
        p(lib.add_bevel_box("PierR", ar, hw, -0.35, depth, z0, z_spr + 0.04, mats["ashlar"], col_arch, 0.025))
        p(lib.add_bevel_box("PilL", -hw - 0.14, -ar - 0.18, -0.68, -0.24, z0, z0 + h - 0.42, mats["relief_cold"], col_arch, 0.028))
        p(lib.add_bevel_box("PilR", ar + 0.18, hw + 0.14, -0.68, -0.24, z0, z0 + h - 0.42, mats["relief_cold"], col_arch, 0.028))
        # Dark antique inlaid Qin bronze meander key-fret bands (回纹古铜带)
        p(lib.add_bevel_box("BronzeBandL", -hw - 0.18, -ar - 0.14, -0.74, -0.22, z0 + h - 0.98, z0 + h - 0.64, mats["meander_bronze"], col_arch, 0.015))
        p(lib.add_bevel_box("BronzeBandR", ar + 0.14, hw + 0.18, -0.74, -0.22, z0 + h - 0.98, z0 + h - 0.64, mats["meander_bronze"], col_arch, 0.015))

        if high_relief and ti == 0:
            add_3d_relief_panel("PilReliefL", -hw - 0.10, -ar - 0.22, -0.76, -0.64, z0 + 0.8, z0 + h - 1.1, mats["relief_cold"], col_arch, disp_strength=0.045, subdiv_levels=2, uv=0.65, parent=root)
            add_3d_relief_panel("PilReliefR", ar + 0.22, hw + 0.10, -0.76, -0.64, z0 + 0.8, z0 + h - 1.1, mats["relief_cold"], col_arch, disp_strength=0.045, subdiv_levels=2, uv=0.65, parent=root)

        build_smooth_arch_spandrel(f"Spandrel_T{ti}", hw, ar, z_spr, z0 + h - 0.40, -0.35, depth, mats["ashlar"], col_arch, parent=root, segs=22, uv=0.45)
        build_smooth_archivolt(f"Archivolt_T{ti}", ar - 0.02, ar + 0.36, z_spr, -0.58, -0.22, mats["relief_cold"], col_arch, parent=root, segs=22, uv=0.55)

        p(lib.add_bevel_box("Cornice", -hw - 0.20, hw + 0.20, -0.90, 0.30, z0 + h - 0.44, z0 + h + 0.06, mats["relief_cold"], col_arch, 0.03))
        p(lib.add_bevel_box("BackWall", -hw - 0.2, hw + 0.2, depth - 0.4, depth + 0.4, z0, z0 + h, mats["ceiling"], col_arch, 0.0))
        p(lib.add_bevel_box("TierFloor", -hw, hw, -0.4, depth, z0 - 0.22, z0, mats["ashlar"], col_arch, 0.0))

        if ti == 1:
            p(lib.add_bevel_box("Rail2_Base", -ar - 0.06, ar + 0.06, -0.38, 0.08, z0, z0 + 0.22, mats["relief_cold"], col_arch, 0.02))
            p(lib.add_bevel_box("Rail2_Top", -ar - 0.10, ar + 0.10, -0.44, 0.12, z0 + 0.96, z0 + 1.18, mats["relief_cold"], col_arch, 0.025))
            for bi in range(9):
                bu = -ar + 0.22 + bi * ((2 * ar - 0.44) / 8.0)
                p(lib.add_bevel_box("Rail2_Bal", bu - 0.06, bu + 0.06, -0.28, -0.02, z0 + 0.22, z0 + 0.96, mats["ashlar"], col_arch, 0.012))

    # TIER 3 (Z = 12.8 .. 27.5m): Open upper balustrade + towering cathedral roof piers!
    z3 = 12.8
    p(lib.add_bevel_box("Rail3_Base", -hw, hw, -0.48, 0.25, z3, z3 + 0.35, mats["relief_cold"], col_arch, 0.02))
    p(lib.add_bevel_box("Rail3_Top", -hw, hw, -0.54, 0.30, z3 + 1.15, z3 + 1.42, mats["relief_cold"], col_arch, 0.025))
    for bi in range(11):
        bu = -hw + 0.28 + bi * ((width - 0.56) / 10.0)
        p(lib.add_bevel_box("Rail3_Bal", bu - 0.07, bu + 0.07, -0.36, 0.05, z3 + 0.35, z3 + 1.15, mats["ashlar"], col_arch, 0.012))
    p(lib.add_bevel_box("UpperPierL", -hw, -hw + 1.15, -0.45, 2.4, z3, 27.8, mats["ashlar"], col_arch, 0.03))
    p(lib.add_bevel_box("UpperPierR", hw - 1.15, hw, -0.45, 2.4, z3, 27.8, mats["ashlar"], col_arch, 0.03))
    p(lib.add_bevel_box("UpperBackWall", -hw - 0.2, hw + 0.2, depth - 0.4, depth + 0.4, z3, 27.8, mats["ceiling"], col_arch, 0.0))

bay_ys = [-1.6, 4.8, 11.2, 17.6, 24.0, 30.4, 36.8, 43.2, 49.6]
for bi, by in enumerate(bay_ys):
    add_h05_arcade_bay(-1, by, high_relief=(bi < 3))
    add_h05_arcade_bay(+1, by, high_relief=(bi < 3))

# Subtle warm golden interior sconce glow inside the 2nd-tier side arches
for sx in (-15.0, 15.0):
    for sy in (4.8, 11.2, 24.0, 36.8):
        ld_a = bpy.data.lights.new(f"AlcoveWarm_{int(sx)}_{int(sy)}", type='POINT')
        ld_a.energy = 720.0
        ld_a.color = (1.0, 0.46, 0.12)
        ld_a.shadow_soft_size = 0.55
        lo_a = bpy.data.objects.new(ld_a.name, ld_a)
        lo_a.location = (sx, sy, 8.6)
        lo_a.visible_glossy = False
        col_lgt.objects.link(lo_a)

# ==============================================================================
# 4. GRACEFUL SLENDER HIGH STONE ARCH SKYBRIDGE (Y = 23.8..27.4, SPANNING 26m!)
# ==============================================================================
BR_Y1, BR_Y2 = 23.8, 27.4
BR_R = 17.2
BR_ZC = 0.60   # At x=±13.0: z = 0.60 + sqrt(17.2^2 - 13.0^2) = 11.86m; at crown x=0: z = 17.80m!

def build_skybridge_arch():
    segs = 38
    bm = bmesh.new()
    for i in range(segs):
        t0, t1 = i / segs, (i + 1) / segs
        x0 = -13.2 + t0 * 26.4
        x1 = -13.2 + t1 * 26.4
        z_in0 = BR_ZC + math.sqrt(max(1.0, BR_R * BR_R - x0 * x0))
        z_in1 = BR_ZC + math.sqrt(max(1.0, BR_R * BR_R - x1 * x1))
        # Slender graceful arch deck (crown z=19.25m -> only 1.45m thick at crown!)
        z_top0 = 19.25 - 4.75 * ((x0 / 13.2) ** 2)
        z_top1 = 19.25 - 4.75 * ((x1 / 13.2) ** 2)
        v = [
            bm.verts.new((x0, BR_Y1, z_in0)), bm.verts.new((x1, BR_Y1, z_in1)),
            bm.verts.new((x1, BR_Y1, z_top1)), bm.verts.new((x0, BR_Y1, z_top0)),
            bm.verts.new((x0, BR_Y2, z_in0)), bm.verts.new((x1, BR_Y2, z_in1)),
            bm.verts.new((x1, BR_Y2, z_top1)), bm.verts.new((x0, BR_Y2, z_top0)),
        ]
        bm.faces.new((v[0], v[1], v[2], v[3]))
        bm.faces.new((v[5], v[4], v[7], v[6]))
        bm.faces.new((v[0], v[4], v[5], v[1]))
        bm.faces.new((v[3], v[2], v[6], v[7]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize("Skybridge_MainArch", bm, (0, 0, 0), mats["ashlar"], col_arch, smooth=False, uv=0.45)

    # Continuous smooth molded archivolt ribs (exact -ang around Y!)
    bm_m = bmesh.new()
    for by_f in (BR_Y1 - 0.18, BR_Y2 + 0.18):
        for i in range(segs):
            t0, t1 = i / segs, (i + 1) / segs
            x0 = -13.2 + t0 * 26.4
            x1 = -13.2 + t1 * 26.4
            z0 = BR_ZC + math.sqrt(max(1.0, BR_R * BR_R - x0 * x0))
            z1 = BR_ZC + math.sqrt(max(1.0, BR_R * BR_R - x1 * x1))
            xm, zm = (x0 + x1) * 0.5, (z0 + z1) * 0.5 + 0.34
            ang = math.atan2(z1 - z0, x1 - x0)
            seg_l = math.hypot(x1 - x0, z1 - z0) + 0.06
            m = Matrix.Translation((xm, by_f, zm)) @ Matrix.Rotation(-ang, 4, 'Y') @ Matrix.Diagonal((seg_l, 0.36, 0.64, 1.0))
            bmesh.ops.create_cube(bm_m, size=1.0, matrix=m)
    bmesh.ops.bevel(bm_m, geom=bm_m.edges[:], offset=0.02, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Skybridge_ArchMolding", bm_m, (0, 0, 0), mats["relief_cold"], col_arch, uv=0.55)

    # Graceful curved open-baluster parapet + carved finial posts (望柱)
    bm_r = bmesh.new()
    for by_r in (BR_Y1 + 0.18, BR_Y2 - 0.18):
        for i in range(32):
            t0, t1 = i / 32.0, (i + 1) / 32.0
            x0, x1 = -13.0 + t0 * 26.0, -13.0 + t1 * 26.0
            z0 = 19.25 - 4.75 * ((x0 / 13.2) ** 2)
            z1 = 19.25 - 4.75 * ((x1 / 13.2) ** 2)
            xm, zm = (x0 + x1) * 0.5, (z0 + z1) * 0.5
            ang = math.atan2(z1 - z0, x1 - x0)
            seg_l = math.hypot(x1 - x0, z1 - z0) + 0.05
            bmesh.ops.create_cube(bm_r, size=1.0, matrix=Matrix.Translation((xm, by_r, zm + 1.15)) @ Matrix.Rotation(-ang, 4, 'Y') @ Matrix.Diagonal((seg_l, 0.32, 0.20, 1.0)))
            bmesh.ops.create_cube(bm_r, size=1.0, matrix=Matrix.Translation((xm, by_r, zm + 0.14)) @ Matrix.Rotation(-ang, 4, 'Y') @ Matrix.Diagonal((seg_l, 0.28, 0.22, 1.0)))
            is_post = (i % 4 == 0)
            ph = 1.50 if is_post else 0.94
            pw = 0.24 if is_post else 0.12
            bmesh.ops.create_cube(bm_r, size=1.0, matrix=Matrix.Translation((x0, by_r, z0 + ph * 0.5 + 0.12)) @ Matrix.Diagonal((pw, 0.26 if is_post else 0.15, ph, 1.0)))
    bmesh.ops.bevel(bm_r, geom=bm_r.edges[:], offset=0.015, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Skybridge_Balustrade", bm_r, (0, 0, 0), mats["relief_cold"], col_arch, uv=0.55)

build_skybridge_arch()

# ==============================================================================
# 5. COLOSSAL DETAILED DISTANT VERDIGRIS BRONZE IMPERIAL GATE (Y = 55.0, 12m x 16.5m!)
# ==============================================================================
GY = 55.0
lib.add_bevel_box("NorthWall_L", -16.0, -6.2, GY - 0.6, GY + 1.5, 0.0, 28.0, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("NorthWall_R", 6.2, 16.0, GY - 0.6, GY + 1.5, 0.0, 28.0, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("NorthWall_Top", -6.4, 6.4, GY - 0.6, GY + 1.5, 16.5, 28.0, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("NorthGate_Lintel", -7.2, 7.2, GY - 1.4, GY + 1.2, 16.2, 17.8, mats["relief_cold"], col_arch, 0.04)

# Detailed twin verdigris bronze doors with recessed coffered panels, 3D Qin reliefs & hollow ring knockers!
for sgn in (-1, 1):
    x1 = -6.0 if sgn < 0 else 0.10
    x2 = -0.10 if sgn < 0 else 6.0
    lib.add_bevel_box(f"BronzeGate_Leaf_{sgn}", x1, x2, GY - 0.15, GY + 0.45, 0.0, 16.3, mats["gate_bronze"], col_prop, 0.03)
    # Recessed sculpted 3D relief panels (4 stacked imperial tiers per leaf!)
    for pz0, pz1 in ((1.0, 4.4), (5.0, 8.4), (9.0, 12.2), (12.8, 15.6)):
        add_3d_relief_panel(f"Gate_Panel_{sgn}_{int(pz0)}", x1 + 0.55, x2 - 0.55, GY - 0.34, GY - 0.12, pz0, pz1, mats["gate_bronze"], col_prop, disp_strength=0.14, subdiv_levels=3, uv=0.55)
    # Heavy bronze vertical stiles & horizontal crossbars
    for vx in (x1 + 0.25, x2 - 0.25):
        lib.add_bevel_box("Gate_Stile", vx - 0.22, vx + 0.22, GY - 0.44, GY - 0.12, 0.0, 16.3, mats["bronze_verd"], col_prop, 0.02)
    for rz in (0.6, 4.7, 8.7, 12.5, 15.9):
        lib.add_bevel_box("Gate_CrossRail", x1, x2, GY - 0.46, GY - 0.12, rz - 0.24, rz + 0.24, mats["bronze_verd"], col_prop, 0.02)
    # True HOLLOW bronze ring knocker (铺首衔环) instead of solid flat disc!
    bm_rk = bmesh.new()
    segs_r = 24
    for i in range(segs_r):
        a0, a1 = math.tau * i / segs_r, math.tau * (i + 1) / segs_r
        r_m = 0.62
        xm0, zm0 = math.cos(a0) * r_m, math.sin(a0) * r_m
        xm1, zm1 = math.cos(a1) * r_m, math.sin(a1) * r_m
        seg_v = Vector((xm1 - xm0, 0.0, zm1 - zm0))
        q = seg_v.to_track_quat('Z', 'Y')
        m = Matrix.Translation(((xm0 + xm1) * 0.5, 0.0, (zm0 + zm1) * 0.5)) @ q.to_matrix().to_4x4()
        bmesh.ops.create_cone(bm_rk, cap_ends=True, segments=8, radius1=0.09, radius2=0.09, depth=seg_v.length + 0.03, matrix=m)
    lib.finalize("Gate_HollowRing", bm_rk, (sgn * 1.15, GY - 0.52, 5.2), mats["bronze_verd"], col_prop, smooth=True)

# Flanking giant vertical forged iron chains descending beside the distant bronze gate!
for sgn in (-1, 1):
    bm_ch = bmesh.new()
    for zi in range(52):
        zz = 0.5 + zi * 0.42
        bmesh.ops.create_cube(bm_ch, size=1.0, matrix=Matrix.Translation((sgn * 7.6, GY - 1.8, zz)) @ Matrix.Diagonal((0.18 if zi % 2 == 0 else 0.07, 0.07 if zi % 2 == 0 else 0.18, 0.44, 1.0)))
    lib.finalize(f"Gate_IronChain_{sgn}", bm_ch, (0, 0, 0), mats["iron"], col_prop)

lib.add_bevel_box("SouthWall_Back", -18.0, 18.0, -13.0, -11.5, 0.0, 28.5, mats["ashlar"], col_arch, 0.0)

# ==============================================================================
# 6. HIGH 27.5m COFFERED CEILING WITH 5 CRISP HORIZONTAL CYAN SKYLIGHT STRIPS!
# ==============================================================================
lib.add_bevel_box("Ceil_SlabL", -17.0, -3.6, -11.5, 57.0, 27.0, 28.2, mats["ceiling"], col_arch, 0.0)
lib.add_bevel_box("Ceil_SlabR", 3.6, 17.0, -11.5, 57.0, 27.0, 28.2, mats["ceiling"], col_arch, 0.0)
for cy_b in range(-8, 58, 5):
    lib.add_bevel_box("Ceil_TransBeam", -15.0, 15.0, cy_b - 0.55, cy_b + 0.55, 26.0, 27.2, mats["ashlar"], col_arch, 0.03)
for cx_b in (-3.6, 3.6, -9.2, 9.2):
    lib.add_bevel_box("Ceil_LongBeam", cx_b - 0.48, cx_b + 0.48, -11.5, 57.0, 26.0, 27.2, mats["ashlar"], col_arch, 0.03)

# 5 crisp horizontal cyan skylight strips cleanly visible right above the skybridge!
for sy_sky in (19.5, 24.5, 29.5, 34.5, 39.5):
    lib.add_bevel_box("SkyStrip_Glow", -3.2, 3.2, sy_sky - 1.60, sy_sky + 1.60, 27.1, 27.4, mats["skylight"], col_arch, 0.0)

# ==============================================================================
# 7. HERO SYMMETRICAL PROPS: CHARCOAL TATTERED BANNERS, CURVED-BLADE HALBERDS, MATTE URNS & 4 BRAZIERS
# ==============================================================================
def add_imperial_banner(x, y, z_top, width=1.45, height=6.4):
    lib.add_bevel_box("Banner_Bar", x - 0.14, x + 0.14, y - width * 0.60, y + width * 0.60, z_top - 0.08, z_top + 0.08, mats["bronze_gold"], col_prop, 0.01)
    bm = bmesh.new()
    cols, rows = 16, 16
    verts = []
    for r in range(rows + 1):
        tr = r / rows
        row_v = []
        for c in range(cols + 1):
            tc = c / cols
            by = (tc - 0.5) * width
            # Deep vertical fabric pleats (cloth folds catching subtle rim light!) + 4-prong tattered bottom!
            pleat = math.sin(tc * math.pi * 6.0) * 0.075 * (0.35 + 0.65 * tr)
            tatter = 0.0 if r < rows - 1 else (-1.30 * abs(math.sin(tc * math.pi * 4.0)) * (1.0 if r == rows else 0.45))
            bz = z_top - tr * height + tatter
            bx = x + pleat + math.sin(tr * math.pi * 2.0) * 0.04
            row_v.append(bm.verts.new((bx, y + by, bz)))
        verts.append(row_v)
    for r in range(rows):
        for c in range(cols):
            bm.faces.new((verts[r][c], verts[r][c + 1], verts[r + 1][c + 1], verts[r + 1][c]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize("ImperialBanner", bm, (0, 0, 0), mats["banner"], col_prop, smooth=True)
    lib.add_bevel_box("Banner_Emblem", x - 0.11, x + 0.11, y - 0.26, y + 0.26, z_top - 2.6, z_top - 1.9, mats["bronze_gold"], col_prop, 0.005)

# Sleek pleated foreground corner banners (framing top-left & top-right cleanly like H05 reference!) + hanging iron chains behind them
for sgn in (-1, 1):
    add_imperial_banner(sgn * 8.6, 0.8, 12.6, width=1.25, height=6.4)
    add_imperial_banner(sgn * 11.4, 14.4, 12.4, width=1.55, height=6.0)
    add_imperial_banner(sgn * 11.4, 30.4, 12.4, width=1.50, height=5.6)
    add_imperial_banner(sgn * 11.4, 43.2, 12.4, width=1.45, height=5.2)
    # Heavy vertical forged iron chain hanging directly behind each foreground corner banner!
    bm_fc = bmesh.new()
    for zi in range(28):
        zz = 1.6 + zi * 0.38
        bmesh.ops.create_cube(bm_fc, size=1.0, matrix=Matrix.Translation((sgn * 10.2, 1.4, zz)) @ Matrix.Diagonal((0.14 if zi % 2 == 0 else 0.05, 0.05 if zi % 2 == 0 else 0.14, 0.40, 1.0)))
    lib.finalize(f"ForeBanner_Chain_{sgn}", bm_fc, (0, 0, 0), mats["iron"], col_prop)

# Sleek, razor-thin authentic Qin bronze halberds (戟/钺) on dark timber racks (ZERO chunky thick gold boxes!)
def add_halberd_rack(x, y):
    lib.add_bevel_box("Rack_RailB", x - 0.14, x + 0.14, y - 1.10, y + 1.10, 0.0, 0.18, mats["iron"], col_prop, 0.015)
    lib.add_bevel_box("Rack_RailM", x - 0.07, x + 0.07, y - 1.10, y + 1.10, 1.00, 1.12, mats["iron"], col_prop, 0.01)
    for py in (y - 1.02, y + 1.02):
        lib.add_bevel_box("Rack_Post", x - 0.09, x + 0.09, py - 0.08, py + 0.08, 0.0, 1.45, mats["iron"], col_prop, 0.01)
    for hy in (y - 0.52, y + 0.48):
        bm_s = bmesh.new()
        bmesh.ops.create_cone(bm_s, cap_ends=True, segments=8, radius1=0.024, radius2=0.020, depth=3.1)
        lib.finalize("Halberd_Shaft", bm_s, (x, hy, 1.55), mats["iron"], col_prop, smooth=True)
        # Razor-thin 1.5cm sculpted bronze spear tip + slender crescent dagger-axe blade!
        bm_b = bmesh.new()
        bmesh.ops.create_cone(bm_b, cap_ends=True, segments=4, radius1=0.055, radius2=0.004, depth=0.62, matrix=Matrix.Translation((0, 0, 3.35)))
        # Thin curved crescent axe blade on outer side + sharp dagger-prong on inner side
        bmesh.ops.create_cube(bm_b, size=1.0, matrix=Matrix.Translation((0, 0.18, 2.82)) @ Matrix.Rotation(math.radians(14), 4, 'X') @ Matrix.Diagonal((0.016, 0.34, 0.24, 1.0)))
        bmesh.ops.create_cone(bm_b, cap_ends=True, segments=4, radius1=0.05, radius2=0.005, depth=0.38, matrix=Matrix.Translation((0, -0.18, 2.86)) @ Matrix.Rotation(math.radians(-90), 4, 'X'))
        lib.finalize("Halberd_BronzeHead", bm_b, (x, hy, 0.0), mats["bronze_gold"], col_prop, smooth=False)

add_halberd_rack(-10.8, 6.2)
add_halberd_rack(10.8, 6.2)

# Detailed dark weathered stone/verdigris acoustic urns with raised shoulder collar ribs & rolled lip!
def add_giant_urn(x, y, scale=1.0):
    bm = bmesh.new()
    segs = 24
    prof = [(0.0, 0.52), (0.14, 0.80), (0.42, 1.00), (0.52, 1.04), (0.56, 1.00), (0.74, 0.90), (0.80, 0.94), (0.85, 0.62), (0.94, 0.72), (1.0, 0.66)]
    h = 2.08 * scale
    r = 0.88 * scale
    rings = [[bm.verts.new((math.cos(j * math.tau / segs) * r * rr, math.sin(j * math.tau / segs) * r * rr, t * h)) for j in range(segs)] for t, rr in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize("GiantQinUrn", bm, (x, y, 0.0), mats["urn"], col_prop, smooth=True, uv=0.55)

for sgn in (-1, 1):
    add_giant_urn(sgn * 10.2, 13.8, scale=0.98)
    add_giant_urn(sgn * 10.4, 24.5, scale=0.92)
    add_giant_urn(sgn * 10.2, 43.0, scale=0.90)

# 4 Heavy Imperial Bronze Ding Braziers positioned slightly forward of urns so urns catch subtle fiery rim glow!
lib.add_hero_brazier(-7.4, 10.2, 0.0, mats, col_prop, col_lgt, scale=0.88, energy=3200.0)
lib.add_hero_brazier(7.4, 10.2, 0.0, mats, col_prop, col_lgt, scale=0.88, energy=3200.0)
lib.add_hero_brazier(-7.6, 38.0, 0.0, mats, col_prop, col_lgt, scale=0.66, energy=2200.0)
lib.add_hero_brazier(7.6, 38.0, 0.0, mats, col_prop, col_lgt, scale=0.66, energy=2200.0)
# Enable glossy specular streaks on brazier firelights so wet flagstones reflect gorgeous golden fire puddles!
for obj_l in col_lgt.objects:
    if obj_l.type == 'LIGHT' and 'Brazier' in obj_l.name:
        obj_l.visible_glossy = True

# Scattered mossy stone rubble near foreground arcade bases
def add_rubble_pile(cx, cy, count=22, spread=1.6, seed=7):
    rng = random.Random(seed)
    bm = bmesh.new()
    for _ in range(count):
        rx = cx + rng.uniform(-spread, spread)
        ry = cy + rng.uniform(-spread * 0.8, spread * 0.8)
        sx, sy, sz = rng.uniform(0.18, 0.50), rng.uniform(0.14, 0.40), rng.uniform(0.08, 0.24)
        m = (Matrix.Translation((rx, ry, sz * 0.45))
             @ Matrix.Rotation(rng.uniform(-0.28, 0.28), 4, 'X')
             @ Matrix.Rotation(rng.uniform(-0.28, 0.28), 4, 'Y')
             @ Matrix.Rotation(rng.uniform(0, math.tau), 4, 'Z')
             @ Matrix.Diagonal((sx, sy, sz, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.015, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"RubblePile_{seed}", bm, (0, 0, 0), mats["ashlar"], col_prop, uv=0.55)

add_rubble_pile(-10.2, 8.8, count=24, spread=1.5, seed=501)
add_rubble_pile(10.2, 8.8, count=24, spread=1.5, seed=502)

# ==============================================================================
# 8. PURE PHYSICAL NATURAL LIGHTING (SKYLIGHT SHAFTS + DISTANT GATE MIST + 4-BOUNCE GI)
# ==============================================================================
for idx_s, sy_s in enumerate((3.0, 18.0, 31.0, 45.0)):
    ld_s = bpy.data.lights.new(f"SkyShaftSpot_{idx_s}", type='SPOT')
    ld_s.energy = 75000.0 if idx_s == 0 else (185000.0 if idx_s == 2 else 140000.0)
    ld_s.color = (0.46, 0.84, 1.0)
    ld_s.spot_size = math.radians(88.0)
    ld_s.spot_blend = 0.82
    ld_s.shadow_soft_size = 3.8
    lo_s = bpy.data.objects.new(ld_s.name, ld_s)
    lo_s.location = (0.0, sy_s, 26.2)
    lo_s.rotation_euler = (0.0, 0.0, 0.0)
    col_lgt.objects.link(lo_s)

# Soft atmospheric cyan mist bank right in front of the colossal distant bronze gate
bm_m = bmesh.new()
bmesh.ops.create_cube(bm_m, size=1.0, matrix=Matrix.Diagonal((22.0, 16.0, 18.0, 1.0)))
lib.finalize("Vol_GateMist", bm_m, (0.0, 48.0, 9.0), mats["mist_cloud"], col_lgt)

world = bpy.data.worlds.new("H05_v18_World")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
wbg = wnt.nodes.new("ShaderNodeBackground")
wbg.inputs["Color"].default_value = (0.015, 0.034, 0.046, 1.0)
wbg.inputs["Strength"].default_value = 0.14
wvol = wnt.nodes.new("ShaderNodeVolumeScatter")
wvol.inputs["Color"].default_value = (0.46, 0.84, 0.96, 1.0)
wvol.inputs["Density"].default_value = 0.0012
wvol.inputs["Anisotropy"].default_value = 0.76
wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])
wnt.links.new(wvol.outputs["Volume"], wout.inputs["Volume"])

scene.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == 'OPTIX')
    scene.cycles.device = 'GPU'
except Exception:
    scene.cycles.device = 'CPU'
print(f"V18_H05_DEVICE={scene.cycles.device}", flush=True)

scene.cycles.samples = 112
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 4
scene.cycles.glossy_bounces = 3
scene.cycles.transparent_max_bounces = 12
scene.cycles.volume_bounces = 0
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 96
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - High Contrast'

# EXACT ELEVATED TERRACE WIDE CAMERA (15.2mm) CAPTURING COLOSSAL 26x68x27.5m CANYON, FOREGROUND BANNERS & ALL 5 SKYLIGHTS!
cam_d = bpy.data.cameras.new("H05_HeroCam")
cam_d.lens = 15.2
cam_d.clip_end = 500.0
cam_o = bpy.data.objects.new("H05_HeroCam", cam_d)
col_lgt.objects.link(cam_o)
scene.camera = cam_o
cam_o.location = Vector((0.0, -5.8, 3.85))
cam_o.rotation_euler = (Vector((0.0, 28.0, 7.2)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()

try:
    bpy.ops.file.pack_all()
except Exception:
    pass
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"V18_H05_SAVED: {OUT_BLEND} | Objects={len(bpy.data.objects)}", flush=True)

scene.render.filepath = OUT_RENDER
bpy.ops.render.render(write_still=True)
print(f"V18_H05_DONE: {OUT_RENDER}", flush=True)
