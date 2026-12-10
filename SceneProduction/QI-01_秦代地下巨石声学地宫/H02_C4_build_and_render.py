# -*- coding: utf-8 -*-
"""
QI-01 v14.0 Scene 02/50: H02_C4_西司声署竹简律历库 (AAA Movie-Grade Relief, Materials, Table & Natural Lighting Overhaul)
- Monumental 22m x 22m x 12.5m imperial archive hall with dressed Qin blue-slate ashlar (larger course scale, zero cobble noise)
- Larger 1.04m x 0.90m 3D beveled wet mossy ancient flagstones (anti-glare wet sheen, rich moss crevices, zero white checkerboard)
- REAL 3D SUBSURF+DISPLACE carved Qin cloud-dragon relief panels on archway pilasters & hero scholar table!
- Hero Scholar Table matched 1:1 to H02 reference: exact angle/position, perpendicular flanged bronze scroll cases, brushes,
  unrolled 22-slip bamboo mat, 6-pipe bronze pitch rack, and warm tabletop fire bowl!
- All 5 visible towering 8.8m 5-tier archive alcoves densely packed with warm antique hollow bamboo scroll tubes,
  stepped-cap Qin stone tablets & flanged verdigris bronze canisters — all cleanly legible with balanced pure-physical GI!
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

OUT_BLEND = os.path.join(V12_DIR, "H02_C4_西司声署竹简律历库_v12.blend")
OUT_RENDER = os.path.join(V12_DIR, "H02_C4_西司声署竹简律历库_v12.jpg")
os.makedirs(V12_DIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

col_arch = bpy.data.collections.new("01_H02_Architecture")
col_prop = bpy.data.collections.new("02_H02_ArchiveProps")
col_lgt = bpy.data.collections.new("03_H02_Lighting")
for c in (col_arch, col_prop, col_lgt):
    scene.collection.children.link(c)

mats = lib.create_v12_materials()

# 1) v23.2 Fine weathered Qin blue-slate ashlar & monochrome carved Qin relief
mats["ashlar"] = lib.make_v23_qin_ashlar("H02_v23_QinAshlar", uv_scale=0.72, value=0.88, bump_str=0.76)

# 2) v23.2 Lush wet mossy flagstones (already configured with matte moss + wet puddle clearcoat in lib)

# 3) Warmer antique golden-ochre matte bamboo for shelves so hollow scrolls read crisply against dark blue-grey stone
for node in mats["bamboo_shelf"].node_tree.nodes:
    if node.type == 'BSDF_PRINCIPLED':
        node.inputs["Roughness"].default_value = 0.82
    elif node.type == 'VALTORGB':
        elems = node.color_ramp.elements
        if len(elems) >= 2:
            elems[0].color = (0.095, 0.062, 0.028, 1.0)
            elems[1].color = (0.285, 0.195, 0.082, 1.0)

# Load shared carved Qin cloud-dragon height texture for REAL 3D displaced relief panels!
RELIEF_TEX = bpy.data.textures.new("H02_QinReliefTex", type='IMAGE')
if os.path.exists(lib.TEX_REL):
    RELIEF_TEX.image = bpy.data.images.load(lib.TEX_REL, check_existing=True)
    RELIEF_TEX.image.colorspace_settings.name = 'Non-Color'
    RELIEF_TEX.extension = 'REPEAT'

def add_3d_relief_panel(name, x1, x2, y1, y2, z1, z2, mat, col, disp_strength=0.055, subdiv_levels=3, uv=0.45):
    obj = lib.add_bevel_box(name, x1, x2, y1, y2, z1, z2, mat, col, bevel=0.018, uv=uv)
    if obj is not None:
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
# 1. VAST 22m x 22m FLOOR WITH LARGER 1.04m x 0.90m 3D BEVELED WET MOSSY FLAGSTONES
# ==============================================================================
W = 22.0
lib.add_3d_flagstone_paving(-7.5, W + 0.4, -1.5, W + 0.4, 0.0, mats, col_arch, tile_w=1.04, tile_h=0.90)

lib.add_bevel_box("Wall_WestBack_S", -1.8, -1.1, -1.5, 8.2, 0.0, 12.6, mats["ashlar"], col_arch, 0.02)
lib.add_bevel_box("Wall_WestBack_N", -1.8, -1.1, 15.2, W + 0.6, 0.0, 12.6, mats["ashlar"], col_arch, 0.02)
lib.add_bevel_box("Wall_NorthBack", -1.5, W + 1.0, W + 1.0, W + 1.8, 0.0, 12.6, mats["ashlar"], col_arch, 0.02)
lib.add_bevel_box("Wall_EastBack", W + 1.0, W + 1.8, -1.5, W + 1.0, 0.0, 12.6, mats["ashlar"], col_arch, 0.02)
lib.add_bevel_box("Wall_South", -1.5, W + 1.2, -2.5, -1.5, 0.0, 12.6, mats["ashlar"], col_arch, 0.02)

# ==============================================================================
# 2. TOWERING 8.8m TALL 5-TIER RECESSED STONE ARCHIVE ALCOVES (WALL-TO-WALL DENSE!)
# ==============================================================================
def add_archive_bay(cx, cy, width, depth, facing='S', seed=1):
    rng = random.Random(seed)
    hw = width * 0.5

    def to_world(u, v, z):
        if facing == 'E':
            return (cx - v, cy + u, z)
        elif facing == 'S':
            return (cx + u, cy + v, z)
        else:
            return (cx + v, cy - u, z)

    rot_z = {'E': math.radians(-90), 'S': 0.0, 'W': math.radians(90)}[facing]

    def place_box(name, u1, u2, v1, v2, z1, z2, mat, col=col_arch, bevel=0.02):
        p1 = to_world(u1, v1, z1)
        p2 = to_world(u2, v2, z2)
        return lib.add_bevel_box(name, min(p1[0], p2[0]), max(p1[0], p2[0]),
                                 min(p1[1], p2[1]), max(p1[1], p2[1]),
                                 min(p1[2], p2[2]), max(p1[2], p2[2]), mat, col, bevel)

    # Carved dado plinth + molded cornice crown + jambs
    place_box("Shelf_Dado", -hw - 0.22, hw + 0.22, -0.24, depth, 0.0, 0.88, mats["relief"], col_arch, 0.03)
    place_box("Shelf_DadoCap", -hw - 0.28, hw + 0.28, -0.32, depth, 0.84, 0.98, mats["ashlar"], col_arch, 0.025)
    place_box("Shelf_Crown", -hw - 0.28, hw + 0.28, -0.30, depth, 8.65, 9.20, mats["relief"], col_arch, 0.035)
    place_box("Shelf_JambL", -hw - 0.24, -hw + 0.08, -0.18, depth, 0.88, 8.65, mats["ashlar"], col_arch, 0.025)
    place_box("Shelf_JambR", hw - 0.08, hw + 0.24, -0.18, depth, 0.88, 8.65, mats["ashlar"], col_arch, 0.025)

    tier_zs = [0.98, 2.48, 4.00, 5.52, 7.04]
    bm_bam = bmesh.new()
    bm_brz = bmesh.new()
    bm_tab = bmesh.new()

    for ti, tz in enumerate(tier_zs):
        if ti > 0:
            place_box("Shelf_Slab", -hw + 0.04, hw - 0.04, -0.12, depth, tz - 0.16, tz, mats["ashlar"], col_arch, 0.018)

        half_slots = [(-hw + 0.12, -0.04), (0.04, hw - 0.12)]
        pattern = [
            ('pyramid', 'pyramid'),
            ('tablets', 'pyramid'),
            ('bronze_h', 'tablets'),
            ('bronze_v', 'pyramid'),
            ('pyramid', 'bronze_h'),
        ][(ti + seed) % 5]

        for si, (ua, ub) in enumerate(half_slots):
            st = pattern[si]
            uc = (ua + ub) * 0.5
            sw = (ub - ua)

            if st == 'pyramid':
                # Densely packed 4-row pyramids of true hollow double-walled bamboo scroll tubes
                r_base = 0.095
                cols = max(5, int(sw / (r_base * 2.08)))
                for row in range(4):
                    n_row = max(2, cols - row)
                    for ci in range(n_row):
                        r = r_base * rng.uniform(0.86, 1.12)
                        u_pos = uc + (ci - (n_row - 1) * 0.5) * (r_base * 2.06) + rng.uniform(-0.014, 0.014)
                        z_pos = tz + r + row * (r_base * 1.74)
                        v_stagger = depth * rng.uniform(0.36, 0.54)
                        wx, wy, wz = to_world(u_pos, v_stagger, z_pos)
                        m_rot = (Matrix.Rotation(math.radians(90), 4, 'Y' if facing in ('E', 'W') else 'X')
                                 @ Matrix.Rotation(rng.uniform(-0.04, 0.04), 4, 'Z'))
                        lib.add_hollow_scroll_to_bm(bm_bam, Matrix.Translation((wx, wy, wz)) @ m_rot,
                                                    r_out=r, length=depth * rng.uniform(0.72, 0.88), segs=12)
            elif st == 'tablets':
                # Authentic Qin arched-shoulder stone law tablets (碑形石板) with stepped stele cap
                n_tab = 3 if sw < 2.2 else 4
                for ki in range(n_tab):
                    u_pos = ua + (ki + 0.5) * (sw / n_tab) + rng.uniform(-0.025, 0.025)
                    th = rng.uniform(1.02, 1.28)
                    tw = (sw / n_tab) * rng.uniform(0.72, 0.82)
                    wx, wy, wz = to_world(u_pos, depth * rng.uniform(0.46, 0.58), tz + th * 0.45)
                    bmesh.ops.create_cube(bm_tab, size=1.0,
                                          matrix=Matrix.Translation((wx, wy, wz)) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Diagonal((tw, 0.18, th * 0.88, 1.0)))
                    wx2, wy2, wz2 = to_world(u_pos, depth * 0.52, tz + th * 0.94)
                    bmesh.ops.create_cube(bm_tab, size=1.0,
                                          matrix=Matrix.Translation((wx2, wy2, wz2)) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Diagonal((tw * 0.74, 0.16, th * 0.16, 1.0)))
            elif st == 'bronze_h':
                # Stacked flanged oxidized verdigris bronze scroll cases with raised collar rings
                r = 0.112
                for row in range(3):
                    z_pos = tz + r + row * (r * 2.02)
                    wx, wy, wz = to_world(uc + rng.uniform(-0.05, 0.05), depth * rng.uniform(0.38, 0.48), z_pos)
                    m_rot = Matrix.Rotation(math.radians(90), 4, 'X' if facing in ('E', 'W') else 'Y')
                    tube_len = sw * rng.uniform(0.80, 0.92)
                    bmesh.ops.create_cone(bm_brz, cap_ends=True, segments=12, radius1=r, radius2=r, depth=tube_len,
                                          matrix=Matrix.Translation((wx, wy, wz)) @ m_rot)
                    for ring_off in (-tube_len * 0.44, 0.0, tube_len * 0.44):
                        rwx, rwy, rwz = to_world(uc + ring_off, depth * 0.43, z_pos)
                        bmesh.ops.create_cone(bm_brz, cap_ends=True, segments=12, radius1=r * 1.18, radius2=r * 1.18, depth=0.065,
                                              matrix=Matrix.Translation((rwx, rwy, rwz)) @ m_rot)
            else:
                # Standing & slightly leaning flanged bronze canisters
                n_can = max(4, int(sw / 0.28))
                for ki in range(n_can):
                    u_pos = ua + (ki + 0.5) * (sw / n_can)
                    ch = rng.uniform(0.84, 1.22)
                    lean = rng.uniform(-0.16, 0.16) if ki == 0 else rng.uniform(-0.04, 0.04)
                    wx, wy, wz = to_world(u_pos, depth * rng.uniform(0.42, 0.54), tz + ch * 0.5)
                    bmesh.ops.create_cone(bm_brz, cap_ends=True, segments=12, radius1=0.098, radius2=0.094, depth=ch,
                                          matrix=Matrix.Translation((wx, wy, wz)) @ Matrix.Rotation(lean, 4, 'X' if facing in ('E', 'W') else 'Y'))

    if len(bm_bam.verts):
        lib.finalize(f"Bay_Bamboo_{seed}", bm_bam, (0, 0, 0), mats["bamboo_shelf"], col_prop, smooth=True)
    else:
        bm_bam.free()
    if len(bm_brz.verts):
        lib.finalize(f"Bay_Bronze_{seed}", bm_brz, (0, 0, 0), mats["bronze_verd"], col_prop, smooth=True)
    else:
        bm_brz.free()
    if len(bm_tab.verts):
        bmesh.ops.bevel(bm_tab, geom=bm_tab.edges[:], offset=0.018, segments=1, affect='EDGES', clamp_overlap=True)
        lib.finalize(f"Bay_Tablets_{seed}", bm_tab, (0, 0, 0), mats["relief"], col_prop, uv=0.65)
    else:
        bm_tab.free()

# 7 towering 8.8m-tall archive alcoves along West (X=0), North (Y=22), and East (X=22) walls
add_archive_bay(0.0, 5.4, 5.2, 1.15, facing='E', seed=11)
add_archive_bay(0.0, 18.4, 5.4, 1.15, facing='E', seed=12)
add_archive_bay(3.6, W - 0.2, 5.4, 1.15, facing='S', seed=21)
add_archive_bay(10.0, W - 0.2, 5.4, 1.15, facing='S', seed=22)
add_archive_bay(16.4, W - 0.2, 5.4, 1.15, facing='S', seed=23)
add_archive_bay(W - 0.2, 17.5, 5.4, 1.15, facing='W', seed=31)
add_archive_bay(W - 0.2, 10.2, 5.6, 1.15, facing='W', seed=32)

# ==============================================================================
# 3. MASSIVE 5.6m TALL GLOWING CYAN ARCHWAY + REAL 3D DISPLACED CARVED PILASTERS
# ==============================================================================
AY = 11.8
AR = 2.65
SPRING_Z = 5.10
for py in (8.2, 15.4):
    lib.add_bevel_box("Arch_Pilaster", -0.55, 0.55, py - 0.85, py + 0.85, 0.0, 10.0, mats["ashlar"], col_arch, 0.04)
    # REAL 3D displaced Qin cloud-dragon relief panels on the front face of both archway pilasters!
    add_3d_relief_panel("Arch_ReliefPanel", 0.48, 0.62, py - 0.64, py + 0.64, 1.60, 9.10, mats["relief"], col_arch, disp_strength=0.065, subdiv_levels=3, uv=0.40)
    lib.add_bevel_box("Arch_Base1", -0.78, 0.84, py - 1.06, py + 1.06, 0.0, 0.58, mats["relief"], col_arch, 0.035)
    lib.add_bevel_box("Arch_Base2", -0.68, 0.72, py - 0.96, py + 0.96, 0.58, 1.54, mats["relief"], col_arch, 0.035)
    lib.add_bevel_box("Arch_Cap", -0.78, 0.84, py - 1.08, py + 1.08, 9.30, 10.08, mats["relief"], col_arch, 0.04)

for i in range(16):
    am = math.pi * (i + 0.5) / 16.0
    vy = AY + math.cos(am) * (AR + 0.42)
    vz = SPRING_Z + math.sin(am) * (AR + 0.42)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((1.15, 0.78, 0.82, 1.0)))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.03, segments=2, affect='EDGES', clamp_overlap=True)
    lib.finalize("Arch_Voussoir", bm, (0.0, vy, vz), mats["relief"], col_arch, rot=(am, 0, 0))
lib.add_bevel_box("Arch_SpandrelTop", -1.0, 0.45, 8.2, 15.4, SPRING_Z + AR + 0.55, 11.4, mats["ashlar"], col_arch, 0.03)

# Deep vaulted west corridor with balanced natural cyan skylight pouring into the hall
lib.add_bevel_box("Corr_WallS", -8.5, -0.5, AY - AR - 1.0, AY - AR, 0.0, SPRING_Z + 0.6, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("Corr_WallN", -8.5, -0.5, AY + AR, AY + AR + 1.0, 0.0, SPRING_Z + 0.6, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("Corr_WallEnd", -9.0, -8.2, AY - AR - 1.0, AY + AR + 1.0, 0.0, 9.0, mats["ashlar"], col_arch, 0.03)
bm_v = bmesh.new()
segs = 16
for i in range(segs):
    a0, a1 = math.pi * i / segs, math.pi * (i + 1) / segs
    p = [Vector((-4.2, math.cos(a0) * AR, math.sin(a0) * AR)),
         Vector((-4.2, math.cos(a1) * AR, math.sin(a1) * AR)),
         Vector((-4.2, math.cos(a1) * (AR + 0.8), math.sin(a1) * (AR + 0.8))),
         Vector((-4.2, math.cos(a0) * (AR + 0.8), math.sin(a0) * (AR + 0.8)))]
    v = [bm_v.verts.new(q) for q in p] + [bm_v.verts.new(q + Vector((8.4, 0, 0))) for q in p]
    bm_v.faces.new((v[0], v[1], v[5], v[4]))
bmesh.ops.recalc_face_normals(bm_v, faces=bm_v.faces)
lib.finalize("Corr_Vault", bm_v, (-4.3, AY, SPRING_Z), mats["ashlar"], col_arch, uv=0.28)
lib.add_bevel_box("Corr_SkyGlow", -5.8, -2.4, AY - 1.3, AY + 1.3, SPRING_Z + AR + 0.05, SPRING_Z + AR + 0.25, mats["skylight"], col_arch, 0.0)

# Balanced physical cyan archway daylight (soft shadow size, aimed broadly so floor never burns out white!)
ld_arch = bpy.data.lights.new("ArchCyanSpot", type='SPOT')
ld_arch.energy = 128000.0
ld_arch.color = (0.46, 0.84, 1.0)
ld_arch.spot_size = math.radians(60.0)
ld_arch.spot_blend = 0.72
ld_arch.shadow_soft_size = 2.6
lo_arch = bpy.data.objects.new(ld_arch.name, ld_arch)
lo_arch.location = (-4.5, AY, 7.2)
lo_arch.rotation_euler = (Vector((8.5, AY + 1.6, 1.6)) - Vector(lo_arch.location)).to_track_quat('-Z', 'Y').to_euler()
col_lgt.objects.link(lo_arch)

# ==============================================================================
# 4. VAST 5x5 3-TIER NESTED COFFERED CEILING (11.3m HIGH) + DIAGONAL CORBEL STRUTS
# ==============================================================================
for px in (0.55, 7.3, 14.3, W - 0.6):
    lib.add_bevel_box("Pilaster_N", px - 0.62, px + 0.62, W - 1.0, W + 0.8, 0.0, 10.0, mats["relief"], col_arch, 0.04)
    bm_st = bmesh.new()
    bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Diagonal((0.90, 3.6, 0.85, 1.0)))
    bmesh.ops.bevel(bm_st, geom=bm_st.edges[:], offset=0.03, segments=2, affect='EDGES', clamp_overlap=True)
    lib.finalize("CorbelStrut_N", bm_st, (px, W - 2.0, 10.85), mats["ashlar"], col_arch, rot=(math.radians(38), 0, 0))

for py in (8.2, 15.4):
    bm_st = bmesh.new()
    bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Diagonal((3.6, 0.90, 0.85, 1.0)))
    bmesh.ops.bevel(bm_st, geom=bm_st.edges[:], offset=0.03, segments=2, affect='EDGES', clamp_overlap=True)
    lib.finalize("CorbelStrut_W", bm_st, (1.85, py, 10.85), mats["ashlar"], col_arch, rot=(0, math.radians(-38), 0))

for py in (6.6, 13.8, W - 0.6):
    lib.add_bevel_box("Pilaster_E", W - 1.0, W + 0.8, py - 0.62, py + 0.62, 0.0, 10.0, mats["relief"], col_arch, 0.04)
    bm_st = bmesh.new()
    bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Diagonal((3.6, 0.90, 0.85, 1.0)))
    bmesh.ops.bevel(bm_st, geom=bm_st.edges[:], offset=0.03, segments=2, affect='EDGES', clamp_overlap=True)
    lib.finalize("CorbelStrut_E", bm_st, (W - 2.0, py, 10.85), mats["ashlar"], col_arch, rot=(0, math.radians(38), 0))

lib.add_bevel_box("Frieze_W", -1.0, 0.45, -1.5, W + 0.8, 9.15, 11.6, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("Frieze_N", -1.0, W + 0.8, W - 0.8, W + 0.8, 9.15, 11.6, mats["ashlar"], col_arch, 0.03)
lib.add_bevel_box("Frieze_E", W - 0.8, W + 0.8, -1.5, W + 0.8, 9.15, 11.6, mats["ashlar"], col_arch, 0.03)

lib.add_bevel_box("Ceil_TopSlab", -1.0, W + 1.2, -1.5, W + 1.2, 12.75, 13.4, mats["ceiling"], col_arch, 0.0)
grid_coords = [0.8, 5.1, 9.4, 13.7, 18.0, 22.0]
for gx in grid_coords:
    lib.add_bevel_box("CofferTier1X", gx - 0.42, gx + 0.42, -0.5, W + 0.8, 11.30, 11.85, mats["ashlar"], col_arch, 0.025)
    lib.add_bevel_box("CofferTier2X", gx - 0.68, gx + 0.68, -0.5, W + 0.8, 11.85, 12.30, mats["relief"], col_arch, 0.02)
    lib.add_bevel_box("CofferTier3X", gx - 0.94, gx + 0.94, -0.5, W + 0.8, 12.30, 12.75, mats["ceiling"], col_arch, 0.02)
for gy in grid_coords:
    lib.add_bevel_box("CofferTier1Y", -0.5, W + 0.8, gy - 0.42, gy + 0.42, 11.30, 11.85, mats["ashlar"], col_arch, 0.025)
    lib.add_bevel_box("CofferTier2Y", -0.5, W + 0.8, gy - 0.68, gy + 0.68, 11.85, 12.30, mats["relief"], col_arch, 0.02)
    lib.add_bevel_box("CofferTier3Y", -0.5, W + 0.8, gy - 0.94, gy + 0.94, 12.30, 12.75, mats["ceiling"], col_arch, 0.02)

# Broad physical ceiling skylight shafts naturally bathing back shelves, coffered ceiling & hero table!
ld_top = bpy.data.lights.new("CofferCyanSpot1", type='SPOT')
ld_top.energy = 210000.0
ld_top.color = (0.48, 0.86, 1.0)
ld_top.spot_size = math.radians(88.0)
ld_top.spot_blend = 0.78
ld_top.shadow_soft_size = 2.8
lo_top = bpy.data.objects.new(ld_top.name, ld_top)
lo_top.location = (8.8, 11.8, 12.0)
lo_top.rotation_euler = (Vector((10.5, 14.5, 1.8)) - Vector(lo_top.location)).to_track_quat('-Z', 'Y').to_euler()
col_lgt.objects.link(lo_top)

ld_top2 = bpy.data.lights.new("CofferCyanSpot2", type='SPOT')
ld_top2.energy = 145000.0
ld_top2.color = (0.48, 0.85, 0.98)
ld_top2.spot_size = math.radians(86.0)
ld_top2.spot_blend = 0.80
ld_top2.shadow_soft_size = 2.8
lo_top2 = bpy.data.objects.new(ld_top2.name, ld_top2)
lo_top2.location = (12.0, 13.5, 12.0)
lo_top2.rotation_euler = (Vector((14.5, 15.5, 2.2)) - Vector(lo_top2.location)).to_track_quat('-Z', 'Y').to_euler()
col_lgt.objects.link(lo_top2)

# ==============================================================================
# 5. FOREGROUND HERO SCHOLAR TABLE — EXACT H02 REFERENCE ANGLE, REAL 3D CARVED RELIEFS & PROPER PROP ORIENTATION!
#    Table sits slightly right-of-center at (14.1, 8.3), angled at 80 deg so:
#    - Front-left carved short end faces viewer-left & catches warm firelight!
#    - Long tabletop recedes cleanly to mid-right (shallow ~32 deg slope matching reference!)
#    - Bronze scroll cases lie ACROSS the table (parallel to short end, perpendicular to long edge!)
# ==============================================================================
TX, TY = 14.1, 8.3
TABLE_ROT = math.radians(80.0)
table_root = bpy.data.objects.new("H02_ScholarTable_Root", None)
table_root.location = (TX, TY, 0.0)
table_root.rotation_euler = (0.0, 0.0, TABLE_ROT)
col_prop.objects.link(table_root)

def parent_to_table(obj):
    if obj is not None:
        obj.parent = table_root
    return obj

# Heavy carved Qin stone slab tabletop + stepped cornice + REAL 3D displaced relief apron & front-left pedestal!
parent_to_table(lib.add_bevel_box("Table_Top", -2.25, 2.25, -0.92, 0.92, 0.88, 1.06, mats["ashlar"], col_prop, 0.025, uv=0.55))
parent_to_table(lib.add_bevel_box("Table_TopTrim", -2.18, 2.18, -0.86, 0.86, 0.82, 0.89, mats["relief"], col_prop, 0.018, uv=0.75))
parent_to_table(lib.add_bevel_box("Table_ApronCore", -2.08, 2.08, -0.80, 0.80, 0.64, 0.82, mats["relief"], col_prop, 0.02, uv=0.75))
# 3D displaced relief slabs on the front-left short end and front-right long apron so every Qin carving catches grazing light!
mats["table_relief"] = mats["relief"].copy()
mats["table_relief"].name = "V14_TableCarvedRelief"
for node in mats["table_relief"].node_tree.nodes:
    if node.type == 'BSDF_PRINCIPLED':
        node.inputs["Roughness"].default_value = 0.58
    elif node.type == 'HUE_SAT':
        node.inputs["Value"].default_value = 1.65

parent_to_table(add_3d_relief_panel("Table_ShortRelief_L", -2.02, -1.82, -0.76, 0.76, 0.14, 0.84, mats["table_relief"], col_prop, disp_strength=0.062, subdiv_levels=3, uv=0.72))
parent_to_table(add_3d_relief_panel("Table_LongRelief_F", -2.08, 2.08, -0.88, -0.76, 0.64, 0.86, mats["table_relief"], col_prop, disp_strength=0.048, subdiv_levels=3, uv=0.68))
parent_to_table(lib.add_bevel_box("Table_PedestalL", -1.88, -1.26, -0.76, 0.76, 0.0, 0.68, mats["table_relief"], col_prop, 0.025, uv=0.70))
parent_to_table(lib.add_bevel_box("Table_PedestalR", 1.26, 1.88, -0.76, 0.76, 0.0, 0.68, mats["table_relief"], col_prop, 0.025, uv=0.70))
parent_to_table(lib.add_bevel_box("Table_BaseL", -1.98, -1.16, -0.84, 0.84, 0.0, 0.14, mats["ashlar"], col_prop, 0.022))
parent_to_table(lib.add_bevel_box("Table_BaseR", 1.16, 1.98, -0.84, 0.84, 0.0, 0.14, mats["ashlar"], col_prop, 0.022))
parent_to_table(lib.add_bevel_box("Table_Stretcher", -1.28, 1.28, -0.22, 0.22, 0.22, 0.48, mats["ashlar"], col_prop, 0.02))

# Props on top of table (Z = 1.06 tabletop height) — EXACT H02 REFERENCE ORIENTATION!
# 1) 2 large stacked flanged verdigris bronze scroll cases lying ACROSS the table (along local Y, perpendicular to long edge!)
for bx, by, bz in ((-1.38, 0.04, 1.14), (-1.16, 0.08, 1.14), (-1.27, 0.06, 1.28)):
    bm_c = bmesh.new()
    bmesh.ops.create_cone(bm_c, cap_ends=True, segments=16, radius1=0.072, radius2=0.072, depth=1.08)
    for roff in (-0.48, -0.16, 0.16, 0.48):
        bmesh.ops.create_cone(bm_c, cap_ends=True, segments=16, radius1=0.086, radius2=0.086, depth=0.045,
                              matrix=Matrix.Translation((0, 0, roff)))
    parent_to_table(lib.finalize("Table_BronzeCase", bm_c, (bx, by, bz), mats["bronze_gold"], col_prop, smooth=True, rot=(math.radians(90), 0, 0.06)))

# 2) 3 calligraphy brushes near the front-left edge
for bi, (bx, by, br) in enumerate(((-1.62, -0.18, 0.10), (-0.82, -0.35, -0.28), (-0.64, -0.38, -0.36))):
    bm_br = bmesh.new()
    bmesh.ops.create_cone(bm_br, cap_ends=True, segments=8, radius1=0.014, radius2=0.020, depth=0.58)
    parent_to_table(lib.finalize("Table_Brush", bm_br, (bx, by, 1.078), mats["bronze_dark"], col_prop, smooth=True, rot=(math.radians(90), 0, br)))

# 3) Unrolled golden bamboo slip mat in center-right with twin binding cords & end rollers along local Y!
for si in range(22):
    sx = -0.18 + si * 0.052
    parent_to_table(lib.add_bevel_box("Table_Slip", sx - 0.021, sx + 0.021, -0.44, 0.36, 1.06, 1.086, mats["bamboo"], col_prop, 0.0025))
for cy_c in (-0.22, 0.14):
    parent_to_table(lib.add_bevel_box("Table_Cord", -0.22, 0.98, cy_c - 0.011, cy_c + 0.011, 1.084, 1.095, mats["bronze_dark"], col_prop, 0.002))
for ex in (-0.24, 1.00):
    bm_sp = bmesh.new()
    bmesh.ops.create_cone(bm_sp, cap_ends=True, segments=14, radius1=0.048, radius2=0.048, depth=0.86)
    parent_to_table(lib.finalize("Table_ScrollEnd", bm_sp, (ex, -0.04, 1.106), mats["bamboo"], col_prop, smooth=True, rot=(math.radians(90), 0, 0)))

# 4) 6-pipe bronze pitch rack standing along the back-center edge facing the camera!
RX, RY = 0.32, 0.54
parent_to_table(lib.add_bevel_box("Rack_BaseL", RX - 0.44, RX - 0.30, RY - 0.12, RY + 0.12, 1.06, 1.16, mats["bronze_gold"], col_prop, 0.008))
parent_to_table(lib.add_bevel_box("Rack_BaseR", RX + 0.30, RX + 0.44, RY - 0.12, RY + 0.12, 1.06, 1.16, mats["bronze_gold"], col_prop, 0.008))
parent_to_table(lib.add_bevel_box("Rack_PostL", RX - 0.38, RX - 0.34, RY - 0.028, RY + 0.028, 1.16, 2.02, mats["bronze_gold"], col_prop, 0.004))
parent_to_table(lib.add_bevel_box("Rack_PostR", RX + 0.34, RX + 0.38, RY - 0.028, RY + 0.028, 1.16, 2.02, mats["bronze_gold"], col_prop, 0.004))
parent_to_table(lib.add_bevel_box("Rack_TopBar", RX - 0.48, RX + 0.48, RY - 0.036, RY + 0.036, 1.96, 2.04, mats["bronze_gold"], col_prop, 0.005))
for pi in range(6):
    px = RX - 0.24 + pi * 0.096
    ph = 0.60 - pi * 0.052
    bm_p = bmesh.new()
    bmesh.ops.create_cone(bm_p, cap_ends=True, segments=10, radius1=0.018, radius2=0.018, depth=ph)
    parent_to_table(lib.finalize("Rack_PitchPipe", bm_p, (px, RY, 1.94 - ph * 0.5), mats["bronze_verd"], col_prop, smooth=True))

# 5) Tabletop glowing bronze fire bowl at the far-right back corner!
tbl_mat = Matrix.Translation((TX, TY, 0.0)) @ Matrix.Rotation(TABLE_ROT, 4, 'Z')
bowl_w = tbl_mat @ Vector((1.48, 0.32, 1.06))
lib.add_hero_brazier(bowl_w.x, bowl_w.y, bowl_w.z, mats, col_prop, col_lgt, scale=0.42, energy=950.0)

# ==============================================================================
# 6. THREE HUMAN-SCALED INCANDESCENT FLOOR BRAZIERS + STONE RUBBLE CLUSTERS
#    Left brazier shifted slightly forward to naturally illuminate the ENTIRE far-left shelf & carved pilaster!
# ==============================================================================
lib.add_hero_brazier(2.05, 7.55, 0.0, mats, col_prop, col_lgt, scale=0.70, energy=2650.0)
lib.add_hero_brazier(1.85, 15.65, 0.0, mats, col_prop, col_lgt, scale=0.66, energy=1850.0)
lib.add_hero_brazier(17.8, 19.15, 0.0, mats, col_prop, col_lgt, scale=0.72, energy=1650.0)

# Gentle warm floor-bounce rim light catching the 3D carved Qin reliefs on the table's front-left pedestal & apron
ld_tbl = bpy.data.lights.new("TableReliefBounce", type='POINT')
ld_tbl.energy = 260.0
ld_tbl.color = (1.0, 0.62, 0.30)
ld_tbl.shadow_soft_size = 1.2
lo_tbl = bpy.data.objects.new(ld_tbl.name, ld_tbl)
lo_tbl.location = (13.8, 4.6, 1.15)
lo_tbl.visible_glossy = False
col_lgt.objects.link(lo_tbl)

def add_rubble_pile(cx, cy, count=28, spread=1.6, seed=7):
    rng = random.Random(seed)
    bm = bmesh.new()
    for _ in range(count):
        rx = cx + rng.uniform(-spread, spread)
        ry = cy + rng.uniform(-spread * 0.7, spread * 0.7)
        sx = rng.uniform(0.18, 0.55)
        sy = rng.uniform(0.14, 0.44)
        sz = rng.uniform(0.08, 0.26)
        m = (Matrix.Translation((rx, ry, sz * 0.45))
             @ Matrix.Rotation(rng.uniform(-0.3, 0.3), 4, 'X')
             @ Matrix.Rotation(rng.uniform(-0.3, 0.3), 4, 'Y')
             @ Matrix.Rotation(rng.uniform(0, math.tau), 4, 'Z')
             @ Matrix.Diagonal((sx, sy, sz, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.015, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"RubblePile_{seed}", bm, (0, 0, 0), mats["ashlar"], col_prop, uv=0.45)

add_rubble_pile(1.4, 4.6, count=30, spread=1.5, seed=101)
add_rubble_pile(2.8, 19.2, count=36, spread=2.1, seed=102)

# ==============================================================================
# 7. PURE PHYSICAL NATURAL LIGHTING + ARCHWAY MIST + OPTIX RENDER
# ==============================================================================
bm_m = bmesh.new()
bmesh.ops.create_cube(bm_m, size=1.0, matrix=Matrix.Diagonal((5.8, 5.4, 7.6, 1.0)))
lib.finalize("Vol_BillowingMist", bm_m, (-2.8, AY, 4.0), mats["mist_cloud"], col_lgt)

world = bpy.data.worlds.new("H02_v14_World")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
wbg = wnt.nodes.new("ShaderNodeBackground")
wbg.inputs["Color"].default_value = (0.018, 0.036, 0.048, 1.0)
wbg.inputs["Strength"].default_value = 0.14
wvol = wnt.nodes.new("ShaderNodeVolumeScatter")
wvol.inputs["Color"].default_value = (0.44, 0.80, 0.94, 1.0)
wvol.inputs["Density"].default_value = 0.0012
wvol.inputs["Anisotropy"].default_value = 0.74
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

cam_d = bpy.data.cameras.new("H02_HeroCam")
cam_d.lens = 16.5
cam_d.clip_end = 500.0
cam_o = bpy.data.objects.new("H02_HeroCam", cam_d)
col_lgt.objects.link(cam_o)
scene.camera = cam_o
cam_o.location = Vector((18.2, 3.2, 2.55))
cam_o.rotation_euler = (Vector((2.5, 18.9, 4.45)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()

try:
    bpy.ops.file.pack_all()
except Exception:
    pass
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"V14_H02_SAVED: {OUT_BLEND} | Objects={len(bpy.data.objects)}", flush=True)

scene.render.filepath = OUT_RENDER
bpy.ops.render.render(write_still=True)
print(f"V14_H02_DONE: {OUT_RENDER}", flush=True)
