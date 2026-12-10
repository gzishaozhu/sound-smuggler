# -*- coding: utf-8 -*-
"""
M02 青铜铸坊与礼门 · v2 电影级 3A 精雕批次 (Z01, Z02, Z03, Z04)
细节精度连拉五档：正宗细粒版筑黄土 + 阴云层叠天空 + 真三维层叠茅草顶 + 真分枝垂柳与芦苇丛 +
                 水闸白沫浪花 + 局部有限体积黑烟/薄雾 + 多孔三色陶埙 + 12 辐条木车 + 重木绞盘滑轮吊架
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector, Matrix

BASE_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01"
ZONES_DIR = os.path.join(BASE_DIR, "zones")
os.makedirs(ZONES_DIR, exist_ok=True)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import m02_zhou_pbr_lib as lib
import m02_assets_detail as det

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mats = lib.build_m02_material_library()
    mats = det.add_extra_materials(mats)
    lib.setup_cycles_optix(scene, samples=128, w=1280, h=720)
    lib.setup_world_lighting(scene, mode='day_foundry')
    return scene, mats

def make_col(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c

def set_camera(name, loc, target, lens=30.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.2
    cd.clip_end = 1500.0
    co = bpy.data.objects.new(name, cd)
    co.location = Vector(loc)
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(co)
    bpy.context.scene.camera = co
    return co

def save_and_render(tag):
    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    blend_path = os.path.join(ZONES_DIR, f"{tag}.blend")
    jpg_path   = os.path.join(ZONES_DIR, f"{tag}.jpg")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    bpy.context.scene.render.filepath = jpg_path
    bpy.ops.render.render(write_still=True)
    print(f"[OK] Rendered & Saved v2 AAA {tag}")

# ==============================================================================
# Z01: 南郭水关与夯土双阙 (1:1 对齐参考图)
# ==============================================================================
def build_Z01():
    scene, mats = reset_scene()
    col = make_col("Z01_SouthWaterGate")
    col_l = make_col("Z01_Lights")

    # 1. 幽绿流动护坊漕溪 + 水闸激浪白沫带 + 雕刻乱石河岸与成片芦苇
    lib.add_box("River_Water", -90, 90, -35, 95, -1.8, 0.0, mats["water"], col, bevel=0.0, uv=0.14)
    # 水闸下激起的白沫泡沫带
    for fx, fy, sx, sy in ((-8.5, -2.5, 4.6, 2.2), (0.0, -2.0, 5.5, 3.2), (8.5, -2.5, 4.6, 2.2)):
        lib.add_box(f"Whitewater_{fx:.1f}", fx - sx*0.5, fx + sx*0.5, fy - sy*0.5, fy + sy*0.5, -0.02, 0.04, mats["foam"], col, bevel=0.02)
    lib.add_tapered_terrace("Bank_West", -78, -14, -30, 38, -1.5, 2.2, 4.5, mats["earth_ground"], col)
    lib.add_tapered_terrace("Bank_East", 14, 78, -30, 38, -1.5, 2.5, 4.5, mats["earth_ground"], col)
    # 河岸天然乱石堆 + 成片芦苇草丛
    det.add_natural_boulders("Bank_Rocks", [
        (-16.5, -10, 0.4, 1.4), (-14.5, -13, 0.2, 1.2), (-18.0, -15, 0.6, 1.6),
        (14.0, -12, 0.3, 1.3), (16.5, -15, 0.5, 1.5), (12.0, -18, 0.1, 1.1), (-11.0, -16, 0.0, 1.0)
    ], mats, col, seed=101)
    det.add_reed_clumps("River_Reeds", [
        (-14.5, -9.0, 0.0, 26, 1.15), (-12.5, -14.0, 0.0, 28, 1.25), (-16.0, -17.0, 0.2, 24, 1.1),
        (13.0, -10.5, 0.0, 26, 1.2), (11.5, -15.5, 0.0, 30, 1.3), (15.5, -18.5, 0.2, 22, 1.05),
        (-20.0, -8.0, 1.5, 20, 0.9), (20.0, -9.0, 1.8, 20, 0.9)
    ], mats, col, seed=102)

    # 2. 三孔粗石水关石拱桥（中央真石拱 + 左右木栅水闸 + 垛口护栏 + 4 尊跃动真火焰青铜鼎）
    for px in (-12.5, -4.5, 4.5, 12.5):
        det.add_stone_masonry_wall(f"BridgePier_{px:.1f}", px - 1.35, px + 1.35, -2.7, 2.7, -1.5, 4.4, mats["limestone"], col, seed=int(abs(px)*10))
    lib.add_box("Bridge_Deck", -14.5, 14.5, -2.9, 2.9, 4.1, 4.65, mats["flagstone"], col, bevel=0.04)
    segs = 14
    for i in range(segs):
        am = math.pi * (i + 0.5) / segs
        ax = math.cos(am) * 3.48
        az = 1.05 + math.sin(am) * 3.48
        lib.add_box(f"ArchVoussoir_{i}", ax - 0.38, ax + 0.38, -2.8, 2.8, az - 0.38, az + 0.38, mats["limestone"], col, bevel=0.03)
    for gx_c in (-8.5, 8.5):
        lib.add_box(f"WaterGateFrame_{gx_c:.1f}", gx_c - 2.8, gx_c + 2.8, -0.35, 0.35, 3.6, 4.1, mats["timber"], col)
        for k in range(7):
            bx = gx_c - 2.4 + k * 0.8
            lib.add_box(f"GateBar_{gx_c:.1f}_{k}", bx - 0.14, bx + 0.14, -0.22, 0.22, -0.4, 3.8, mats["timber"], col)
        for hz in (0.6, 1.8, 3.0):
            lib.add_box(f"GateCross_{gx_c:.1f}_{hz:.1f}", gx_c - 2.7, gx_c + 2.7, -0.28, 0.28, hz - 0.15, hz + 0.15, mats["timber"], col)
    for sy in (-2.65, 2.65):
        lib.add_box(f"BridgeRailBase_{sy:.1f}", -12.5, 12.5, sy - 0.25, sy + 0.25, 4.65, 5.25, mats["limestone"], col)
        for cx in range(-11, 12, 2):
            lib.add_box(f"Merlon_{sy:.1f}_{cx}", cx - 0.45, cx + 0.45, sy - 0.28, sy + 0.28, 5.25, 5.65, mats["limestone"], col)
    for dx in (-6.0, -2.4, 2.4, 6.0):
        det.add_bronze_ding_brazier(f"BridgeDing_{dx:.1f}", dx, -2.5, 5.35, 0.72, mats, col, col_l, lit=True)

    # 3. 左右厚重收分细粒版筑夯土双阙 + 巨石基座 + 真三维层叠茅草望亭
    for sx in (-16.2, 16.2):
        det.add_stone_masonry_wall(f"QueStoneS_{sx:.1f}", sx - 4.4, sx + 4.4, -4.4, -3.4, -1.2, 3.4, mats["limestone"], col, seed=31)
        lib.add_box(f"QueStoneCore_{sx:.1f}", sx - 4.2, sx + 4.2, -4.0, 4.0, -1.2, 3.4, mats["limestone"], col)
        lib.add_tapered_terrace(f"QueEarth_{sx:.1f}", sx - 4.0, sx + 4.0, -3.8, 3.8, 3.4, 11.4, 0.95, mats["rammed_earth"], col, uv=0.22)
        for tz in (5.2, 7.5, 9.8):
            lib.add_box(f"QueTieBeam_{sx:.1f}_{tz:.1f}", sx - 3.85, sx + 3.85, -3.65, 3.65, tz, tz + 0.20, mats["timber"], col)
        lib.add_box(f"QueDeck_{sx:.1f}", sx - 3.6, sx + 3.6, -3.5, 3.5, 11.4, 11.9, mats["timber"], col)
        for ry in (-3.3, 3.3):
            lib.add_box(f"QueRailX_{sx:.1f}_{ry:.1f}", sx - 3.4, sx + 3.4, ry - 0.12, ry + 0.12, 12.65, 12.85, mats["timber"], col)
        for rx in (sx - 3.3, sx + 3.3):
            lib.add_box(f"QueRailY_{rx:.1f}", rx - 0.12, rx + 0.12, -3.4, 3.4, 12.65, 12.85, mats["timber"], col)
        for px in (sx - 2.6, sx + 2.6):
            for py in (-2.5, 2.5):
                lib.add_cyl(f"QuePost_{px:.1f}_{py:.1f}", px, py, 11.9, 14.6, 0.22, 0.19, 8, mats["timber"], col)
        det.add_aaa_thatch_roof(f"QueRoof_{sx:.1f}", sx, 0, 14.5, 8.6, 8.4, 2.3, mats, col, roof_type='gable')
        det.add_bronze_ding_brazier(f"QueFire_{sx:.1f}", sx, 0, 11.9, 0.95, mats, col, col_l, lit=True)

    # 4. 两侧延伸版筑夯土城墙 + 右前石阶火鼎
    lib.add_tapered_terrace("OuterWall_W", -62, -20, -2.5, 2.5, 1.5, 7.8, 0.7, mats["rammed_earth"], col)
    lib.add_tapered_terrace("OuterWall_E", 20, 62, -2.5, 2.5, 1.5, 7.8, 0.7, mats["rammed_earth"], col)
    for s in range(5):
        lib.add_box(f"ForeStepE_{s}", 14.5, 18.0, -18.5 + s*0.65, -17.8 + s*0.65, 1.0, 1.4 + s*0.28, mats["limestone"], col, bevel=0.03)
    det.add_bronze_ding_brazier("ForeDing_E1", 13.5, -13.0, 2.5, 0.85, mats, col, col_l, lit=True)
    det.add_bronze_ding_brazier("ForeDing_E2", 18.8, -16.5, 2.5, 1.05, mats, col, col_l, lit=True)
    det.add_bronze_ding_brazier("ForeDing_W1", -17.0, -10.0, 2.2, 0.85, mats, col, col_l, lit=True)

    # 5. 远景左后双竖炉 + 真实升腾黑烟柱 + 右后高崖王城版筑城垣与重檐明堂正殿 + 远山与薄雾
    for fx, fy in ((-26, 26), (-6, 36)):
        lib.add_cyl(f"BgFurnace_{fx}", fx, fy, 1.0, 7.8, 2.4, 1.05, 12, mats["kiln_brick"], col)
        det.add_flame_tongues(f"BgFire_{fx}", fx, fy - 1.9, 1.4, 1.5, mats, col)
        det.add_point_light(f"L_BgFurn_{fx}", (fx, fy - 2.8, 2.8), 16000, (1.0, 0.35, 0.06), 1.5, col_l)
        det.add_smoke_plume(f"Smk_Furn_{fx}", fx, fy, 8.2, 16.0, 2.2, -5.5, mats, col, mat_key="smoke_dark")
    # 河面局部柔和白雾团
    det.add_smoke_plume("River_Mist_Mid", 4, 24, 3.0, 7.0, 6.5, 4.0, mats, col, mat_key="mist_white")

    # 右后方高崖与巍峨王城版筑城墙 + 重檐明堂大殿 + 远景群山
    lib.add_tapered_terrace("BgCliff_Royal", 4, 98, 52, 118, 0.0, 17.5, 9.0, mats["limestone"], col, uv=0.06)
    lib.add_tapered_terrace("BgWall_Royal", 8, 94, 56, 72, 17.5, 27.5, 1.5, mats["rammed_earth"], col, uv=0.10)
    lib.add_box("BgMingtang_Body", 26, 58, 72, 90, 27.5, 34.5, mats["timber"], col)
    lib.add_zhou_hip_roof("BgMingtang_Roof1", 42, 81, 34.5, 38, 24, 3.8, mats["zhou_roof"], col)
    lib.add_zhou_hip_roof("BgMingtang_Roof2", 42, 81, 38.5, 28, 17, 4.4, mats["zhou_roof"], col)
    lib.add_tapered_terrace("Far_Hill_L", -125, -5, 58, 145, 0.0, 24.0, 28.0, mats["hill_slope"], col, uv=0.04)

    # 真分枝古柳树
    for idx, (tx, ty, tz, sc) in enumerate(((-25, -14, 1.8, 1.35), (27, 4, 2.2, 1.40), (7, 32, 1.5, 1.15), (-38, 18, 2.5, 1.45))):
        det.add_aaa_willow_tree(f"Z01_Willow_{idx}", tx, ty, tz, sc, mats, col, seed=idx + 11)

    set_camera("Cam_Z01", (3.5, -34.0, 9.2), (2.5, 10.0, 9.2), lens=26.0)
    save_and_render("Z01_南郭水关与夯土双阙")

# ==============================================================================
# Z02: 陶埙补器人破窑小院 (1:1 对齐参考图)
# ==============================================================================
def build_Z02():
    scene, mats = reset_scene()
    col = make_col("Z02_XunKilnYard")
    col_l = make_col("Z02_Lights")

    # 1. 半下沉挖进暖黄土崖的小院 + 左侧蜿蜒清溪与古柳 + 远景版筑城垣
    lib.add_box("Yard_Floor", -8, 10, -8, 10, -0.3, 0.0, mats["earth_ground"], col, bevel=0.0, uv=0.25)
    lib.add_tapered_terrace("Cliff_Back", -10, 22, 6.2, 26, -0.3, 4.2, 2.6, mats["rammed_earth"], col, uv=0.22)
    lib.add_tapered_terrace("Cliff_Right", 7.2, 22, -10, 12, -0.3, 3.0, 2.0, mats["rammed_earth"], col, uv=0.22)
    lib.add_box("Creek_Water", -46, -9.2, -16, 65, -1.2, -0.35, mats["water"], col, bevel=0.0, uv=0.14)
    lib.add_tapered_terrace("Creek_BankW", -60, -22, -16, 65, -1.2, 1.5, 3.5, mats["hill_slope"], col)
    lib.add_tapered_terrace("Bg_CityWall", -6, 55, 28, 36, 4.0, 11.5, 1.4, mats["rammed_earth"], col)
    det.add_reed_clumps("Creek_Reeds", [(-9.5, 2, -0.2, 24, 1.1), (-10.5, 9, -0.2, 28, 1.2), (-11.5, 18, -0.2, 26, 1.25), (-4.5, -5.5, 0.0, 16, 0.55)], mats, col, seed=202)
    det.add_natural_boulders("Yard_Rocks", [(-5.8, -4.6, 0.0, 0.55), (5.8, -4.2, 0.0, 0.62), (-7.2, 4.5, 0.3, 0.50)], mats, col, seed=203)

    # 2. 左侧粗圆木挡土护坡与石阶
    for i in range(5):
        lib.add_box(f"RetainLog_{i}", -7.4, -4.4, -2.0 + i*0.02, -1.7 + i*0.02, 0.14 + i*0.32, 0.38 + i*0.32, mats["timber"], col, bevel=0.04)
    for s in range(5):
        lib.add_box(f"YardStep_{s}", -4.4, -2.4, 0.5 + s*0.65, 1.2 + s*0.65, 0.0, 0.28 * (s+1), mats["limestone"], col, bevel=0.03)

    # 3. 真三维层叠茅草单坡木棚 + 圆顶土坯陶窑 + 暗黑窑洞口内跃动真窑火 + 缕缕青烟
    det.add_thatch_shed("Kiln_Shed", 3.6, 3.2, 0.0, 6.8, 4.8, 3.2, mats, col, roof_type='shed')
    bm_k = bmesh.new()
    bmesh.ops.create_uvsphere(bm_k, u_segments=22, v_segments=14, radius=1.95)
    for v in bm_k.verts:
        if v.co.z < 0:
            v.co.z = 0.0
        else:
            v.co.z *= 1.15
    lib.finalize("Clay_Kiln_Dome", bm_k, (3.2, 3.6, 0.0), mats["rammed_earth"], col, uv=0.40, smooth=True)
    lib.add_cyl("Kiln_Void", 2.75, 2.38, 0.0, 1.22, 0.72, 0.56, 14, mats["dark_void"], col)
    det.add_flame_tongues("Kiln_Flames", 2.65, 2.05, 0.12, 0.85, mats, col)
    det.add_point_light("L_Kiln_Fire", (2.3, 1.5, 0.85), 2200, (1.0, 0.38, 0.08), 0.45, col_l)
    det.add_smoke_plume("Kiln_Smoke", 3.2, 3.6, 3.8, 5.5, 0.85, 0.6, mats, col, mat_key="mist_white")
    for i in range(14):
        lib.add_cyl(f"Firewood_{i}", 5.5 + (i%3)*0.20, 2.4 + (i//3)*0.22, 0.08, 1.35, 0.085, 0.075, 7, mats["timber"], col)

    # 4. 两座三层竹木陶埙晾晒架（红陶/灰陶双色 + 真实炭黑按音孔！）
    def add_xun_rack(prefix, cx, cy, yaw):
        parent = bpy.data.objects.new(prefix, None)
        parent.location = (cx, cy, 0.0)
        parent.rotation_euler = (0, 0, yaw)
        col.objects.link(parent)
        for px in (-1.3, 1.3):
            for py in (-0.38, 0.38):
                o = lib.add_cyl(f"{prefix}_P_{px:.1f}_{py:.1f}", px, py, 0.0, 1.48, 0.05, 0.045, 7, mats["timber"], col)
                o.parent = parent
        for lz in (0.38, 0.86, 1.32):
            pl = lib.add_box(f"{prefix}_Shelf_{lz:.2f}", -1.45, 1.45, -0.42, 0.42, lz, lz + 0.055, mats["timber"], col)
            pl.parent = parent
            for k in range(7):
                xx = -1.15 + k * 0.38
                yy = (k % 2 - 0.5) * 0.18
                bm_x = bmesh.new()
                bmesh.ops.create_uvsphere(bm_x, u_segments=12, v_segments=8, radius=0.125)
                for v in bm_x.verts:
                    v.co.z *= 1.38
                m_x = mats["gray_clay"] if (k % 3 == 1) else mats["terracotta"]
                xo = lib.finalize(f"{prefix}_Xun_{lz:.1f}_{k}", bm_x, (xx, yy, lz + 0.19), m_x, col, smooth=True)
                xo.parent = parent
                # 正面 3 个炭黑音孔
                for hx, hz in ((-0.035, 0.21), (0.035, 0.21), (0.0, 0.15)):
                    ho = lib.add_cyl(f"{prefix}_Hole_{lz:.1f}_{k}_{hx:.2f}", xx + hx, yy - 0.12, lz + hz - 0.012, lz + hz + 0.012, 0.016, 0.016, 6, mats["dark_void"], col)
                    ho.parent = parent
    add_xun_rack("XunRack_Front", -3.4, -2.6, math.radians(24))
    add_xun_rack("XunRack_Back", -1.4, 3.2, math.radians(-8))

    # 5. 青铜三足鼎、炭火小盆、石磨矮凳、陶缸
    det.add_bronze_ding_brazier("Z02_Ding", -0.2, 0.6, 0.0, 0.68, mats, col, col_l, lit=False)
    det.add_bronze_ding_brazier("Z02_CoalPan", 0.9, -0.1, 0.0, 0.48, mats, col, col_l, lit=True)
    lib.add_box("Work_Bench", 2.4, 3.4, -2.0, -1.3, 0.0, 0.48, mats["timber"], col)
    lib.add_cyl("GrindStone", 2.9, -1.65, 0.48, 0.66, 0.28, 0.26, 12, mats["limestone"], col)
    for tx, ty in ((-1.2, -3.8), (4.4, -2.8), (0.8, 3.2)):
        lib.add_cyl(f"Pot_{tx:.1f}", tx, ty, 0.0, 0.55, 0.26, 0.32, 12, mats["terracotta"], col)

    # 溪边真分枝古柳
    for idx, (tx, ty, tz, sc) in enumerate(((-17, 10, 0.4, 1.35), (-22, 22, 0.8, 1.25), (-9, 28, 1.0, 1.15))):
        det.add_aaa_willow_tree(f"Z02_Willow_{idx}", tx, ty, tz, sc, mats, col, seed=idx + 33)

    set_camera("Cam_Z02", (-5.2, -9.2, 4.6), (1.0, 2.4, 1.4), lens=29.0)
    save_and_render("Z02_陶埙补器人破窑小院")

# ==============================================================================
# Z03: 官署验料卡口与简牍棚 (1:1 对齐参考图)
# ==============================================================================
def build_Z03():
    scene, mats = reset_scene()
    col = make_col("Z03_Checkpoint")
    col_l = make_col("Z03_Lights")

    # 1. 青苔石板大道 + 左侧高大细粒版筑黄土城墙 + 粗石护脚 + 顶部防卫木栅
    lib.add_box("Main_Road", -6, 18, -22, 72, -0.3, 0.0, mats["flagstone"], col, bevel=0.0, uv=0.22)
    det.add_stone_masonry_wall("Wall_Foot", -9.5, -5.8, -18, 65, 0.0, 2.2, mats["limestone"], col, seed=71)
    lib.add_tapered_terrace("Wall_Rammed", -18, -5.6, -18, 68, 2.2, 11.8, 1.6, mats["rammed_earth"], col, uv=0.18)
    for py in range(-8, 42, 1):
        lib.add_cyl(f"TopPalisade_{py}", -7.4, py * 0.9, 11.6, 13.6, 0.09, 0.05, 6, mats["timber"], col)
    for wy in (24, 48):
        lib.add_tapered_terrace(f"WallBastion_{wy}", -12, -3.5, wy - 4, wy + 4, 0.0, 13.2, 1.2, mats["rammed_earth"], col)
    # 右侧木栅栏关卡
    for py in range(8, 38, 1):
        lib.add_cyl(f"Palisade_{py}", 7.6, py * 1.1, 0.0, 3.2, 0.10, 0.07, 7, mats["timber"], col)
    lib.add_box("PalisadeBar", 7.45, 7.75, 8.5, 41.0, 1.6, 1.78, mats["timber"], col)

    # 2. 真三维层叠茅草人字木构验料棚 + 青铜双盘天平 + 简牍木案
    det.add_thatch_shed("Check_Shed", -1.8, 3.0, 0.0, 7.6, 5.2, 3.6, mats, col, roof_type='gable')
    lib.add_box("Scale_Beam", -4.8, -1.6, 1.6, 1.8, 2.55, 2.72, mats["bronze"], col)
    lib.add_cyl("Scale_Rod", -3.2, 1.7, 2.72, 3.55, 0.04, 0.04, 8, mats["bronze"], col)
    for px in (-4.5, -1.9):
        lib.add_cyl(f"Scale_Pan_{px:.1f}", px, 1.7, 1.15, 1.25, 0.52, 0.45, 14, mats["bronze"], col)
        for ang in (0, 2.1, 4.2):
            lib.add_cyl(f"Scale_Chain_{px:.1f}_{ang:.1f}", px + math.cos(ang)*0.32, 1.7 + math.sin(ang)*0.32, 1.25, 2.55, 0.015, 0.015, 6, mats["bronze"], col)
    lib.add_box("Desk_Top", -1.2, 0.6, 3.2, 4.4, 0.82, 0.90, mats["timber"], col)
    for lx in (-1.0, 0.4):
        for ly in (3.35, 4.25):
            lib.add_box(f"Desk_Leg_{lx:.1f}_{ly:.1f}", lx-0.06, lx+0.06, ly-0.06, ly+0.06, 0.0, 0.82, mats["timber"], col)
    lib.add_cyl("BambooScrolls", -0.3, 3.8, 0.90, 0.98, 0.16, 0.16, 10, mats["rope"], col)

    # 3. 棚前青铜锭栈板堆 + 真实 12 辐条木运料车（彻底零穿模！）+ 前景火鼎
    det.add_copper_ingot_pallet("IngotStack_1", -3.0, -2.4, 0.0, mats, col, rows=3, cols=4, layers=3)
    det.add_copper_ingot_pallet("IngotStack_2", -2.2, 1.4, 0.0, mats, col, rows=3, cols=4, layers=3)
    det.add_wooden_cart("OxCart_Main", 3.4, 6.8, 0.0, math.radians(-10), mats, col)
    det.add_wooden_cart("HandCart_Left", -4.4, -0.4, 0.0, math.radians(18), mats, col)
    det.add_bronze_ding_brazier("Fore_Ding_R", 4.6, -2.6, 0.0, 1.05, mats, col, col_l, lit=True)
    det.add_bronze_ding_brazier("Mid_Ding_R", 6.2, 7.5, 0.0, 0.88, mats, col, col_l, lit=True)

    # 4. 远景熔炉黑烟 + 山坡与树木
    lib.add_cyl("Bg_Smelter", 5.8, 40, 0.0, 8.2, 2.4, 1.1, 12, mats["kiln_brick"], col)
    det.add_flame_tongues("Bg_SmelterFire", 5.8, 37.8, 1.0, 1.4, mats, col)
    det.add_point_light("L_BgSmelt", (5.8, 36.5, 2.4), 12000, (1.0, 0.35, 0.06), 1.5, col_l)
    det.add_smoke_plume("Bg_SmeltSmoke", 5.8, 40, 8.6, 14.0, 2.0, 2.5, mats, col, mat_key="smoke_dark")
    lib.add_tapered_terrace("Bg_Hill", -35, 65, 58, 130, 0.0, 24.0, 26.0, mats["hill_slope"], col, uv=0.04)
    det.add_aaa_willow_tree("Z03_BgTree", 12, 46, 0.0, 1.4, mats, col, seed=303)

    set_camera("Cam_Z03", (1.2, -7.8, 2.5), (-0.8, 8.5, 2.2), lens=28.0)
    save_and_render("Z03_官署验料卡口与简牍棚")

# ==============================================================================
# Z04: 护坊运铜石埠码头 (1:1 对齐参考图)
# ==============================================================================
def build_Z04():
    scene, mats = reset_scene()
    col = make_col("Z04_Wharf")
    col_l = make_col("Z04_Lights")

    # 1. 宽阔漕溪水面 + 左岸泥滩芦苇乱石 + 右侧多层真块石码头与高耸细粒版筑黄土城墙
    lib.add_box("Canal_Water", -32, 4, -22, 92, -1.6, 0.0, mats["water"], col, bevel=0.0, uv=0.14)
    lib.add_tapered_terrace("Mud_BankL", -48, -10.5, -22, 92, -1.6, 0.8, 3.8, mats["earth_ground"], col)
    det.add_reed_clumps("Wharf_Reeds", [(-11.0, -6, 0.0, 26, 1.0), (-11.5, 4, 0.0, 28, 1.15), (-12.0, 16, 0.0, 26, 1.2)], mats, col, seed=401)
    det.add_natural_boulders("Wharf_Rocks", [(-10.8, -10, 0.0, 0.8), (-11.2, 2, 0.1, 0.9), (-11.5, 12, 0.1, 1.0)], mats, col, seed=402)

    det.add_stone_masonry_wall("Wharf_QuayWall", -0.6, 0.6, -18, 72, -1.2, 1.8, mats["limestone"], col, seed=91)
    lib.add_box("Wharf_Deck", 0.2, 18.0, -18, 72, -1.0, 1.8, mats["flagstone"], col, bevel=0.03, uv=0.22)
    for s in range(5):
        lib.add_box(f"WharfStep_{s}", -1.8 + s*0.42, 0.4, -2.0, 3.2, -0.2, 0.35*(s+1), mats["limestone"], col, bevel=0.03)
    det.add_stone_masonry_wall("Upper_RetainWall", 12.0, 13.5, -18, 72, 1.8, 6.2, mats["limestone"], col, seed=92)
    lib.add_tapered_terrace("Royal_HighWall", 14.0, 44.0, -15, 78, 6.2, 19.5, 3.8, mats["rammed_earth"], col, uv=0.14)
    # 石墙顶防卫木栅
    for py in range(-12, 55, 1):
        lib.add_cyl(f"WharfFence_{py}", 12.8, py * 1.1, 6.2, 8.2, 0.09, 0.06, 6, mats["timber"], col)

    # 2. 码头中央巨型西周重木绞盘起重吊架（双立柱 + 三角斜撑 + 真实 8 辐条大木绞轮 + 吊臂与悬吊青石块）
    cx, cy = 4.2, 8.5
    for dy in (-1.1, 1.1):
        lib.add_cyl(f"Crane_Post_{dy:.1f}", cx, cy + dy, 1.8, 9.2, 0.24, 0.20, 8, mats["timber"], col)
        # 斜撑木腿
        bm_s = bmesh.new()
        bmesh.ops.create_cone(bm_s, cap_ends=True, segments=7, radius1=0.18, radius2=0.15, depth=5.2)
        lib.finalize(f"Crane_Strut_{dy:.1f}", bm_s, (cx + 1.4, cy + dy, 4.0), mats["timber"], col, rot=(0, math.radians(-30), 0))
    bm_b = bmesh.new()
    bmesh.ops.create_cube(bm_b, size=1.0, matrix=Matrix.Diagonal((10.8, 0.38, 0.38, 1.0)))
    lib.finalize("Crane_Boom", bm_b, (cx - 1.2, cy, 7.6), mats["timber"], col, rot=(0, math.radians(22), 0))
    # 绕绳大木滚筒 + 真实 8 辐条手推大绞轮
    lib.add_cyl("Crane_Drum", cx, cy, 2.9, 3.5, 0.38, 0.38, 12, mats["rope"], col)
    det.add_spoked_wheel("Crane_WinchWheel", cx, cy - 1.35, 3.2, 0.95, 0.09, 8, mats, col)
    lib.add_cyl("Crane_Rope", cx - 5.4, cy, 3.2, 9.4, 0.055, 0.055, 8, mats["rope"], col)
    lib.add_box("Crane_HangingStone", cx - 6.1, cx - 4.7, cy - 0.65, cy + 0.65, 2.1, 3.3, mats["limestone"], col, bevel=0.06)

    # 3. 岸边真三维层叠茅草货棚 + 带斜撑挂灯木柱 + 前景火鼎
    for sy in (2.5, 14.5, 28.0):
        det.add_thatch_shed(f"Wharf_Shed_{sy:.0f}", 9.2, sy, 1.8, 4.8, 6.2, 3.2, mats, col, roof_type='shed')
    for ly in (-2.5, 12.0, 24.0, 36.0):
        px = 5.8 if ly < 0 else 1.8
        lib.add_cyl(f"LampPost_{ly:.0f}", px, ly, 1.8, 6.0, 0.16, 0.13, 8, mats["timber"], col)
        lib.add_box(f"LampArm_{ly:.0f}", px - 1.4, px + 0.2, ly - 0.08, ly + 0.08, 5.4, 5.56, mats["timber"], col)
        lib.add_box(f"Lantern_{ly:.0f}", px - 1.3, px - 0.9, ly - 0.18, ly + 0.18, 4.7, 5.2, mats["molten"], col)
        det.add_point_light(f"L_Lamp_{ly:.0f}", (px - 1.1, ly, 4.8), 2200, (1.0, 0.54, 0.16), 0.35, col_l)
    det.add_bronze_ding_brazier("Wharf_Ding_Fore", 5.2, -5.2, 1.8, 0.92, mats, col, col_l, lit=True)
    det.add_bronze_ding_brazier("Wharf_Ding_Mid", 2.2, 18.0, 1.8, 0.85, mats, col, col_l, lit=True)

    # 4. 溪面 3 艘满载铜锭石坯的平底木船 + 木跳板
    det.add_zhou_barge("Barge_1_Fore", -4.2, -2.5, 0.0, math.radians(78), mats, col)
    det.add_zhou_barge("Barge_2_Mid", -5.2, 14.5, 0.0, math.radians(84), mats, col)
    det.add_zhou_barge("Barge_3_Far", -6.0, 32.0, 0.0, math.radians(88), mats, col)
    lib.add_box("Gangplank", -2.8, 0.6, -0.8, 0.1, 0.65, 0.78, mats["timber"], col)

    # 5. 远景冒烟竖炉 + 黑烟柱 + 石桥与真分枝古柳
    lib.add_cyl("Bg_WharfFurnace", 4.5, 48, 2.0, 10.5, 2.8, 1.2, 12, mats["kiln_brick"], col)
    det.add_flame_tongues("Bg_WharfFire", 4.5, 45.4, 2.6, 1.6, mats, col)
    det.add_point_light("L_BgWharf", (4.5, 44.0, 4.0), 18000, (1.0, 0.35, 0.06), 1.8, col_l)
    det.add_smoke_plume("Bg_WharfSmoke", 4.5, 48, 11.0, 16.0, 2.4, -3.5, mats, col, mat_key="smoke_dark")
    lib.add_box("Bg_FarBridge", -26, 6, 64, 68, 2.6, 3.6, mats["limestone"], col)
    for idx, (tx, ty, tz, sc) in enumerate(((-16, 18, 0.4, 1.3), (-18, 42, 0.5, 1.45))):
        det.add_aaa_willow_tree(f"Z04_Willow_{idx}", tx, ty, tz, sc, mats, col, seed=idx + 77)

    set_camera("Cam_Z04", (-4.8, -14.2, 5.4), (3.8, 12.0, 3.6), lens=28.0)
    save_and_render("Z04_护坊运铜石埠码头")

def main():
    build_Z01()
    build_Z02()
    build_Z03()
    build_Z04()
    print("[BATCH 1 v2 AAA DONE] Z01-Z04 upgraded 5 tiers & rendered!")

if __name__ == "__main__":
    main()
