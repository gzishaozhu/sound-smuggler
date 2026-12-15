# -*- coding: utf-8 -*-
"""
Z01 南郭水关与夯土双阙 · v15 真·实拍摄影测量电影级 3A 重构版
彻底消除 CG 塑料感与火柴人模型，全面启用 m02_cinema_props v2.0 实拍着色与几何位移引擎：
- 4K 真实多云阴天 HDRI 天穹（保留真实翻涌云层明暗层次，绝不死灰涂平！）+ 层次山谷雾；
- 59 套 2K 实拍摄影测量 PBR 库深度混用（mud_cracked_dry_03 / red_mud_stones / medieval_wall_02 /
  rock_pitted_mossy / cliff_side / stony_dirt_path / weathered_planks / reed_roof_04 / roof_slates_02），
  全材质启用 World-Space 2K Normal + ARM 微观 AO + Cycles 几何缝隙 AO + 雨痕水渍 + 真几何位移！
- 零塑料假人：纯粹 3A 电影级写实环境与建筑，真实湍急橄榄翠绿河水与水闸翻涌白浪、风蚀夯土双阙、
  巨石乱砌三孔水关、左岸铸铜连窑翻滚黑烟、右高崖王城明堂重檐剪影！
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


def add_eroded_box(name, loc, size, rot_deg, mat, col, bevel=0.04, subdiv=2, erode=0.055):
    o = cp.add_box(name, loc, size, rot_deg, mat, col, bevel=bevel)
    if erode > 0:
        cp.apply_weathering(o, strength=erode, subdiv=subdiv, tex_name=f"{name}_Er", scale=0.45)
    return o


def build_hero_watchtower(name, cx, cy, z_water, mat_stone, mat_earth, mat_wood, mat_thatch,
                          mat_bronze, mat_char, mat_flame, mat_smoke, col, rng, has_door=False):
    """Monumental battered Zhou watchtower: cyclopean mossy stone base + eroded rammed-earth shaft + timber belfry + shaggy thatch pyramid!"""
    # 1. Irregular cyclopean mossy stone foundation (actual staggered 3D blocks on front & sides — ZERO flat concrete!)
    add_eroded_box(f"{name}_StCore", (cx, cy, z_water + 1.65), (5.8, 5.8, 4.4), (0, 0, 0), mat_stone, col, bevel=0.06, subdiv=2, erode=0.06)
    cp.build_cyclopean_wall(f"{name}_StFront", (cx - 3.35, cy - 3.10), (cx + 3.35, cy - 3.10), z_water - 0.5, 4.15, 0.95, mat_stone, col, rng, course_h=0.44, block_w=0.84)
    cp.build_cyclopean_wall(f"{name}_StSideL", (cx - 3.25, cy - 3.10), (cx - 3.25, cy + 3.10), z_water - 0.5, 4.15, 0.90, mat_stone, col, rng, course_h=0.44, block_w=0.84)
    cp.build_cyclopean_wall(f"{name}_StSideR", (cx + 3.25, cy - 3.10), (cx + 3.25, cy + 3.10), z_water - 0.5, 4.15, 0.90, mat_stone, col, rng, course_h=0.44, block_w=0.84)

    # 2. Battered weathered rammed-earth tower shaft (Z = 3.5 .. 10.6m, tapering 5.4m -> 4.3m)
    bm = bmesh.new()
    rings = []
    segs = 12
    for iz in range(8):
        t = iz / 7.0
        hw = 2.75 - 0.58 * t
        z = z_water + 3.45 + t * 7.25
        # Rounded-corner battered square perimeter with organic erosion jitter
        ring = []
        pts = [
            (-hw, -hw), (0, -hw), (hw, -hw),
            (hw, 0), (hw, hw), (0, hw),
            (-hw, hw), (-hw, 0),
        ]
        for px, py in pts:
            jx = rng.uniform(-0.04, 0.04)
            jy = rng.uniform(-0.04, 0.04)
            ring.append(bm.verts.new((px + jx, py + jy, z)))
        rings.append(ring)
    for iz in range(len(rings) - 1):
        n = len(rings[iz])
        for i in range(n):
            ni = (i + 1) % n
            bm.faces.new((rings[iz][i], rings[iz][ni], rings[iz + 1][ni], rings[iz + 1][i]))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(f"{name}_EarthShaft")
    bm.to_mesh(m); bm.free()
    o_sh = bpy.data.objects.new(f"{name}_EarthShaft", m)
    o_sh.location = (cx, cy, 0.0)
    for p in o_sh.data.polygons: p.use_smooth = True
    o_sh.data.materials.append(mat_earth)
    cp.apply_weathering(o_sh, strength=0.085, subdiv=3, tex_name=f"{name}_ShEr", scale=0.38)
    col.objects.link(o_sh)

    # Embedded subtle timber scaffold tie-beam stubs (authentic Zhou rammed-earth putlog holes/pegs!)
    for row_z in (z_water + 5.6, z_water + 8.2):
        for off in (-1.35, 0.0, 1.35):
            cp.add_box(f"{name}_PutlogF_{row_z:.1f}_{off:+.1f}", (cx + off, cy - 2.38, row_z), (0.18, 0.45, 0.18), (0, 0, 0), mat_wood, col, bevel=0.015)

    # Timber portal doorway on bridge side of left tower
    if has_door:
        mat_blk = bpy.data.materials.new(f"{name}_DoorDark")
        mat_blk.use_nodes = True
        mat_blk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.012, 0.012, 1.0)
        cp.add_box(f"{name}_DoorVoid", (cx + 2.45, cy - 0.15, z_water + 4.95), (0.55, 1.45, 2.35), (0, 0, 0), mat_blk, col, bevel=0.0)
        cp.add_box(f"{name}_DoorLin",  (cx + 2.55, cy - 0.15, z_water + 6.22), (0.65, 2.15, 0.28), (0, 0, 0), mat_wood, col, bevel=0.02)

    # 3. Overhanging Timber Watchtower Deck, Balustrade & 4 Corner Belfry Posts (Z = 10.7 .. 13.4m)
    tz = z_water + 10.70
    cp.add_box(f"{name}_DeckBase", (cx, cy, tz + 0.16), (5.35, 5.35, 0.34), (0, 0, 0), mat_wood, col, bevel=0.025)
    # Corbel joists supporting balcony overhang
    for off in (-2.0, -1.0, 0.0, 1.0, 2.0):
        cp.add_box(f"{name}_JoistX_{off:+.1f}", (cx + off, cy, tz - 0.08), (0.18, 5.55, 0.22), (0, 0, 0), mat_wood, col, bevel=0.015)
        cp.add_box(f"{name}_JoistY_{off:+.1f}", (cx, cy + off, tz - 0.08), (5.55, 0.18, 0.22), (0, 0, 0), mat_wood, col, bevel=0.015)
    # Slatted perimeter wooden railing
    for sgn in (-2.48, 2.48):
        for rh in (0.45, 0.96):
            cp.add_box(f"{name}_RailX_{sgn:+.1f}_{rh:.1f}", (cx, cy + sgn, tz + 0.25 + rh), (5.15, 0.12, 0.14), (0, 0, 0), mat_wood, col, bevel=0.01)
            cp.add_box(f"{name}_RailY_{sgn:+.1f}_{rh:.1f}", (cx + sgn, cy, tz + 0.25 + rh), (0.12, 5.15, 0.14), (0, 0, 0), mat_wood, col, bevel=0.01)
        for bi in range(-4, 5):
            cp.add_box(f"{name}_BalX_{sgn:+.1f}_{bi}", (cx + bi * 0.56, cy + sgn, tz + 0.72), (0.09, 0.09, 0.92), (0, 0, 0), mat_wood, col, bevel=0.008)
            cp.add_box(f"{name}_BalY_{sgn:+.1f}_{bi}", (cx + sgn, cy + bi * 0.56, tz + 0.72), (0.09, 0.09, 0.92), (0, 0, 0), mat_wood, col, bevel=0.008)
    # 4 Main timber roof posts + knee braces
    for px in (-1.92, 1.92):
        for py in (-1.92, 1.92):
            cp.add_box(f"{name}_Post_{px:+.1f}_{py:+.1f}", (cx + px, cy + py, tz + 1.55), (0.28, 0.28, 2.75), (0, 0, 0), mat_wood, col, bevel=0.02)
    # 4. Thick Shaggy Pyramidal Thatch Roof (Z = 13.3 .. 15.8m) with displaced organic straw layers!
    bm_r = bmesh.new()
    n_tiers = 6
    r_rings = []
    for k in range(n_tiers):
        t = k / (n_tiers - 1)
        hw = 3.55 * (1.0 - 0.84 * t) + 0.15
        z = tz + 2.55 + t * 2.45
        r_rings.append([
            bm_r.verts.new((-hw, -hw, z)), bm_r.verts.new((0, -hw, z)), bm_r.verts.new((hw, -hw, z)),
            bm_r.verts.new((hw, 0, z)),    bm_r.verts.new((hw, hw, z)),  bm_r.verts.new((0, hw, z)),
            bm_r.verts.new((-hw, hw, z)),  bm_r.verts.new((-hw, 0, z)),
        ])
    for k in range(n_tiers - 1):
        for i in range(8):
            ni = (i + 1) % 8
            bm_r.faces.new((r_rings[k][i], r_rings[k][ni], r_rings[k + 1][ni], r_rings[k + 1][i]))
    bm_r.faces.new(r_rings[0][::-1])
    bm_r.faces.new(r_rings[-1])
    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    mr = bpy.data.meshes.new(f"{name}_ThatchRoof")
    bm_r.to_mesh(mr); bm_r.free()
    o_rf = bpy.data.objects.new(f"{name}_ThatchRoof", mr)
    o_rf.location = (cx, cy, 0.0)
    for p in o_rf.data.polygons: p.use_smooth = True
    o_rf.data.materials.append(mat_thatch)
    cp.apply_weathering(o_rf, strength=0.095, subdiv=2, tex_name=f"{name}_RfEr", scale=0.28)
    col.objects.link(o_rf)
    # Lit watchfire brazier glowing vividly inside belfry & warming the thatched underside!
    cp.build_hero_bronze_brazier(f"{name}_WatchFire", (cx, cy, tz + 0.34), 1.15, mat_bronze, mat_char, mat_flame, mat_smoke, col, rng, lit=True, smoke=False)
    cp.add_safe_point_light(f"{name}_BelfryWarm", (cx, cy, tz + 1.45), 1450.0, (1.0, 0.46, 0.08), 0.75, col)


def build_z01_photoreal():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10115)

    # 1. REAL 4K Moody Brooding Overcast Storm Clouds + Soft Front-Left Key (DEEP film contrast, ZERO washed-out flash!)
    cp.setup_overcast_hdri_world(scene, strength=0.92, rot_deg=44.0, sun_elev=36.0, sun_azim=-36.0,
                                 sun_energy=1.35, preset="overcast_clouds", sky_sat=0.30, sky_contrast=0.34,
                                 sun_color=(0.90, 0.94, 0.98))
    cp.setup_cinema_render(scene, samples=128, mist_start=36.0, mist_depth=165.0,
                           mist_color=(0.48, 0.54, 0.53), mist_strength=0.64, exposure=-0.08)

    # Subtle cool river water-bounce fill (just enough to reveal damp timber sluice planks without flattening shadows!)
    ad = bpy.data.lights.new("Z01_RiverBounceFill", type='AREA')
    ad.energy = 240.0
    ad.color = (0.76, 0.85, 0.86)
    ad.shape = 'RECTANGLE'
    ad.size = 28.0
    ad.size_y = 6.0
    ao_l = bpy.data.objects.new("Z01_RiverBounceFill", ad)
    ao_l.location = (0.0, -16.0, 5.5)
    ao_l.rotation_euler = (math.radians(78), 0.0, 0.0)
    ao_l.visible_camera = False
    ao_l.visible_glossy = False
    scene.collection.objects.link(ao_l)

    c_wat = cp.make_col("Z01_River_Banks")
    c_brg = cp.make_col("Z01_Watergate_Towers")
    c_fnd = cp.make_col("Z01_Foundry_Citadel")
    c_prp = cp.make_col("Z01_Braziers_Props")
    c_nat = cp.make_col("Z01_Trees_Reeds_Rocks")
    c_cam = cp.make_col("Z01_Camera")

    # 2. v2.0 TRUE PHOTOGRAMMETRY 2K PBR MATERIALS (deep earthy moody values matching live-action film!)
    mat_earth  = cp.make_hero_rammed_earth_mat("Z01_HeroEarth", "clay_plaster", "sandstone_cracks", scale=0.38, sat=0.76, val=0.66, ground_z=2.8, disp_scale=0.025)
    mat_stone  = cp.make_box_pbr_mat("Z01_CycloWaterStone", "mossy_stone_wall", scale=0.40, sat=0.48, val=0.68, rough_bias=0.02, bump_str=0.76, moss_tint=0.48, rain_streaks=0.32, ground_dirt_z=-0.2, ao_strength=0.62, disp_scale=0.032)
    mat_cobble = cp.make_box_pbr_mat("Z01_ForeCourtStone",  "stony_dirt_path", scale=0.42, sat=0.58, val=0.56, rough_bias=-0.02, bump_str=0.68, wet_puddle=0.32, moss_tint=0.42, ao_strength=0.58)
    mat_mud    = cp.make_box_pbr_mat("Z01_RiverMudBank",    "mud_forest", scale=0.34, sat=0.64, val=0.48, rough_bias=0.04, bump_str=0.65, wet_puddle=0.22, moss_tint=0.52, ao_strength=0.58)
    mat_cliff  = cp.make_box_pbr_mat("Z01_LimestoneCliff",  "cliff_side", scale=0.14, sat=0.42, val=0.58, rough_bias=0.06, bump_str=0.78, moss_tint=0.46, ao_strength=0.58, disp_scale=0.045)
    mat_wood   = cp.make_box_pbr_mat("Z01_WeathTimber",     "weathered_planks", scale=0.52, sat=0.46, val=0.34, rough_bias=0.06, bump_str=0.64, ao_strength=0.68)
    mat_sluice = cp.make_box_pbr_mat("Z01_WetSluiceWood",   "wood_planks_dirt", scale=0.46, sat=0.42, val=0.28, rough_bias=-0.06, bump_str=0.68, wet_puddle=0.35, ground_dirt_z=-0.2, ao_strength=0.62)
    mat_thatch = cp.make_box_pbr_mat("Z01_ShaggyThatch",    "reed_roof_04", scale=1.15, sat=0.72, val=0.46, rough_bias=0.14, bump_str=0.95, ao_strength=0.72, disp_scale=0.055)
    mat_tile   = cp.make_box_pbr_mat("Z01_CitadelSlate",    "clay_roof_tiles_02", scale=0.36, sat=0.20, val=0.32, rough_bias=0.04, bump_str=0.55, ao_strength=0.58)
    mat_clay   = cp.make_box_pbr_mat("Z01_DarkStoneware",   "brown_mud_02", scale=0.95, sat=0.48, val=0.26, rough_bias=-0.05, bump_str=0.38, ao_strength=0.52)
    mat_cloth  = cp.make_box_pbr_mat("Z01_HempAwning",      "plastered_wall_02", scale=0.75, sat=0.38, val=0.30, rough_bias=0.18, bump_str=0.32, ao_strength=0.58)
    mat_bronze = cp.make_sculpted_bronze_mat("Z01_HeroSculptedBronze")
    mat_river  = cp.make_hero_river_mat("Z01_TurbulentRiver", foam_box=(-10.2, 10.2, -6.5, 2.2))
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("Z01")

    cc0 = cp.CC0Library()
    zw = 0.0

    # 3. TURBULENT OLIVE-JADE RIVER & CRAGGY MOSSY RIVERBANKS (Continuous organic terrain!)
    cp.add_box("RiverBedDeep", (0.0, 22.0, -2.4), (95.0, 140.0, 1.2), (0, 0, 0), mat_mud, c_wat, bevel=0.0)
    # Subdivided smooth water plane spanning foreground creek through watergate into open inner river bay!
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=48, y_segments=64, size=1.0)
    bmesh.ops.scale(bm_w, vec=(36.0, 68.0, 1.0), verts=bm_w.verts)
    mw = bpy.data.meshes.new("Z01_RiverSurface")
    bm_w.to_mesh(mw); bm_w.free()
    ow = bpy.data.objects.new("Z01_RiverSurface", mw)
    ow.location = (0.0, 24.0, zw)
    for p in ow.data.polygons: p.use_smooth = True
    ow.data.materials.append(mat_river)
    c_wat.objects.link(ow)

    # Left & Right organic displaced riverbanks (strictly below RightPlazaDeck Z=2.65 so ZERO terrain clipping!)
    cp.build_layered_mist_mountains("LeftBankTerrain", (-48.0, -9.2), (-32.0, 38.0), -1.2,
                                    lambda x, y: min(3.4, max(0.0, (-9.2 - x) * 0.22) + 0.45 * math.sin(y * 0.18) + (1.4 if y > 2.5 else 0.0)),
                                    mat_mud, cc0, c_wat, rng, n_trees=0)
    cp.build_layered_mist_mountains("RightBankTerrain", (9.4, 48.0), (-32.0, 34.0), -1.4,
                                    lambda x, y: min(2.2, max(0.0, (x - 9.4) * 0.18) + 0.35 * math.cos(y * 0.16)),
                                    mat_mud, cc0, c_wat, rng, n_trees=0)

    # 4. HERO CENTERPIECE: 3-Bay Cyclopean Stone Watergate Bridge + Sluice Gates + Twin Eroded Watchtowers!
    # Twin Hero Watchtowers flanking the 19.6m watergate span!
    build_hero_watchtower("Tower_L", -12.6, 0.0, zw, mat_stone, mat_earth, mat_wood, mat_thatch, mat_bronze, mat_char, mat_flame, mat_smoke, c_brg, rng, has_door=True)
    build_hero_watchtower("Tower_R",  12.6, 0.0, zw, mat_stone, mat_earth, mat_wood, mat_thatch, mat_bronze, mat_char, mat_flame, mat_smoke, c_brg, rng, has_door=False)

    # Two colossal stone cutwater bridge piers flanking the central arch (X = -3.8 & +3.8)
    for px in (-3.8, 3.8):
        add_eroded_box(f"CutwaterPier_{px:+.1f}", (px, 0.0, 2.25), (2.45, 5.4, 5.8), (0, 0, 0), mat_stone, c_brg, bevel=0.06, subdiv=2, erode=0.075)
        add_eroded_box(f"CutwaterNose_{px:+.1f}", (px, -2.75, 1.95), (1.75, 1.55, 4.8), (0, 0, 45), mat_stone, c_brg, bevel=0.05, subdiv=2, erode=0.065)

    # Central Radial Stone-Voussoir Semicircular Water Arch (spanning X = -2.6..+2.6, crown Z = 4.65m)
    arch_r = 2.85
    for vi in range(13):
        ang = math.pi * (vi + 0.5) / 13.0
        ax = arch_r * math.cos(ang)
        az = 1.95 + arch_r * math.sin(ang) * 0.92
        add_eroded_box(f"ArchVous_{vi}", (ax, 0.0, az), (0.85, 4.45, 0.78), (0, math.degrees(ang - math.pi * 0.5), 0),
                       mat_stone, c_brg, bevel=0.04, subdiv=1, erode=0.035)
    # Stone spandrel masonry bridging between arch, piers & flanking sluice bays + bridge roadway!
    add_eroded_box("BridgeSpandrel_L", (-6.9, 0.0, 4.85), (6.4, 4.35, 1.45), (0, 0, 0), mat_stone, c_brg, bevel=0.05, subdiv=2, erode=0.05)
    add_eroded_box("BridgeSpandrel_R", ( 6.9, 0.0, 4.85), (6.4, 4.35, 1.45), (0, 0, 0), mat_stone, c_brg, bevel=0.05, subdiv=2, erode=0.05)
    add_eroded_box("BridgeCrownDeck",  ( 0.0, 0.0, 5.38), (20.4, 4.55, 0.65), (0, 0, 0), mat_stone, c_brg, bevel=0.04, subdiv=2, erode=0.04)

    # Flanking Heavy Weathered-Timber Sluice Portcullis Gates in Left & Right Bays (X = -6.8 & +6.8)!
    for side, sx in (("L", -6.8), ("R", 6.8)):
        for plank_i in range(9):
            px = sx - 2.0 + plank_i * 0.50
            cp.add_box(f"SluicePlank_{side}_{plank_i}", (px, -0.35, 2.35), (0.44, 0.24, 4.35), (0, 0, 0), mat_sluice, c_brg, bevel=0.015)
            # Spiked bottom timber teeth dipping toward rushing whitewater!
            cp.add_cyl(f"SluiceSpike_{side}_{plank_i}", (px, -0.35, 0.28), (px, -0.35, -0.18), 0.14, 0.02, mat_sluice, c_brg, 6)
        for rz in (1.15, 2.55, 3.85):
            cp.add_box(f"SluiceCross_{side}_{rz:.1f}", (sx, -0.52, rz), (4.65, 0.22, 0.28), (0, 0, 0), mat_wood, c_brg, bevel=0.015)

    # Sculpted Stone Bridge Battlement Parapet + 4 Lit Zhou Bronze Tripod Braziers!
    for sy in (-2.05, 2.05):
        cp.add_box(f"ParapetCurb_{sy:+.1f}", (0.0, sy, 5.92), (20.0, 0.52, 0.48), (0, 0, 0), mat_stone, c_brg, bevel=0.03)
        for ix in range(-9, 10, 2):
            add_eroded_box(f"Merlon_{sy:+.1f}_{ix}", (float(ix), sy, 6.45), (1.18, 0.46, 0.62), (0, 0, 0), mat_stone, c_brg, bevel=0.03, subdiv=1, erode=0.03)
    for bx in (-6.2, -2.8, 2.8, 6.2):
        cp.build_hero_bronze_brazier(f"BridgeDing_{bx:+.1f}", (bx, -1.95, 6.72), 0.82, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)

    # 5. WING RAMMED-EARTH CURTAIN WALLS + LEFT FOUNDRY KILNS WITH BILLOWING DARK SMOKE PLUMES!
    cp.build_rammed_earth_wall("LeftCurtainWall",  (-32.0, 1.5), (-15.5, 1.5), 1.6, 5.2, 2.2, mat_earth, None, c_fnd, rng, thatch_cap=False, erode_top=0.14)
    cp.build_rammed_earth_wall("RightCurtainWall", ( 15.5, 1.5), ( 34.0, 1.5), 1.6, 5.2, 2.2, mat_earth, None, c_fnd, rng, thatch_cap=False, erode_top=0.14)
    # Recessed weathered timber vertical wall ribs along curtain wall fronts (matching concept art!)
    for wx in list(range(-29, -15, 2)) + list(range(17, 31, 2)):
        cp.add_box(f"WallRib_{wx}", (float(wx), 0.35, 4.15), (0.22, 0.32, 4.6), (0, 0, 0), mat_wood, c_fnd, bevel=0.015)

    # Left Midground Bronze Foundry Yard: 2 Tall Clay Smelting Kilns + 3 Shaggy Thatch Sheds + Dramatic Dark Smoke Plumes!
    for ki, (kx, ky, kz, sc) in enumerate([(-21.5, 9.5, 4.2, 1.45), (-5.2, 18.5, 3.6, 1.38)]):
        cp.add_cyl(f"FoundryKiln_{ki}", (kx, ky, kz), (kx, ky, kz + 4.8 * sc), 1.75 * sc, 0.72 * sc, mat_earth, c_fnd, 16)
        cp.add_box(f"KilnHearth_{ki}", (kx + 0.5, ky - 1.35 * sc, kz + 1.05 * sc), (1.15 * sc, 0.75 * sc, 1.35 * sc), (0, 0, 18), mat_char, c_fnd, bevel=0.04)
        cp.add_safe_point_light(f"KilnGlow_{ki}", (kx + 0.8, ky - 2.2, kz + 1.6), 950.0, (1.0, 0.42, 0.05), 0.85, c_fnd)
        cp.add_safe_point_light(f"KilnTop_{ki}",  (kx, ky, kz + 5.1 * sc), 650.0, (1.0, 0.44, 0.06), 0.55, c_fnd)
        # Subtle wispy drifting charcoal smoke curls above kiln chimney (NO hard straight cone edges in sky!)
        for pi in range(4):
            t_p = pi / 3.0
            px_s = kx - t_p * 7.5 + rng.uniform(-0.8, 0.8)
            py_s = ky + t_p * 2.5
            pz_s = kz + 5.0 * sc + t_p * 8.5
            cp.build_hero_smoke_plume(f"KilnSmoke_{ki}_{pi}", (px_s, py_s, pz_s - 1.2), (px_s - 2.2, py_s + 0.8, pz_s + 2.6), 1.4 + t_p * 1.4, 2.2 + t_p * 2.2, c_fnd, dark=0.14, density=0.45 - t_p * 0.10)
    for si, (sx, sy, sz, sw, sd) in enumerate([(-25.5, 9.5, 4.5, 8.5, 4.5), (-12.5, 17.5, 3.8, 7.8, 4.2), (1.5, 19.5, 3.6, 6.8, 3.8)]):
        cp.build_zhou_timber_shed(f"FoundryShed_{si}", (sx, sy, sz), sw, sd, 2.4, 3.0, rng.uniform(-8, 8), mat_wood, mat_thatch, mat_stone, c_fnd, n_cols_x=4)

    # 6. RIGHT FOREGROUND STONE LANDING + STAIRS + HERO SCULPTED BRONZE DINGS & LEFT GUARD TERRACE!
    # Right foreground stepped stone plaza & crumbling stone parapet overlooking the river (Y = -18..-5, X = 10..24)
    add_eroded_box("RightPlazaDeck", (17.2, -10.8, 1.35), (13.5, 14.2, 2.8), (0, 0, -4), mat_cobble, c_brg, bevel=0.05, subdiv=2, erode=0.045)
    cp.build_cyclopean_wall("RightPlazaWall_W", (10.5, -16.5), (10.5, -5.2), 0.0, 3.45, 0.92, mat_stone, c_brg, rng, course_h=0.38, block_w=0.76)
    # Mossy stone steps descending toward bottom-right corner
    for st in range(7):
        add_eroded_box(f"RightFGStep_{st}", (13.4 + st * 0.15, -16.8 - st * 0.58, 2.65 - st * 0.28),
                       (3.8, 0.62, 0.34), (0, 0, -4), mat_stone, c_brg, bevel=0.03, subdiv=1, erode=0.025)
    # Monumental sculpted patinated bronze Ding + 2 lit braziers + ceramic jars + barrels + tucked hemp awning!
    cp.build_hero_bronze_brazier("HeroDing_FGR", (18.8, -14.2, 2.75), 1.48, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=True)
    cp.build_hero_bronze_brazier("Braz_FGR1",    (11.8, -14.0, 2.75), 0.92, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)
    cp.build_hero_bronze_brazier("Braz_FGR2",    (15.2,  -9.8, 2.75), 0.88, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)
    # Replace blocky awning slab with grounded wooden crate & bucket props on right plaza!
    cc0.spawn("crate",  "FGR_Crate",  (20.6, -9.8, 2.75), scale=1.15, rot_deg=(0, 0, -14), col=c_prp)
    cc0.spawn("bucket", "FGR_Bucket", (19.6, -12.6, 2.75), scale=1.10, rot_deg=(0, 0,  22), col=c_prp)
    for ji, (jx, jy, jsc) in enumerate([(18.2, -8.8, 2.1), (19.5, -9.2, 1.85), (14.2, -7.2, 2.0)]):
        cc0.spawn("vase", f"FGR_Jar_{ji}", (jx, jy, 2.75), scale=jsc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_prp, mat_override=mat_clay)
    cc0.spawn("barrel", "FGR_Barrels", (20.2, -11.5, 2.75), scale=1.05, rot_deg=(0, 0, 24), col=c_prp)

    # Left Foreground Bank: Stone steps, bronze cauldron, lit brazier, thatched guard shed & leaning weapon rack!
    for st in range(6):
        add_eroded_box(f"LeftFGStep_{st}", (-15.5, -9.5 - st * 0.56, 2.1 - st * 0.24), (3.4, 0.58, 0.32), (0, 0, 12), mat_stone, c_brg, bevel=0.03, subdiv=1, erode=0.02)
    cp.build_hero_bronze_brazier("HeroDing_FGL", (-19.2, -8.2, 2.15), 1.15, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("Braz_FGL",     (-14.2, -6.5, 2.15), 0.84, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=True, smoke=False)
    cp.build_zhou_timber_shed("LeftGuardShed",   (-21.2, -5.2, 2.15), 4.6, 3.6, 2.35, 2.80, 12.0, mat_wood, mat_thatch, mat_stone, c_prp, n_cols_x=3)
    cc0.spawn("barrel", "FGL_Barrels", (-16.8, -7.5, 2.15), scale=0.95, rot_deg=(0, 0, -18), col=c_prp)

    # 7. UPPER-RIGHT MISTY LIMESTONE CLIFF + ROYAL CITADEL RAMPARTS + MINGTANG DOUBLE-EAVE PALACE HALL!
    # Cleanly capped cliff plateau (max 16.5m!) so the ENTIRE Royal Citadel Wall, 3 Watchtowers & Mingtang Hall tower proudly against the sky!
    cp.build_layered_mist_mountains("RoyalCitadelCliff", (-4.0, 95.0), (48.0, 118.0), -2.0,
                                    lambda x, y: min(16.5, max(0.0, (x + 4.0) * 1.15) * min(1.0, max(0.0, (y - 46.0) / 10.0))) + 1.4 * math.sin(x * 0.14) + 1.1 * math.cos(y * 0.16),
                                    mat_cliff, cc0, c_fnd, rng, n_trees=8)
    # Royal Citadel Battered Rammed-Earth Wall & Bastions crowning the cliff (Z = 14.2 .. 22.0m)!
    cz = 14.2
    cp.build_rammed_earth_wall("RoyalWallMain", (7.5, 62.0), (68.0, 62.0), cz, 7.6, 3.8, mat_earth, None, c_fnd, rng, thatch_cap=False, erode_top=0.06)
    for bx in (13.0, 32.0, 56.0):
        add_eroded_box(f"RoyalBastion_{bx:.0f}", (bx, 60.5, cz + 4.0), (6.5, 5.2, 8.4), (0, 0, 0), mat_earth, c_fnd, bevel=0.08, subdiv=1, erode=0.05)
        cp.build_zhou_timber_shed(f"RoyalWatch_{bx:.0f}", (bx, 60.5, cz + 8.1), 5.6, 5.2, 3.2, 3.2, 0.0, mat_wood, mat_tile, mat_stone, c_fnd, n_cols_x=3, gable=True, ridge_h=2.2)
    # Monumental Double-Eave Hipped Mingtang Palace Hall towering behind the citadel wall (dark slate tiles + solid core!)
    mz = cz + 6.2
    cp.add_box("MingtangPodium", (31.5, 72.0, mz + 1.8), (24.0, 14.0, 3.8), (0, 0, 0), mat_stone, c_fnd, bevel=0.06)
    cp.add_box("MingtangCore1",  (31.5, 72.0, mz + 5.8), (18.5,  9.5, 4.4), (0, 0, 0), mat_wood,  c_fnd, bevel=0.04)
    cp.build_zhou_timber_shed("MingtangLower", (31.5, 72.0, mz + 3.6), 22.0, 12.0, 4.6, 4.6, 0.0, mat_wood, mat_tile, mat_stone, c_fnd, n_cols_x=7, gable=True, ridge_h=3.2)
    cp.add_box("MingtangCore2",  (31.5, 72.0, mz + 9.8), (13.5,  6.8, 3.4), (0, 0, 0), mat_wood,  c_fnd, bevel=0.04)
    cp.build_zhou_timber_shed("MingtangUpper", (31.5, 72.0, mz + 8.2), 16.5,  8.8, 3.6, 3.6, 0.0, mat_wood, mat_tile, mat_stone, c_fnd, n_cols_x=5, gable=True, ridge_h=3.6)
    # Distant smoke plume rising behind citadel wall
    cp.build_hero_smoke_plume("CitadelSmoke", (18.0, 68.0, cz + 6.5), (4.0, 74.0, cz + 25.0), 1.6, 6.2, c_fnd, dark=0.18, density=0.95)

    # Distant misty mountain ridges across the far left & center valley
    cp.build_layered_mist_mountains("FarValleyMtns_1", (-115.0, 45.0), (58.0, 135.0), -1.0,
                                    lambda x, y: 12.5 + 8.5 * math.sin(x * 0.04) + 6.5 * math.cos(y * 0.05) + max(0.0, (-x - 10.0) * 0.14),
                                    mat_cliff, cc0, c_nat, rng, n_trees=18)

    # 8. LUSH FRAMING WILLOWS/TREES (ALL TRUNKS FIRMLY GROUNDED!), RIVERBANK BOULDERS, REEDS & WILD GRASS!
    for i, (k, loc, sc, rot) in enumerate([
        ("tree1", (-19.2, -19.5, 0.8), 2.85, (0, 0,  22)),   # Dramatic left framing weeping tree!
        ("tree2", ( 23.8,  -3.2, 1.8), 2.85, (0, 0, -45)),   # Right wall weeping canopy (firmly rooted in plaza soil!)
        ("tree1", (  6.5,  28.5, 0.6), 2.45, (0, 0,  75)),   # Inner river bay lone willow
        ("tree2", (-28.0,  24.0, 3.8), 2.75, (0, 0, 115)),
        ("tree1", ( 22.5,  22.0, 3.0), 2.45, (0, 0, -90)),
    ]):
        cc0.spawn(k, f"Z01_Tree_{i}", loc, scale=sc, rot_deg=rot, col=c_nat)

    # Mossy craggy wet limestone river boulders framing lower-left & lower-right water edges (matching cool mossy stone!)
    for i, (k, loc, sc) in enumerate([
        ("moss_rk", (-13.2, -13.5, 0.3), 1.75), ("moss_rk", (-10.4, -10.2, -0.1), 1.35),
        ("moss_rk", (  9.6, -15.8, 0.2), 1.85), ("boulder", (  7.8, -14.2, -0.2), 1.25),
        ("moss_rk", ( 10.5,  -4.2, 0.1), 1.35), ("boulder", ( -9.2,  -6.8, -0.2), 1.15),
    ]):
        cc0.spawn(k, f"Z01_BankRk_{i}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat, mat_override=mat_cliff)

    # Dense riverside reeds, ferns & wild grass tufts STRICTLY on the banks (abs(x) >= 9.2 — ZERO floating ferns in water!)
    for i in range(68):
        side = -1 if i < 36 else 1
        rx = side * rng.uniform(9.2, 18.5)
        ry = rng.uniform(-24.5, -2.5)
        rz = 0.05 if abs(rx) < 10.8 else rng.uniform(0.55, 2.05)
        cc0.spawn(rng.choice(["grass", "bermuda", "fern", "shrub"]), f"Z01_Reed_{i}",
                  (rx, ry, rz), scale=rng.uniform(0.95, 1.85), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # Low drifting silver mist ribbon skimming gently above the foreground dark jade river!
    cp.build_hero_smoke_plume("RiverMistRibbon", (-9.5, -15.0, 0.8), (5.5, -10.5, 1.2), 2.4, 3.6, c_wat, dark=0.72, density=0.14)

    # 9. 24mm Dynamic 3/4 Diagonal Cinema Watergate Camera (1:1 composition matching concept art: right tower looms large!)
    cam_d = bpy.data.cameras.new("Z01_HeroCam")
    cam_d.lens = 24.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.2
    cam_d.clip_end = 480.0
    cam_o = bpy.data.objects.new("Z01_HeroCam", cam_d)
    cam_o.location = (-10.8, -32.8, 9.8)
    direction = Vector((3.2, 6.0, 6.2)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "Z01_南郭水关与夯土双阙.jpg")
    out_blend = os.path.join(ZONES_DIR, "Z01_南郭水关与夯土双阙.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] Z01 v15 True Photogrammetry Cinema Watergate rendered: {out_jpg}")


if __name__ == "__main__":
    build_z01_photoreal()
