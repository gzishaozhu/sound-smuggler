# -*- coding: utf-8 -*-
"""
Z02 陶埙补器人破窑小院 · v15 真·实拍摄影测量电影级 3A 重构版
全面启用 m02_cinema_props v2.0 实拍着色与几何位移引擎 + 59 套 2K PBR + 4K 雾林天穹 + 26 套 CC0 实拍模型：
- 彻底剔除塑料假人，以真实器物叙事还原「陶埙补器人破窑小院」电影级氛围！
- 4K 雾林河岸真实天穹（misty_pines_4k.exr），左上平静微澜反光漕溪 + 垂枝岸树 + 芦苇草滩 + 右上远方风蚀夯土城垣！
- 真实下沉土坡窑院（stony_dirt_path / mud_forest / red_mud_stones 真位移泥崖 + 顶部茂密野草/蕨类垂挂 + 原木护坡横木挡墙与青苔乱石阶）；
- 视觉核心：风蚀龟裂黏土穹顶陶窑（mud_cracked_dry_03 + 炭火红焰窑口 + 顶烟孔细烟 + 右侧劈柴堆与斜立原木）
  覆以粗砺厚重茅草敞棚（reed_roof_04 真位移 + 外露圆木椽檩）；
- 细腻器物叙事：前景与阶侧两座竹木晾晒架摆满数十枚古朴赭红/烟灰周代陶埙（带吹口与指孔）、
  编织竹筐盛满陶埙、实拍 CC0 木凳/陶罐/石磨盘、绿锈浮雕青铜鼎、炭灰火盆！
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector

BASE_DIR  = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01"
ZONES_DIR = os.path.join(BASE_DIR, "zones")
os.makedirs(ZONES_DIR, exist_ok=True)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import m02_cinema_props as cp


def build_xun_ocarina(name, loc, scale, rot_deg, mat_xun, mat_hole, col):
    """Authentic Zhou egg-shaped terracotta Xun (陶埙) with top blowhole & finger holes."""
    bm = bmesh.new()
    segs = 12
    # Egg profile (flat bottom, plump lower belly, tapering top blowhole)
    prof = [
        (0.00, 0.068), (0.04, 0.095), (0.10, 0.112), (0.16, 0.105),
        (0.22, 0.082), (0.27, 0.048), (0.30, 0.022),
    ]
    rings = []
    for z, r in prof:
        rings.append([bm.verts.new((r * scale * math.cos(2 * math.pi * i / segs),
                                    r * scale * math.sin(2 * math.pi * i / segs),
                                    z * scale)) for i in range(segs)])
    for k in range(len(rings) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][ni], rings[k + 1][ni], rings[k + 1][i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new(name, m)
    o.location = loc
    o.rotation_euler = (math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2]))
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(mat_xun)
    col.objects.link(o)

    # Dark finger holes & top blowhole dots (gives instant unmistakable Xun identity!)
    rz = math.radians(rot_deg[2])
    ca, sa = math.cos(rz), math.sin(rz)
    for hx, hy, hz in [(0.0, -0.102, 0.15), (-0.036, -0.096, 0.11), (0.036, -0.096, 0.11), (0.0, 0.0, 0.295)]:
        wx = loc[0] + (hx * ca - hy * sa) * scale
        wy = loc[1] + (hx * sa + hy * ca) * scale
        wz = loc[2] + hz * scale
        bm_h = bmesh.new()
        bmesh.ops.create_icosphere(bm_h, subdivisions=1, radius=0.015 * scale)
        mh = bpy.data.meshes.new(f"{name}_H")
        bm_h.to_mesh(mh); bm_h.free()
        oh = bpy.data.objects.new(f"{name}_H", mh)
        oh.location = (wx, wy, wz)
        oh.data.materials.append(mat_hole)
        col.objects.link(oh)
    return o


def build_xun_drying_rack(name, center_xy, z_base, length, depth, yaw_deg, mat_wood, xun_mats, mat_hole, col, rng):
    """Rustic lashed-pole 2-tier Zhou pottery drying rack filled with fired & unfired terracotta Xun ocarinas."""
    cx, cy = center_xy
    rz = math.radians(yaw_deg)
    ca, sa = math.cos(rz), math.sin(rz)

    def to_w(x, y, z):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca, z_base + z)

    # 4 corner upright rustic poles
    for px in (-length * 0.46, length * 0.46):
        for py in (-depth * 0.42, depth * 0.42):
            cp.add_cyl(f"{name}_Post_{px:+.1f}_{py:+.1f}", to_w(px, py, -0.15), to_w(px, py, 1.12), 0.042, 0.036, mat_wood, col, 7)
    # 2 shelf tiers with cross-slats & side rails
    for ti, sz in enumerate((0.46, 0.92)):
        for py in (-depth * 0.42, depth * 0.42):
            cp.add_cyl(f"{name}_Rail_{ti}_{py:+.1f}", to_w(-length * 0.52, py, sz), to_w(length * 0.52, py, sz), 0.032, 0.030, mat_wood, col, 6)
        n_slats = max(8, int(length * 6.5))
        for si in range(n_slats):
            sx = -length * 0.46 + (length * 0.92) * (si / (n_slats - 1))
            cp.add_cyl(f"{name}_Slat_{ti}_{si}", to_w(sx, -depth * 0.46, sz + 0.03), to_w(sx, depth * 0.46, sz + 0.03), 0.018, 0.018, mat_wood, col, 5)
        # Rows of authentic Zhou Xun ocarinas sitting on the drying slats!
        n_xun = max(6, int(length * 4.2))
        for row_y in (-depth * 0.22, depth * 0.18):
            for xi in range(n_xun):
                ux = -length * 0.40 + (length * 0.80) * (xi / max(1, n_xun - 1)) + rng.uniform(-0.03, 0.03)
                uy = row_y + rng.uniform(-0.03, 0.03)
                build_xun_ocarina(f"{name}_Xun_{ti}_{row_y:+.1f}_{xi}",
                                  to_w(ux, uy, sz + 0.045),
                                  rng.uniform(0.72, 0.98),
                                  (rng.uniform(-4, 4), rng.uniform(-4, 4), yaw_deg + rng.uniform(-25, 25)),
                                  rng.choice(xun_mats), mat_hole, col)


def build_z02_photoreal():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10215)

    # 1. REAL 4K Misty Riverside Overcast Sky + Soft Cool-Warm Directional Daylight
    cp.setup_overcast_hdri_world(scene, strength=1.12, rot_deg=118.0, sun_elev=34.0, sun_azim=-24.0,
                                 sun_energy=1.35, preset="misty_valley", sky_sat=0.38, sky_contrast=0.26,
                                 sun_color=(0.94, 0.95, 0.96))
    cp.setup_cinema_render(scene, samples=128, mist_start=18.0, mist_depth=95.0,
                           mist_color=(0.64, 0.69, 0.67), mist_strength=0.58, exposure=0.04)

    c_ter = cp.make_col("Z02_SunkenPit_River_Rampart")
    c_kln = cp.make_col("Z02_KilnDome_ThatchShed")
    c_prp = cp.make_col("Z02_XunRacks_Props")
    c_nat = cp.make_col("Z02_Trees_Reeds_Grass")
    c_cam = cp.make_col("Z02_Camera")

    # 2. v2.0 TRUE PHOTOGRAMMETRY 2K PBR MATERIALS (warm earthy packed kiln soil, natural clay dome, golden-brown shaggy thatch!)
    mat_pit    = cp.make_box_pbr_mat("Z02_PitFloorDirt",  "dirt_floor", scale=0.45, sat=0.78, val=0.48, rough_bias=0.18, bump_str=0.76, wet_puddle=0.0, moss_tint=0.08, ao_strength=0.68)
    mat_bank   = cp.make_box_pbr_mat("Z02_CutEarthBank",  "red_mud_stones", scale=0.38, sat=0.74, val=0.54, rough_bias=0.16, bump_str=0.80, moss_tint=0.24, rain_streaks=0.32, ao_strength=0.68, disp_scale=0.04)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z02_DistRampart", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.64, ground_z=3.0, disp_scale=0.025)
    mat_kiln   = cp.make_hero_rammed_earth_mat("Z02_ClayKilnDome", "clay_plaster", "plastered_wall_02", scale=0.90, sat=0.76, val=0.52, ground_z=0.0, disp_scale=0.015)
    mat_stone  = cp.make_box_pbr_mat("Z02_MossyStepStone","mossy_stone_wall", scale=0.48, sat=0.44, val=0.62, rough_bias=0.06, bump_str=0.72, moss_tint=0.38, ao_strength=0.62)
    mat_bark   = cp.make_box_pbr_mat("Z02_RoughTimber",   "bark_brown_02", scale=0.65, sat=0.48, val=0.32, rough_bias=0.08, bump_str=0.72, ao_strength=0.65)
    mat_wood   = cp.make_box_pbr_mat("Z02_WeathWood",     "weathered_planks", scale=0.68, sat=0.48, val=0.36, rough_bias=0.06, bump_str=0.62, ao_strength=0.62)
    mat_thatch = cp.make_box_pbr_mat("Z02_ShaggyThatch",  "reed_roof_04", scale=0.52, sat=0.78, val=0.44, rough_bias=0.16, bump_str=0.95, ao_strength=0.72, disp_scale=0.055)
    mat_reed   = cp.make_box_pbr_mat("Z02_WovenBasket",   "bamboo_wall", scale=1.35, sat=0.68, val=0.50, rough_bias=0.10, bump_str=0.68, ao_strength=0.58)
    mat_bronze = cp.make_sculpted_bronze_mat("Z02_HeroDingBronze")
    mat_river  = cp.make_hero_river_mat("Z02_CalmCreek", foam_box=(-99, -98, -99, -98))

    # Authentic fired terracotta, warm ochre & smoky grey clay shaders for Xun ocarinas (ZERO white eggs!)
    mat_xun_red = cp.make_box_pbr_mat("Z02_XunOchre",    "clay_plaster", scale=1.4, sat=0.88, val=0.44, hue=0.47, rough_bias=0.04, bump_str=0.35, ao_strength=0.55)
    mat_xun_drk = cp.make_box_pbr_mat("Z02_XunSmoky",    "brown_mud_02", scale=1.4, sat=0.38, val=0.22, rough_bias=0.04, bump_str=0.32, ao_strength=0.55)
    mat_xun_tan = cp.make_box_pbr_mat("Z02_XunRawClay",  "sandstone_cracks", scale=1.4, sat=0.74, val=0.38, hue=0.49, rough_bias=0.08, bump_str=0.35, ao_strength=0.55)
    mat_jar     = cp.make_box_pbr_mat("Z02_GlazedJar",   "brown_mud_02", scale=1.2, sat=0.52, val=0.20, rough_bias=-0.22, bump_str=0.24, ao_strength=0.52)
    mat_ash     = cp.make_box_pbr_mat("Z02_FireAsh",     "dirt_floor", scale=1.2, sat=0.14, val=0.34, rough_bias=0.18, bump_str=0.55, ao_strength=0.45)
    mat_hole    = bpy.data.materials.new("Z02_DarkHole")
    mat_hole.use_nodes = True
    mat_hole.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.010, 0.009, 1.0)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z02")

    cc0 = cp.CC0Library()

    # 3. CONTINUOUS SCULPTED SUNKEN PIT COURTYARD (100% DRY!) + CUT EARTH BANKS + CREEK STRICTLY IN UPPER-LEFT (y > 6.5)!
    bm_t = bmesh.new()
    bmesh.ops.create_grid(bm_t, x_segments=76, y_segments=76, size=1.0)
    for v in bm_t.verts:
        wx = v.co.x * 28.0
        wy = 14.0 + v.co.y * 28.0
        d_pit = math.hypot((wx - 0.6) * 0.72, (wy - 0.8) * 0.82)
        if wx < -5.2 and wy > 6.2:
            # River valley channel strictly beyond the upper-left riverbank path!
            r_center = -10.8 + 2.4 * math.sin(wy * 0.14)
            dist_r = abs(wx - r_center)
            wz = 0.25 if dist_r < 3.6 else min(2.6, 0.25 + (dist_r - 3.6) * 0.65)
        elif d_pit < 4.6:
            # Gently uneven trampled dry ochre dirt pit floor
            wz = 0.03 * math.sin(wx * 1.4) * math.cos(wy * 1.3)
        else:
            rim = min(1.0, max(0.0, (d_pit - 4.6) / 2.0))
            h_max = 2.65 if (wy > 4.2 or wx > 4.0) else 1.35
            if wx < -3.6 and wy < 6.8:
                h_max = 1.25  # Dry dirt riverbank path separating pit from upper-left creek!
            wz = (rim ** 1.25) * h_max + 0.18 * math.sin(wx * 0.8 + wy * 0.6)
        v.co = Vector((wx, wy, wz))
    mt = bpy.data.meshes.new("Z02_SculptedPitTerrain")
    bm_t.to_mesh(mt); bm_t.free()
    ot = bpy.data.objects.new("Z02_SculptedPitTerrain", mt)
    for p in ot.data.polygons: p.use_smooth = True
    ot.data.materials.append(mat_bank)
    cp.apply_weathering(ot, strength=0.065, subdiv=1, tex_name="Z02_TerEr", scale=0.45)
    c_ter.objects.link(ot)

    # Sunken trampled dry dirt courtyard floor pad
    bm_f = bmesh.new()
    bmesh.ops.create_circle(bm_f, cap_ends=True, segments=32, radius=5.4)
    mf = bpy.data.meshes.new("Z02_PitWorkFloor")
    bm_f.to_mesh(mf); bm_f.free()
    of = bpy.data.objects.new("Z02_PitWorkFloor", mf)
    of.location = (0.6, 0.8, 0.02)
    of.scale = (1.22, 0.96, 1.0)
    of.data.materials.append(mat_pit)
    c_ter.objects.link(of)

    # Calm misty river surface STRICTLY in upper-left background (embedded cleanly into banks — zero edge slit!)
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=24, y_segments=36, size=1.0)
    bmesh.ops.scale(bm_w, vec=(8.5, 22.0, 1.0), verts=bm_w.verts)
    mw = bpy.data.meshes.new("Z02_MistyCreekWater")
    bm_w.to_mesh(mw); bm_w.free()
    ow = bpy.data.objects.new("Z02_MistyCreekWater", mw)
    ow.location = (-11.2, 27.5, 0.68)
    for p in ow.data.polygons: p.use_smooth = True
    ow.data.materials.append(mat_river)
    c_ter.objects.link(ow)

    # Distant crumbling Zhou rammed-earth city ramparts set gracefully back on the misty hillside ridge!
    cp.build_rammed_earth_wall("DistCityWall_1", ( -1.0, 34.0), (16.0, 30.0), 2.3, 4.2, 2.2, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.22)
    cp.build_rammed_earth_wall("DistCityWall_2", ( 16.0, 30.0), (36.0, 24.0), 2.4, 4.8, 2.5, mat_earth, None, c_ter, rng, thatch_cap=False, erode_top=0.25)
    for bi, (bx, by, bh) in enumerate([(6.5, 32.5, 5.2), (20.5, 28.8, 6.0)]):
        o_b = cp.add_box(f"DistBastion_{bi}", (bx, by, 2.4 + bh * 0.5), (4.2, 3.6, bh), (0, 0, -14), mat_earth, c_ter, bevel=0.08)
        cp.apply_weathering(o_b, strength=0.09, subdiv=2, tex_name=f"Z02_DB_{bi}", scale=0.42)

    # Left log-cribbing bank retaining wall + rustic mossy stone steps descending from the river path!
    for li in range(5):
        cp.add_cyl(f"LogCrib_{li}", (-4.8, -0.4, 0.16 + li * 0.22), (-2.8, 1.8, 0.16 + li * 0.22), 0.095, 0.09, mat_bark, c_ter, 8)
    for px, py in [(-4.6, -0.2), (-3.8, 0.7), (-3.0, 1.6)]:
        cp.add_cyl(f"CribStake_{px:.1f}", (px, py, -0.15), (px, py, 1.32), 0.075, 0.068, mat_bark, c_ter, 7)
    for st in range(5):
        o_st = cp.add_box(f"PitStep_{st}", (-2.25 - st * 0.42, 2.35 + st * 0.52, 0.12 + st * 0.22),
                          (1.25, 0.52, 0.22), (0, 0, -28 + rng.uniform(-5, 5)), mat_stone, c_ter, bevel=0.04)
        cp.apply_weathering(o_st, strength=0.025, subdiv=1, tex_name=f"Z02_St_{st}", scale=0.4)

    # 4. HERO CENTERPIECE: Cracked Mud-Brick Dome Xun Kiln + Shaggy Thatch Timber Shed + Stacked Firewood!
    kx, ky = 1.95, 3.05
    # Sculpted bee-hive clay kiln dome (squashed organic hemisphere with real cracked-mud displacement!)
    bm_k = bmesh.new()
    bmesh.ops.create_uvsphere(bm_k, u_segments=28, v_segments=18, radius=1.42)
    for v in bm_k.verts:
        if v.co.z < 0:
            v.co.z *= 0.15
        else:
            v.co.z *= 1.24
    mk = bpy.data.meshes.new("Z02_KilnDome")
    bm_k.to_mesh(mk); bm_k.free()
    ok = bpy.data.objects.new("Z02_KilnDome", mk)
    ok.location = (kx, ky, 0.02)
    for p in ok.data.polygons: p.use_smooth = True
    ok.data.materials.append(mat_kiln)
    cp.apply_weathering(ok, strength=0.065, subdiv=2, tex_name="Z02_KilnEr", scale=0.35)
    c_kln.objects.link(ok)

    # Arched stone-rimmed kiln firebox mouth glowing warmly with charred logs, embers & gentle flames!
    cp.add_box("KilnMouthBack", (kx - 0.18, ky - 1.18, 0.48), (0.85, 0.42, 0.88), (0, 0, -14), mat_hole, c_kln, bevel=0.0)
    for vi in range(9):
        ang = math.pi * (vi + 0.5) / 9.0
        vx = kx - 0.18 + 0.52 * math.cos(ang)
        vz = 0.45 + 0.54 * math.sin(ang)
        cp.add_box(f"KilnArch_{vi}", (vx, ky - 1.32, vz), (0.20, 0.28, 0.18), (0, math.degrees(ang - math.pi * 0.5), -14), mat_stone, c_kln, bevel=0.025)
    # Glowing charcoal bed, burning logs & warm amber firelight pouring out onto courtyard floor!
    cp.add_box("KilnAshApron", (kx - 0.25, ky - 1.55, 0.03), (1.35, 1.05, 0.06), (0, 0, -14), mat_ash, c_kln, bevel=0.02)
    for ci in range(7):
        cp.add_cyl(f"KilnLog_{ci}", (kx - 0.55 + ci * 0.12, ky - 1.55, 0.08),
                   (kx - 0.18 + rng.uniform(-0.18, 0.18), ky - 1.05, 0.24 + rng.uniform(0, 0.12)), 0.045, 0.038, mat_char, c_kln, 6)
    for fl_i in range(4):
        cp.add_cyl(f"KilnFlame_{fl_i}", (kx - 0.22 + rng.uniform(-0.18, 0.18), ky - 1.25, 0.14),
                   (kx - 0.18 + rng.uniform(-0.14, 0.14), ky - 1.22, 0.65 + rng.uniform(0.05, 0.25)), 0.12, 0.02, mat_flame, c_kln, 6)
    cp.add_safe_point_light("KilnFireKey", (kx - 0.35, ky - 1.85, 0.55), 560.0, (1.0, 0.42, 0.06), 0.38, c_kln)
    # Kiln top flue hole glow + wispy smoke curling up through thatch eaves!
    cp.add_cyl("KilnTopFlue", (kx, ky, 1.72), (kx, ky, 1.80), 0.26, 0.22, mat_char, c_kln, 10)
    cp.add_safe_point_light("KilnTopGlow", (kx, ky, 1.92), 110.0, (1.0, 0.38, 0.04), 0.25, c_kln)
    cp.build_hero_smoke_plume("KilnTopSmoke", (kx, ky, 1.85), (kx + 0.6, ky + 0.4, 5.2), 0.42, 1.45, c_kln, dark=0.62, density=0.35)

    # Rustic 4-post Shaggy Thatch Timber Shed sheltering the kiln dome!
    cp.build_zhou_timber_shed("Z02_KilnShed", (kx + 0.15, ky + 0.25, 0.0), 4.65, 3.65, 2.38, 2.88, -10.0,
                              mat_bark, mat_thatch, mat_stone, c_kln, n_cols_x=2)

    # Stacked split firewood pile beside kiln right flank + leaning timber poles against right earthen cut-bank!
    for r in range(5):
        for c_i in range(6 - r):
            cp.add_cyl(f"Firewood_{r}_{c_i}", (kx + 1.42 + c_i * 0.15 + r * 0.07, ky - 0.65, 0.10 + r * 0.14),
                       (kx + 1.52 + c_i * 0.15 + r * 0.07, ky + 0.35, 0.10 + r * 0.14), 0.065, 0.062, mat_bark, c_kln, 7)
    for pi in range(7):
        cp.add_cyl(f"LeanPole_{pi}", (kx + 2.65 + pi * 0.24, ky - 1.45 + rng.uniform(-0.3, 0.3), 0.02),
                   (kx + 3.25 + pi * 0.20, ky - 0.85, rng.uniform(1.85, 2.65)), 0.055, 0.042, mat_bark, c_kln, 6)

    # 5. HERO POTTERY PROPS: 2 Xun Drying Racks + Sculpted Bronze Ding + Charcoal Pan + Baskets + Scanned Workbench/Jars!
    xun_mats = [mat_xun_red, mat_xun_drk, mat_xun_tan]
    build_xun_drying_rack("FG_XunRack",   (-2.15, -1.65), 0.0, 2.25, 0.78, -32.0, mat_wood, xun_mats, mat_hole, c_prp, rng)
    build_xun_drying_rack("Back_XunRack", (-0.85,  2.85), 0.0, 1.85, 0.65,   6.0, mat_wood, xun_mats, mat_hole, c_prp, rng)

    # Center sculpted patinated Zhou bronze Ding + low glowing charcoal hearth pan on ash bed!
    cp.build_hero_bronze_brazier("Z02_HeroDing", (-0.05, 1.15, 0.0), 0.88, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.add_cyl("CenterAshBed", (0.72, 0.55, 0.01), (0.72, 0.55, 0.04), 0.52, 0.45, mat_ash, c_prp, 14)
    cp.build_hero_bronze_brazier("Z02_CoalPan", (0.72, 0.55, 0.0), 0.58, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)

    # Potter's sturdy hand-hewn timber workbench (grounded cleanly, holding stone grinding slab!) + scaled wooden stool!
    bx_w, by_w = 1.65, -0.45
    cp.add_box("BenchTop", (bx_w, by_w, 0.42), (0.76, 0.46, 0.08), (0, 0, -16), mat_wood, c_prp, bevel=0.015)
    for lx in (-0.28, 0.28):
        for ly in (-0.15, 0.15):
            cp.add_box(f"BenchLeg_{lx:+.1f}_{ly:+.1f}", (bx_w + lx, by_w + ly, 0.20), (0.08, 0.08, 0.40), (0, 0, -16), mat_wood, c_prp, bevel=0.01)
    cp.add_cyl("GrindStoneSlab", (bx_w, by_w, 0.46), (bx_w, by_w, 0.55), 0.22, 0.22, mat_stone, c_prp, 16)
    cc0.spawn("stool", "PotterStool_2", (2.55, -0.25, 0.0), scale=2.15, rot_deg=(0, 0, 28), col=c_prp)
    cp.add_cyl("WideXunTray", (2.85, -1.45, 0.02), (2.85, -1.45, 0.14), 0.44, 0.52, mat_xun_red, c_prp, 18)
    for xi in range(9):
        ang = rng.uniform(0, 2 * math.pi)
        rad = rng.uniform(0.05, 0.32)
        build_xun_ocarina(f"TrayXun_{xi}", (2.85 + rad * math.cos(ang), -1.45 + rad * math.sin(ang), 0.06),
                          rng.uniform(0.68, 0.85), (rng.uniform(-35, 35), rng.uniform(-35, 35), rng.uniform(0, 360)),
                          rng.choice(xun_mats), mat_hole, c_prp)

    # Woven reed baskets filled with fired terracotta Xuns!
    for bi, (bx, by, br, bh) in enumerate([(-0.92, -1.75, 0.38, 0.28), (3.85, -0.55, 0.42, 0.46)]):
        cp.build_woven_basket(f"XunBasket_{bi}", (bx, by, 0.0), br, bh, mat_reed, mat_pit, c_prp, filled=False)
        for xi in range(6):
            ang = rng.uniform(0, 2 * math.pi)
            rad = rng.uniform(0.02, br * 0.55)
            build_xun_ocarina(f"BaskXun_{bi}_{xi}", (bx + rad * math.cos(ang), by + rad * math.sin(ang), bh * 0.45),
                              0.72, (rng.uniform(-30, 30), rng.uniform(-30, 30), rng.uniform(0, 360)),
                              rng.choice(xun_mats), mat_hole, c_prp)

    # Dark glazed stoneware water jars, clay bowls & scanned CC0 wooden bucket!
    for ji, (jx, jy, jz, jsc) in enumerate([
        (3.45, -1.15, 0.0, 1.95), (0.45, 2.45, 0.0, 2.15), (-0.15, 2.15, 0.0, 1.85),
        (-3.25, 4.45, 1.25, 2.10), (-1.45, -2.15, 0.0, 1.45),
    ]):
        cc0.spawn(rng.choice(["vase", "jug"]), f"Z02_Jar_{ji}", (jx, jy, jz), scale=jsc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_prp, mat_override=mat_jar)
    cc0.spawn("bucket", "Z02_WaterBucket", (2.15, -1.65, 0.0), scale=0.85, rot_deg=(0, 0, 42), col=c_prp)

    # 6. LUSH RIVERSIDE WILLOWS, MOSSY BOULDERS, EMBANKMENT GRASS & REEDS!
    for i, (k, loc, sc, rot) in enumerate([
        ("tree1", (-11.5, 11.5, 0.3), 2.55, (0, 0,  35)),   # Lush left riverbank willow
        ("tree2", ( -5.8, 17.5, 0.6), 2.15, (0, 0, -52)),   # Misty midground river willow
        ("tree1", (-15.5, 22.0, 0.4), 2.45, (0, 0, 110)),
        ("tree2", ( -1.5, 19.5, 1.8), 1.95, (0, 0, -20)),
    ]):
        cc0.spawn(k, f"Z02_Willow_{i}", loc, scale=sc, rot_deg=rot, col=c_nat)

    # Craggy grey mossy limestone rocks embedded at foreground pit edges (matching concept art!)
    for i, (k, loc, sc) in enumerate([
        ("moss_rk", (-3.55, -2.55, 0.35), 0.72),
        ("moss_rk", ( 4.45, -1.75, 0.45), 0.78),
        ("boulder", (-1.95, -3.15, 0.25), 0.55),
    ]):
        cc0.spawn(k, f"Z02_RimRock_{i}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat, mat_override=mat_stone)

    # Wild grass, bermuda & ferns STRICTLY grounded on exact terrain height (ZERO floating ferns!)
    def sample_z(wx, wy):
        d_p = math.hypot((wx - 0.6) * 0.72, (wy - 0.8) * 0.82)
        if wx < -5.2 and wy > 6.2:
            r_c = -10.8 + 2.4 * math.sin(wy * 0.14)
            dr = abs(wx - r_c)
            return 0.25 if dr < 3.6 else min(2.6, 0.25 + (dr - 3.6) * 0.65)
        if d_p < 4.6:
            return 0.02
        rim = min(1.0, max(0.0, (d_p - 4.6) / 2.0))
        hm = 2.65 if (wy > 4.2 or wx > 4.0) else (1.25 if (wx < -3.6 and wy < 6.8) else 1.35)
        return (rim ** 1.25) * hm + 0.18 * math.sin(wx * 0.8 + wy * 0.6)

    for i in range(95):
        if i < 65:
            ang = rng.uniform(-0.35, 2.35)
            rad = rng.uniform(5.6, 9.2)
            gx, gy = 0.6 + rad * math.cos(ang), 0.8 + rad * math.sin(ang)
            gz = sample_z(gx, gy) - 0.08
        else:
            gx = rng.uniform(-14.5, -6.2)
            gy = rng.uniform(8.5, 24.0)
            gz = max(0.62, sample_z(gx, gy) - 0.06)
        cc0.spawn(rng.choice(["grass", "bermuda", "fern"]), f"Z02_Veg_{i}",
                  (gx, gy, gz), scale=rng.uniform(0.95, 1.65), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 7. 26mm Elevated 3/4 Courtyard Camera (exact 1:1 framing of pit kiln, drying racks, creek & distant ramparts!)
    cam_d = bpy.data.cameras.new("Z02_HeroCam")
    cam_d.lens = 26.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 280.0
    cam_o = bpy.data.objects.new("Z02_HeroCam", cam_d)
    cam_o.location = (0.35, -6.25, 3.75)
    direction = Vector((0.35, 3.25, 1.05)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z02_陶埙补器人破窑小院.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z02_陶埙补器人破窑小院.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z02 v15 True Photogrammetry Cinema Xun Kiln Yard rendered: {out_jpg}")


if __name__ == "__main__":
    build_z02_photoreal()
