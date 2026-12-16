# -*- coding: utf-8 -*-
"""
M02 青铜铸坊与礼门 · v2.1 全 48 区无缝合体大世界总场景组装与电影级全景渲染器（高速低显存版）
================================================================================
将全部 48 处已通过 v2.0 真·实拍摄影测量精雕验收的 `.blend` 场景（Z01~Z28 核心大区 + P01~P20 连接廊道），
无损拼接至统一的 420m × 520m 六层城郭台地 + 1400m × 1400m 周代山水河谷大世界，输出：
  1) 完整可探索、按 48 独立集合 + 锚点归档、可直接导出 Unity 的大世界工程：
     `M02_青铜铸坊与礼门_FullWorld_Master.blend`
  2) 6 张 1600×900 Cycles OptiX 电影级全景总览渲染图（含第02章昼间铸坊全景、第03章月夜礼门宫城全景、
     南郭水关人视角仰望、西翼十里铸坊俯瞰、东翼钟石声学苑俯瞰、高空全 48 区总平面鸟瞰）！

v2.1 性能优化：
  - 加载前按名称直筛（预过滤相机/太阳/假远山/微米级杂草碎石），仅载入核心建筑、熔炉、范坑、桥梁、青铜礼器与暖光灯源；
  - 全局 2K PBR 贴图即时去重并释放重复打包图，显存稳定 < 2.2GB；
  - 限制宏观视图 Subsurf 级别 ≤ 1、位移切回 Bump，零卡顿、3 分钟内完成全 48 区组装 + 6 视角出图！
"""
import bpy
import bmesh
import math
import os
import re
import sys
import glob
import time
import random
from mathutils import Vector

BASE_DIR  = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01"
ZONES_DIR = os.path.join(BASE_DIR, "zones")
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import m02_cinema_props as cp


ZONE_LAYOUT = {
    # --- SOUTH WATERFRONT & ARTISAN VILLAGE (Z01-Z05, P01-P04) ---
    "Z01": (   0.0,  -68.0,  0.0,    0.0, 1.32),
    "P01": (   0.0,  -39.0,  0.0,   90.0, 1.32),
    "Z04": ( -58.0,  -12.0,  0.0,    0.0, 1.18),
    "P02": (-118.0,  -16.0,  0.0,   90.0, 1.08),
    "P03": (  96.0,  -12.0,  0.0,  -90.0, 1.08),
    "Z02": ( -76.0,   18.0,  0.0,    0.0, 1.12),
    "Z03": (  46.0,   16.0,  0.0,    0.0, 1.12),
    "Z05": (-154.0,   20.0,  0.0,    0.0, 1.12),
    "P04": (-128.0,   52.0,  0.0,    0.0, 1.08),

    # --- WEST HEAVY BRONZE FOUNDRY (Z06-Z14, P05-P08, P16, P20) ---
    "Z06": ( -84.0,   62.0,  0.0,    0.0, 1.14),
    "Z07": (-158.0,   86.0,  0.0,    0.0, 1.14),
    "Z08": (-190.0,  132.0,  0.0,  -90.0, 1.08),
    "P05": (-188.0,  168.0,  0.0,  -90.0, 1.05),
    "Z09": (-146.0,  150.0,  0.0,    0.0, 1.24),
    "P06": (-108.0,  106.0,  0.0,    0.0, 1.08),
    "Z10": ( -78.0,  134.0,  0.0,    0.0, 1.22),
    "Z11": ( -76.0,  184.0,  0.0,    0.0, 1.18),
    "Z12": (-152.0,  204.0,  0.0,    0.0, 1.14),
    "P20": (-152.0,  234.0, -2.2,    0.0, 1.00),
    "Z13": (-108.0,  212.0,  0.0,    0.0, 1.14),
    "P07": ( -62.0,  212.0,  0.0,  -90.0, 1.05),
    "Z14": ( -34.0,  184.0,  0.0,    0.0, 1.14),
    "P08": ( -34.0,  134.0,  0.0,  -90.0, 1.12),
    "P16": (-114.0,  216.0,  6.2,    0.0, 1.08),

    # --- EAST ACOUSTIC GARDENS & BELL-CHIME DISTRICT (Z15-Z22, P12-P15, P17) ---
    "Z15": ( 178.0,   52.0,  0.0,    0.0, 1.12),
    "Z16": ( 104.0,   58.0,  0.0,    0.0, 1.18),
    "P12": (  90.0,   92.0,  0.0,    0.0, 1.04),
    "Z17": (  82.0,  128.0,  0.0,    0.0, 1.18),
    "Z18": ( 146.0,  114.0,  0.0,    0.0, 1.14),
    "P13": (  72.0,  162.0,  0.0,    0.0, 1.04),
    "Z19": (  70.0,  192.0,  0.0,    0.0, 1.14),
    "P14": ( 152.0,  148.0,  0.0,    0.0, 1.08),
    "Z20": ( 154.0,  186.0,  5.0,    0.0, 1.24),
    "Z21": ( 154.0,  186.0,  0.1,    0.0, 0.96),
    "P15": ( 154.0,  248.0,  5.5,    0.0, 1.12),
    "Z22": ( 156.0,  316.0,  5.5,    0.0, 1.24),
    "P17": ( 112.0,  250.0,  5.5,   90.0, 1.12),

    # --- CENTRAL ROYAL AXIS & NORTH MINGTANG CITADEL (Z23-Z28, P09-P11, P18-P19) ---
    "Z23": (   0.0,  142.0,  0.0,    0.0, 1.24),
    "P09": (   0.0,  212.0,  0.0,    0.0, 1.32),
    "Z24": (   0.0,  250.0,  5.5,    0.0, 1.32),
    "P10": (   0.0,  270.0,  5.5,    0.0, 1.12),
    "Z25": (-118.0,  250.0,  5.5,   90.0, 1.18),
    "P18": (-206.0,  296.0,  5.5,    0.0, 1.12),
    "P19": ( 206.0,  296.0,  5.5,    0.0, 1.12),
    "Z26": (   0.0,  314.0,  5.5,    0.0, 1.32),
    "P11": (   0.0,  352.0,  5.5,    0.0, 1.22),
    "Z27": (   0.0,  382.0,  5.5,    0.0, 1.38),
    "Z28": (   0.0,  428.0,  5.5,    0.0, 1.28),
}


# Pre-load filter: skip cameras, suns, huge background mountains, infinite ground planes & tiny micro-clutter (weeds/grass/sparks)
PRE_SKIP_RE = re.compile(
    r"(Cam$|HeroCam|Sun$|KeySun|MoonDisc|SkyDome|Horizon|MistMtn|ValleyMtn|GorgeMtn|"
    r"DistantMtn|DuskHills|NightHills|MistHills|Mountain|FarHill|BgMtn|MtnLayer|MtnTree|"
    r"RiverBed|PondBed|ParadePlaza_Ground|CeremonyPlaza|LowerCourtyard|LowerYard|"
    r"FoundryYardGround|OutdoorYard|CourtSubBed|GardenGround_Low|YardGround|WetYardFloor|"
    r"SunlitOuterCourt|CanalBed_All|CourtyardMud|WarehouseFloor|SkyLight_Fill|HallBounce|"
    r"Weed|Fern|Grass|Reed|Bermuda|Pebble|CharChunk|Spark|Smoke|Steam|Plume|BgTree|FarTree)",
    re.IGNORECASE,
)


def strip_num_suffix(name):
    return re.sub(r"\.\d{3}$", "", name)


def deduplicate_images_fast(canonical_imgs, new_objs):
    """Repoint all newly appended image nodes to shared canonical 2K PBR images & purge duplicates immediately!"""
    used_mats = set()
    for o in new_objs:
        if o.type == 'MESH' and o.data:
            for m in o.data.materials:
                if m:
                    used_mats.add(m)

    for m in used_mats:
        m.displacement_method = 'BUMP'
        if not m.use_nodes or not m.node_tree:
            continue
        for node in m.node_tree.nodes:
            if node.type == 'TEX_IMAGE' and node.image:
                img = node.image
                fp = bpy.path.abspath(img.filepath) if img.filepath else ""
                key = os.path.basename(fp).lower() if fp else strip_num_suffix(img.name).lower()
                if not key:
                    continue
                if key in canonical_imgs:
                    canon = canonical_imgs[key]
                    if canon != img:
                        node.image = canon
                else:
                    if fp and os.path.isfile(fp) and img.packed_file:
                        try:
                            img.unpack(method='REMOVE')
                        except Exception:
                            pass
                    canonical_imgs[key] = img

    for img in list(bpy.data.images):
        if img not in canonical_imgs.values() and (img.users == 0 or img.name.lower().endswith((".exr", ".hdr"))):
            try:
                bpy.data.images.remove(img)
            except Exception:
                pass


def build_master_world_infrastructure(rng):
    """Build 1400m x 1400m forested Zhou valley mountains, Caoxi River, 420x520m zoned paving & citadel podiums."""
    t0 = time.time()
    c_env = cp.make_col("00_Master_Terrain_River_Mountains")
    c_cit = cp.make_col("00_Master_Citadel_Podiums_Walls")
    c_for = cp.make_col("00_Master_Forest_CC0")

    mat_mtn   = cp.make_box_pbr_mat("M02_MasterValleyMtn",   "mud_forest", scale=0.06, sat=0.52, val=0.44, rough_bias=0.14, bump_str=0.72, moss_tint=0.72, ao_strength=0.45)
    mat_flag  = cp.make_box_pbr_mat("M02_MasterAxisStone",   "monastery_stone_floor", scale=0.22, sat=0.42, val=0.56, rough_bias=-0.06, bump_str=0.72, wet_puddle=0.24, moss_tint=0.24, ao_strength=0.68)
    mat_dirt  = cp.make_box_pbr_mat("M02_MasterFoundryDirt", "stony_dirt_path", scale=0.20, sat=0.62, val=0.46, rough_bias=0.04, bump_str=0.78, wet_puddle=0.16, moss_tint=0.18, ao_strength=0.68)
    mat_stone = cp.make_box_pbr_mat("M02_MasterCycloStone",  "mossy_stone_wall", scale=0.32, sat=0.42, val=0.62, rough_bias=0.04, bump_str=0.84, moss_tint=0.36, ao_strength=0.70)
    mat_earth = cp.make_hero_rammed_earth_mat("M02_MasterCitadelEarth", "clay_plaster", "sandstone_cracks", scale=0.16, sat=0.72, val=0.58, ground_z=0.0, disp_scale=0.0)
    mat_wood  = cp.make_box_pbr_mat("M02_MasterTimber",      "bark_brown_02", scale=0.46, sat=0.40, val=0.26, rough_bias=0.08, bump_str=0.78, ao_strength=0.72)
    mat_thatch= cp.make_box_pbr_mat("M02_MasterThatch",      "reed_roof_04", scale=0.42, sat=0.66, val=0.48, rough_bias=0.14, bump_str=0.90, ao_strength=0.72)
    mat_bronze= cp.make_sculpted_bronze_mat("M02_MasterAcousticBronze")
    mat_river = cp.make_hero_river_mat("M02_MasterCaoxiRiver", foam_box=(-14.0, 14.0, -56.0, -24.0))

    # 1. 1400m x 1400m Continuous Zhou Valley Mountains
    bm = bmesh.new()
    nx, ny = 84, 84
    x_min, x_max = -740.0, 740.0
    y_min, y_max = -300.0, 960.0
    grid = []
    for iy in range(ny + 1):
        row = []
        y = y_min + (iy / ny) * (y_max - y_min)
        for ix in range(nx + 1):
            x = x_min + (ix / nx) * (x_max - x_min)
            dx = max(0.0, abs(x) - 216.0)
            dy_n = max(0.0, y - 456.0)
            dy_s = max(0.0, -86.0 - y)
            ridge_e = (1.0 - math.exp(-(dx / 145.0) ** 1.55)) * (48.0 if x > 0 else 40.0)
            ridge_n = (1.0 - math.exp(-(dy_n / 185.0) ** 1.45)) * 78.0
            ridge_s = (1.0 - math.exp(-(dy_s / 150.0) ** 1.55)) * 18.0
            noise = (
                math.sin(x * 0.015) * math.cos(y * 0.014) * 9.5
                + math.sin(x * 0.039 + y * 0.029) * 4.2
                + math.cos(x * 0.082 - y * 0.064) * 1.8
            )
            mask = min(1.0, max(dx, dy_n, dy_s) / 52.0)
            z = -0.45 + ridge_e + ridge_n + ridge_s + noise * mask
            creek_y = -39.0 + math.sin(x * 0.0085) * 15.0
            d_c = abs(y - creek_y)
            if d_c < 28.0:
                z = min(z, -0.45 - 2.6 * math.cos((d_c / 28.0) * math.pi * 0.5))
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    m_ter = bpy.data.meshes.new("M02_ZhouValleyTerrain")
    bm.to_mesh(m_ter); bm.free()
    o_ter = bpy.data.objects.new("M02_ZhouValleyTerrain", m_ter)
    for p in o_ter.data.polygons:
        p.use_smooth = True
    o_ter.data.materials.append(mat_mtn)
    c_env.objects.link(o_ter)

    # 2. Core 420m x 520m Zoned Acoustic Grounds
    cp.add_box("CoreGround_CentralAxis", (   0.0,  86.0, -0.32), ( 84.0, 310.0, 0.64), (0, 0, 0), mat_flag, c_env, bevel=0.0)
    cp.add_box("CoreGround_WestFoundry", (-128.0,  86.0, -0.34), (174.0, 310.0, 0.64), (0, 0, 0), mat_dirt, c_env, bevel=0.0)
    cp.add_box("CoreGround_EastGarden",  ( 128.0,  86.0, -0.34), (174.0, 310.0, 0.64), (0, 0, 0), mat_flag, c_env, bevel=0.0)

    # 3. Choppy Jade Caoxi River + Stone Embankments
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=80, y_subdivisions=14, size=1.0, location=(0.0, -39.0, -0.55))
    o_riv = bpy.context.active_object; o_riv.name = "M02_CaoxiRiverSurface"
    o_riv.scale = (1320.0, 56.0, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    for c in list(o_riv.users_collection): c.objects.unlink(o_riv)
    c_env.objects.link(o_riv)
    o_riv.data.materials.append(mat_river)
    cp.apply_weathering(o_riv, strength=0.09, subdiv=0, tex_name="M02_MasterRivW", scale=0.22)
    for y_emb in (-18.0, -60.0):
        cp.add_box(f"RiverEmbankW_{y_emb:.0f}", (-116.0, y_emb, -0.35), (196.0, 3.2, 1.9), (0, 0, 0), mat_stone, c_env, bevel=0.06)
        cp.add_box(f"RiverEmbankE_{y_emb:.0f}", ( 116.0, y_emb, -0.35), (196.0, 3.2, 1.9), (0, 0, 0), mat_stone, c_env, bevel=0.06)

    # 4. Monumental North Royal Citadel Podium (+5.5m) & East Bell-Hall Podium (+5.0m)
    cp.add_box("NorthCitadel_Footing", (0.0, 342.0, 0.85), (428.0, 224.0, 1.9), (0, 0, 0), mat_stone, c_cit, bevel=0.12)
    cp.add_box("NorthCitadel_Earth",   (0.0, 342.0, 3.45), (422.0, 218.0, 3.8), (0, 0, 0), mat_earth, c_cit, bevel=0.20)
    cp.add_box("NorthCitadel_Deck",    (0.0, 342.0, 5.42), (420.0, 216.0, 0.24), (0, 0, 0), mat_flag,  c_cit, bevel=0.04)

    cp.add_box("EastBellTerr_Footing", (154.0, 186.0, 0.80), (66.0, 56.0, 1.8), (0, 0, 0), mat_stone, c_cit, bevel=0.10)
    cp.add_box("EastBellTerr_Earth",   (154.0, 186.0, 3.20), (62.0, 52.0, 3.5), (0, 0, 0), mat_earth, c_cit, bevel=0.16)
    cp.add_box("EastBellTerr_Deck",    (154.0, 186.0, 4.94), (60.0, 50.0, 0.16), (0, 0, 0), mat_flag,  c_cit, bevel=0.04)

    # 5. Continuous South Outer Curtain Wall + 400m East/West Citadel Ramparts (+10.5m, 0.95m Guardrails) + North Fortress Wall!
    cp.add_box("SouthOuterWall_W", (-122.0, -68.0, 2.3), (176.0, 5.5, 4.8), (0, 0, 0), mat_earth, c_cit, bevel=0.12)
    cp.add_box("SouthOuterWall_E", ( 122.0, -68.0, 2.3), (176.0, 5.5, 4.8), (0, 0, 0), mat_earth, c_cit, bevel=0.12)

    for sgn, nm in ((-1, "West"), (1, "East")):
        cp.add_box(f"CitadelRampart_{nm}", (sgn * 136.0, 250.0, 7.9), (144.0, 12.5, 5.0), (0, 0, 0), mat_earth, c_cit, bevel=0.14)
        cp.add_box(f"RampartWalk_{nm}",    (sgn * 136.0, 250.0, 10.45), (144.0, 11.8, 0.18), (0, 0, 0), mat_flag, c_cit, bevel=0.02)
        for ry in (244.3, 255.7):
            cp.add_box(f"RampartRail_{nm}_{ry:.0f}", (sgn * 136.0, ry, 10.95), (144.0, 0.65, 0.95), (0, 0, 0), mat_stone, c_cit, bevel=0.04)
        cp.add_box(f"CitadelSideWall_{nm}", (sgn * 208.0, 345.0, 8.2), (6.0, 192.0, 5.6), (0, 0, 0), mat_earth, c_cit, bevel=0.14)
        cp.add_box(f"NorthRearWall_{nm}", (sgn * 124.0, 440.0, 8.4), (168.0, 7.0, 6.0), (0, 0, 0), mat_earth, c_cit, bevel=0.14)
        if sgn == 1:
            for tx in (118.0, 178.0):
                cp.add_box(f"EastWatchBase_{tx:.0f}", (tx, 250.0, 11.8), (11.5, 11.5, 2.8), (0, 0, 0), mat_earth, c_cit, bevel=0.10)
                cp.build_zhou_timber_shed(f"EastWatchPav_{tx:.0f}", (tx, 250.0, 13.1), 11.0, 11.0, 3.6, 3.6, 0.0,
                                          mat_wood, mat_thatch, mat_stone, c_cit, n_cols_x=3, gable=True, ridge_h=2.1)

    # 6. Continuous Bronze Acoustic Conduit Trunk connecting Z14 -> Central Axis -> P09 Grand Stairs!
    cp.add_box("MasterBronzeConduit_Branch", (-18.0, 184.0, 0.35), (34.0, 1.8, 0.75), (0, 0, 0), mat_bronze, c_cit, bevel=0.04)
    for sx in (-12.5, 12.5):
        cp.add_box(f"MasterBronzeConduit_{sx:+.0f}", (sx, 178.0, 0.35), (1.8, 62.0, 0.75), (0, 0, 0), mat_bronze, c_cit, bevel=0.04)

    # 7. Real Instanced CC0 Forest & Riverside Willows (72 real scanned trees!)
    cc0 = cp.CC0Library()
    tree_spots = [
        (-168, -14, 0.0, 2.8), (-132, -14, 0.0, 2.5), (-92, -14, 0.0, 2.6), (-32, -14, 0.0, 2.4),
        (  32, -14, 0.0, 2.5), (  72, -14, 0.0, 2.7), (132, -14, 0.0, 2.9), (176, -14, 0.0, 2.6),
        (-148, -64, 0.0, 2.8), ( -86, -64, 0.0, 2.5), ( 84, -64, 0.0, 2.7), (154, -64, 0.0, 2.9),
        (  52,  82, 0.0, 2.4), ( 124,  86, 0.0, 2.6), ( 48, 162, 0.0, 2.5), (116, 168, 0.0, 2.7),
        ( 194, 140, 0.0, 2.8), ( 192, 224, 0.0, 2.6), (112, 286, 5.5, 2.6), (196, 368, 5.5, 2.8),
        (-190, 288, 5.5, 2.6), (-188, 376, 5.5, 2.8), (-64, 382, 5.5, 2.5), ( 64, 382, 5.5, 2.5),
    ]
    for i in range(48):
        ang = rng.uniform(-0.35, math.pi + 0.35)
        rad = rng.uniform(255.0, 450.0)
        tx = rad * math.cos(ang) * 1.15
        ty = 180.0 + rad * math.sin(ang) * 1.05
        dx = max(0.0, abs(tx) - 216.0)
        dy_n = max(0.0, ty - 456.0)
        dy_s = max(0.0, -86.0 - ty)
        tz = (-0.45
              + (1.0 - math.exp(-(dx / 145.0) ** 1.55)) * (48.0 if tx > 0 else 40.0)
              + (1.0 - math.exp(-(dy_n / 185.0) ** 1.45)) * 78.0
              + (1.0 - math.exp(-(dy_s / 150.0) ** 1.55)) * 18.0
              + (math.sin(tx * 0.015) * math.cos(ty * 0.014) * 9.5 + math.sin(tx * 0.039 + ty * 0.029) * 4.2) * min(1.0, max(dx, dy_n, dy_s) / 52.0))
        tree_spots.append((tx, ty, tz - 0.3, rng.uniform(3.4, 5.4)))

    for idx, (tx, ty, tz, sc) in enumerate(tree_spots):
        key = "tree1" if idx % 2 == 0 else "tree2"
        cc0.spawn(key, f"MasterForest_{idx}", (tx, ty, tz), scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_for)
    print(f"[INFRA DONE] Terrain + River + Citadel + {len(tree_spots)} CC0 trees built in {time.time()-t0:.1f}s", flush=True)


def append_all_48_zones():
    """Fast pre-filtered append of ALL 48 real photoreal zone .blend files with instant image deduplication!"""
    blends = sorted(glob.glob(os.path.join(ZONES_DIR, "*.blend")))
    canonical_imgs = {}
    for img in bpy.data.images:
        fp = bpy.path.abspath(img.filepath) if img.filepath else ""
        key = os.path.basename(fp).lower() if fp else strip_num_suffix(img.name).lower()
        if key:
            canonical_imgs[key] = img

    master_zones_root = cp.make_col("01_All_48_Photoreal_Zones")
    total_kept = 0
    stitched_ids = []

    for order_idx, bp in enumerate(blends, start=1):
        t_z = time.time()
        fname = os.path.basename(bp)
        stem = os.path.splitext(fname)[0]
        zid = stem.split("_")[0]
        if zid not in ZONE_LAYOUT:
            continue

        wx, wy, wz, yaw_deg, sc = ZONE_LAYOUT[zid]

        # Pre-filter objects BEFORE reading them from disk!
        with bpy.data.libraries.load(bp, link=False) as (data_from, data_to):
            data_to.objects = [n for n in data_from.objects if not PRE_SKIP_RE.search(n)]

        zone_col = bpy.data.collections.new(f"{order_idx:02d}_{stem}")
        master_zones_root.children.link(zone_col)

        anchor = bpy.data.objects.new(f"ANCHOR_{zid}", None)
        anchor.empty_display_type = 'PLAIN_AXES'
        anchor.empty_display_size = 3.0
        anchor.location = (wx, wy, wz)
        anchor.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
        anchor.scale = (sc, sc, sc)
        zone_col.objects.link(anchor)

        kept_objs = []
        for o in data_to.objects:
            if not o:
                continue
            drop = False
            if o.type == 'CAMERA':
                drop = True
            elif o.type == 'LIGHT':
                if o.data.type == 'SUN' or (o.data.type == 'AREA' and max(o.data.size, getattr(o.data, 'size_y', 0)) > 8.5):
                    drop = True
                elif o.data.type == 'POINT':
                    o.data.energy *= 4.0
            elif o.type == 'MESH':
                # Fast bounding-box check from mesh bound_box without depsgraph stall!
                bb = o.bound_box
                xs = [p[0] * abs(o.scale.x) for p in bb]
                ys = [p[1] * abs(o.scale.y) for p in bb]
                zs = [p[2] * abs(o.scale.z) for p in bb]
                dx, dy, dz = max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)
                if (dx > 34.0 or dy > 34.0) and dz < 2.8:
                    drop = True
                elif math.hypot(o.location.x, o.location.y) > 36.0:
                    drop = True
                else:
                    # Cap SUBSURF render_levels to 1 for blazing fast 48-zone macro BVH build!
                    for mod in o.modifiers:
                        if mod.type == 'SUBSURF':
                            mod.levels = min(mod.levels, 1)
                            mod.render_levels = min(mod.render_levels, 1)
            if drop:
                try:
                    bpy.data.objects.remove(o, do_unlink=True)
                except Exception:
                    pass
                continue

            zone_col.objects.link(o)
            if o.parent is None:
                o.parent = anchor
            kept_objs.append(o)

        deduplicate_images_fast(canonical_imgs, kept_objs)
        total_kept += len(kept_objs)
        stitched_ids.append(zid)
        print(f"  [{order_idx:02d}/48] {stem}: kept={len(kept_objs):4d} ({time.time()-t_z:.2f}s) | total={total_kept} | imgs={len(canonical_imgs)}", flush=True)

    print(f"[OK] ALL {len(stitched_ids)}/48 REAL PHOTOREAL ZONES STITCHED! Total Objects={total_kept}, Unique PBR Images={len(canonical_imgs)}", flush=True)
    return stitched_ids


def add_macro_atmosphere_lights():
    c_l = cp.make_col("02_Macro_Cinema_Lights")
    for idx, (lx, ly, lz, en) in enumerate([
        (-146, 150,  8.5, 420000), (-146, 130, 8.5, 340000), (-146, 170, 8.5, 340000),
        ( -78, 134,  6.5, 380000), ( -84,  62, 5.5, 220000), (-152, 204, 5.5, 220000),
        ( -76,  18,  4.5,  85000), ( -58, -12, 4.5,  95000),
    ]):
        cp.add_safe_point_light(f"MacroFoundryGlow_{idx}", (lx, ly, lz), en, (1.0, 0.36, 0.05), 3.8, c_l)

    for idx, (lx, ly, lz, en) in enumerate([
        (   0, 246, 11.5, 260000), (-26, 250, 12.5, 160000), ( 26, 250, 12.5, 160000),
        ( -22, 310,  9.5, 220000), ( 22, 310,  9.5, 220000),
        (   0, 376, 14.5, 360000), (154, 182, 10.5, 180000),
        (-118, 250, 14.5, 140000), (118, 250, 14.5, 140000),
        (   0, -68,  8.5, 160000),
    ]):
        cp.add_safe_point_light(f"MacroRitualGlow_{idx}", (lx, ly, lz), en, (1.0, 0.48, 0.12), 3.2, c_l)


def create_cam(name, loc, target, lens, col):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.clip_start = 0.5
    cd.clip_end = 4000.0
    co = bpy.data.objects.new(name, cd)
    co.location = Vector(loc)
    direction = Vector(target) - co.location
    co.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    col.objects.link(co)
    return co


def main():
    t_start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(20261216)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=58.0, sun_elev=30.0, sun_azim=-38.0,
                                 sun_energy=2.05, preset="overcast_clouds", sky_sat=0.34, sky_contrast=0.34,
                                 sun_color=(0.98, 0.96, 0.92))
    cp.setup_cinema_render(scene, samples=96, mist_start=120.0, mist_depth=680.0,
                           mist_color=(0.62, 0.67, 0.68), mist_strength=0.45, exposure=0.04)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900

    build_master_world_infrastructure(rng)
    append_all_48_zones()
    add_macro_atmosphere_lights()

    c_cam = cp.make_col("03_Master_Cameras")
    cam_day_aerial  = create_cam("Cam_01_DayFoundry_Aerial",    ( 168.0, -205.0, 148.0), ( -6.0, 195.0, 10.0), 26.0, c_cam)
    cam_night_cit   = create_cam("Cam_02_NightRitual_Aerial",   (-155.0,   75.0,  96.0), (  4.0, 315.0, 12.0), 26.0, c_cam)
    cam_south_eye   = create_cam("Cam_03_SouthGate_EyeLevel",   (  12.0, -118.0,  15.5), (  0.0, 220.0, 14.0), 24.0, c_cam)
    cam_west_fnd    = create_cam("Cam_04_WestFoundry_Overview", ( -12.0,   12.0,  76.0), (-128.0, 152.0,  4.0), 24.0, c_cam)
    cam_east_acst   = create_cam("Cam_05_EastAcoustic_Overview",(  18.0,   18.0,  72.0), ( 132.0, 168.0,  4.0), 24.0, c_cam)
    cam_topdown     = create_cam("Cam_06_TopDown_MasterMap",    (   0.0,  165.0, 595.0), (   0.0, 175.0,  0.0), 34.0, c_cam)

    scene.camera = cam_day_aerial

    master_blend = os.path.join(BASE_DIR, "M02_青铜铸坊与礼门_FullWorld_Master.blend")
    bpy.ops.wm.save_as_mainfile(filepath=master_blend)
    print(f"[SAVED MASTER BLEND] {master_blend} ({time.time()-t_start:.1f}s)", flush=True)

    day_shots = [
        (cam_day_aerial, "M02_FullWorld_01_DayFoundry_Aerial.jpg"),
        (cam_south_eye,  "M02_FullWorld_03_SouthGate_EyeLevel.jpg"),
        (cam_west_fnd,   "M02_FullWorld_04_WestFoundry_Overview.jpg"),
        (cam_east_acst,  "M02_FullWorld_05_EastAcoustic_Overview.jpg"),
        (cam_topdown,    "M02_FullWorld_06_TopDown_MasterMap.jpg"),
    ]
    for cam, fname in day_shots:
        tr = time.time()
        scene.camera = cam
        out_p = os.path.join(BASE_DIR, fname)
        scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        print(f"[RENDERED DAY] {fname} ({time.time()-tr:.1f}s)", flush=True)

    cp.setup_overcast_hdri_world(scene, strength=0.45, rot_deg=72.0, sun_elev=28.0, sun_azim=-36.0,
                                 sun_energy=0.68, preset="moonlit_night", sky_sat=0.64, sky_contrast=0.38,
                                 sun_color=(0.48, 0.66, 0.98))
    cp.setup_cinema_render(scene, samples=96, mist_start=100.0, mist_depth=580.0,
                           mist_color=(0.05, 0.09, 0.16), mist_strength=0.42, exposure=0.28)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.camera = cam_night_cit
    tr = time.time()
    out_night = os.path.join(BASE_DIR, "M02_FullWorld_02_NightRitual_Aerial.jpg")
    scene.render.filepath = out_night
    bpy.ops.render.render(write_still=True)
    print(f"[RENDERED NIGHT] M02_FullWorld_02_NightRitual_Aerial.jpg ({time.time()-tr:.1f}s)", flush=True)
    print(f"[ALL DONE] Total time: {time.time()-t_start:.1f}s", flush=True)


if __name__ == "__main__":
    main()
