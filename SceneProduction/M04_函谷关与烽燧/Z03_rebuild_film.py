# -*- coding: utf-8 -*-
"""
Z03 南外关阻马石壕与验声寨门 — 电影级 95+ 实景重构版 (Z03_rebuild_film.py)
严格对标 Z03 AI 电影级概念参考图：
1. 横锁狭谷的冷青巨石外关寨墙 + 左右两座收分方形角楼墩台 + 正中深陷矩形黑铁双扇铆钉寨门（两旁壁火把与兵器架）
2. 寨前深切石砌阻马壕沟 + 中央跨壕木桥 + 4 排交错密布的秦制削尖巨木拒马阵（Cheval-de-frise）
3. 前景右侧石台核心声学装置：重木龙门架悬吊大型铜绿包浆秦制“验声巨钟” + 持槌敲钟的秦甲验声卫士 + 熊熊青铜大鼎
4. 前景左侧阶梯高台（大鼎与双卫士）+ 桥前受检牵马商旅/驿使与持火把卫士 + 城墙上 6 面竖幅金字秦旗与巡城兵
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

sys.path.insert(0, r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01")
import m04_film_aaa_lib as lib


def add_cheval_de_frise(x1, x2, y, z0, mats, col):
    """秦军交错削尖巨木拒马阵"""
    bm = bmesh.new()
    length = abs(x2 - x1); cx = (x1 + x2) * 0.5
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.11, radius2=0.11, depth=length,
                          matrix=Matrix.Translation((cx, y, z0 + 0.65)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
    n = max(4, int(length / 0.58))
    for i in range(n):
        px = min(x1, x2) + (i + 0.5) * (length / n)
        for ang in (math.radians(38), math.radians(-38)):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=0.075, radius2=0.012, depth=1.85,
                                  matrix=Matrix.Translation((px, y, z0 + 0.68)) @ Matrix.Rotation(ang, 4, 'X'))
    lib.finalize("Z03_ChevalDeFrise", bm, (0, 0, 0), mats["timber"], col, uv=0.6)


def add_bronze_verification_bell(cx, cy, z0, mats, col):
    """参考图右侧台核心：重木架悬吊大型铜绿包浆青铜验声巨钟！"""
    bm_f = bmesh.new()
    for sx in (-1.35, 1.35):
        bmesh.ops.create_cube(bm_f, size=1.0, matrix=Matrix.Translation((sx, 0, 1.85)) @ Matrix.Diagonal((0.26, 0.26, 3.7, 1.0)))
        bmesh.ops.create_cube(bm_f, size=1.0, matrix=Matrix.Translation((sx, 0, 0.14)) @ Matrix.Diagonal((0.36, 1.65, 0.28, 1.0)))
    bmesh.ops.create_cube(bm_f, size=1.0, matrix=Matrix.Translation((0, 0, 3.55)) @ Matrix.Diagonal((3.5, 0.34, 0.34, 1.0)))
    bmesh.ops.create_cube(bm_f, size=1.0, matrix=Matrix.Translation((0, 0, 0.22)) @ Matrix.Diagonal((3.0, 0.24, 0.24, 1.0)))
    lib.finalize("Z03_BellFrame", bm_f, (cx, cy, z0), mats["timber"], col, uv=0.6)

    bm_b = bmesh.new(); segs = 32
    prof = [(0.0, 0.96), (0.18, 0.86), (0.55, 0.72), (0.86, 0.62), (0.98, 0.45), (1.0, 0.02)]
    rings = [[bm_b.verts.new((math.cos(j * math.tau / segs) * r, math.sin(j * math.tau / segs) * r, 1.15 + t * 1.75)) for j in range(segs)] for t, r in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs; bm_b.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bmesh.ops.create_cone(bm_b, cap_ends=True, segments=12, radius1=0.14, radius2=0.14, depth=0.68, matrix=Matrix.Translation((0, 0, 3.15)))
    bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
    lib.finalize("Z03_BronzeBell", bm_b, (cx, cy, z0), mats["verdigris"], col, uv=0.5, smooth=True)


def add_vertical_flag(x, y, z, h, mats, col):
    bm_p = bmesh.new()
    bmesh.ops.create_cone(bm_p, cap_ends=True, segments=8, radius1=0.045, radius2=0.025, depth=h)
    bmesh.ops.create_cone(bm_p, cap_ends=True, segments=6, radius1=0.025, radius2=0.025, depth=1.05,
                          matrix=Matrix.Translation((0, 0, h * 0.5 - 0.30)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
    bmesh.ops.create_cone(bm_p, cap_ends=True, segments=6, radius1=0.055, radius2=0.005, depth=0.38, matrix=Matrix.Translation((0, 0, h * 0.5 + 0.18)))
    lib.finalize("Z03_FlagPole", bm_p, (x, y, z + h * 0.5), mats["iron"], col, smooth=True)
    bm_b = bmesh.new()
    bmesh.ops.create_grid(bm_b, x_segments=6, y_segments=10, size=1.0)
    uv = bm_b.loops.layers.uv.verify()
    for f in bm_b.faces:
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x + 0.5, lp.vert.co.y + 0.5)
    for v in bm_b.verts:
        u = v.co.x; t = 0.5 - v.co.y
        v.co.x = u * 0.92; v.co.z = -t * 2.25; v.co.y = math.sin(t * 4.5) * 0.06
    lib.finalize("Z03_VertFlag", bm_b, (x, y - 0.06, z + h - 0.32), mats["gold_banner"], col, smooth=True, auto_uv=False)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="misty", sun_rot=(46, -16, -20), sun_energy=2.2,
                                 mist_center=(0, 66, 26), mist_size=(160, 160, 74), mist_density=0.0078, mist_y_fade=True)
    mats = lib.make_standard_palette()

    # 1. Wet Mud-and-Flagstone Approach Road + Deep Stone Anti-Cavalry Moat + Timber Crossing Bridge!
    lib.add_flagstones(-16.0, 16.0, -22.0, -2.5, 0.0, mats["road_wet"], mats["mortar"], col, seed=303)
    lib.add_flagstones(-16.0, 16.0, 2.2, 13.5, 0.0, mats["road_wet"], mats["mortar"], col, seed=304)
    # Stone-lined defensive trench/moat (y = -2.5..+2.2, z = -3.4..0.0)
    lib.add_box("MoatFloor", -20.0, 20.0, -2.6, 2.3, -3.6, -3.1, mats["mud_wet"], col, 0.0)
    lib.add_box("MoatWallS", -20.0, 20.0, -3.4, -2.4, -3.4, 0.05, mats["ashlar"], col, 0.04)
    lib.add_box("MoatWallN", -20.0, 20.0, 2.1, 3.1, -3.4, 0.05, mats["ashlar"], col, 0.04)
    # Heavy Timber Crossing Bridge over the moat (x = -2.6..+2.6, y = -2.7..+2.4)
    bm_br = bmesh.new()
    for i in range(14):
        by = -2.5 + i * 0.38
        bmesh.ops.create_cube(bm_br, size=1.0, matrix=Matrix.Translation((0.0, by, 0.06)) @ Matrix.Diagonal((5.1, 0.34, 0.14, 1.0)))
    for sx in (-2.5, 2.5):
        bmesh.ops.create_cube(bm_br, size=1.0, matrix=Matrix.Translation((sx, -0.15, 0.25)) @ Matrix.Diagonal((0.36, 5.4, 0.42, 1.0)))
    lib.finalize("Z03_MoatBridge", bm_br, (0, 0, 0), mats["planks"], col, uv=0.6)

    # 2. Main South Outer Pass Curtain Wall + Twin Battered Square Bastions + Rectangular Black Iron Gate!
    lib.add_box("OuterWall", -26.0, 26.0, 11.5, 17.5, -2.0, 9.2, mats["ashlar"], col, 0.06)
    lib.add_corbelled_parapet("OuterWallPar", -25.0, 25.0, 11.5, 14.0, 9.2, mats["monolith"], col)
    for sx in (-1, 1):
        bx = sx * 9.8
        lib.add_box(f"Bastion_{sx}", bx - 3.6, bx + 3.6, 8.8, 16.5, -2.0, 11.4, mats["ashlar"], col, 0.06)
        lib.add_parapet_ring(f"BastionPar_{sx}", bx - 3.6, bx + 3.6, 8.8, 16.5, 11.4, mats["monolith"], col, merlon_step=1.8)
    # Central Recessed Rectangular Iron Double Gate (3-Piece Stone Frame Jambs + Lintel revealing Studded Iron Double Doors!)
    lib.add_box("GateJambL", -4.4, -3.12, 10.6, 12.2, 0.0, 7.6, mats["monolith"], col, 0.05)
    lib.add_box("GateJambR",  3.12, 4.4, 10.6, 12.2, 0.0, 7.6, mats["monolith"], col, 0.05)
    lib.add_box("GateLintel", -4.4, 4.4, 10.6, 12.2, 6.28, 7.65, mats["monolith"], col, 0.05)
    lib.add_box("GateVoid", -3.2, 3.2, 12.2, 13.0, 0.0, 6.4, mats["dark_void"], col, 0.0)
    lib.add_box("IronDoor", -3.1, 3.1, 11.45, 11.95, 0.0, 6.3, mats["iron"], col, 0.02)
    bm_d = bmesh.new()
    for rx in (-2.3, -1.2, -0.08, 0.08, 1.2, 2.3):
        bmesh.ops.create_cube(bm_d, size=1.0, matrix=Matrix.Translation((rx, 11.40, 3.15)) @ Matrix.Diagonal((0.16, 0.16, 6.3, 1.0)))
    for rz in [0.9, 2.0, 3.1, 4.2, 5.3]:
        bmesh.ops.create_cube(bm_d, size=1.0, matrix=Matrix.Translation((0.0, 11.40, rz)) @ Matrix.Diagonal((6.1, 0.16, 0.16, 1.0)))
    # Rows of forged iron studs + twin bronze door-ring knockers!
    for rx in (-2.7, -1.75, -0.65, 0.65, 1.75, 2.7):
        for rz in (0.55, 1.45, 2.55, 3.65, 4.75, 5.75):
            bmesh.ops.create_uvsphere(bm_d, u_segments=6, v_segments=4, radius=0.075, matrix=Matrix.Translation((rx, 11.36, rz)))
    lib.finalize("Z03_IronRibs", bm_d, (0, 0, 0), mats["bronze"], col, smooth=True)
    # Twin antique bronze lion-ring gate knockers
    bm_kn = bmesh.new()
    for sx in (-0.85, 0.85):
        bmesh.ops.create_cone(bm_kn, cap_ends=True, segments=16, radius1=0.34, radius2=0.34, depth=0.14,
                              matrix=Matrix.Translation((sx, 11.32, 2.45)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
    lib.finalize("Z03_GateKnockers", bm_kn, (0, 0, 0), mats["bronze_gold"], col, smooth=True)
    lib.add_wall_torch(-4.4, 10.8, 2.8, mats, col, lcol, energy=900.0)
    lib.add_wall_torch( 4.4, 10.8, 2.8, mats, col, lcol, energy=900.0)

    # 3. Left & Right Elevated Stone Flanking Terraces (Left: Steps + Brazier; Right: Bronze Verification Bell + Brazier!)
    lib.add_box("LeftTerrace", -19.0, -7.8, -4.5, 8.8, -2.0, 2.2, mats["ashlar"], col, 0.05)
    lib.add_box("LeftCap", -19.1, -7.7, -4.6, 8.9, 2.2, 2.45, mats["monolith_light"], col, 0.03)
    for si in range(9):
        lib.add_box(f"LStep_{si}", -7.8 + si * 0.34, -7.45 + si * 0.34, 3.6, 7.6, 0.0, 2.2 - si * 0.24, mats["monolith"], col, 0.02)
    lib.add_ding_brazier(-12.2, -1.2, 2.45, mats, col, lcol, scale=0.88, energy=2600.0, plinth=False)

    lib.add_box("RightTerrace", 6.8, 19.5, -5.5, 7.8, -2.0, 2.3, mats["ashlar"], col, 0.05)
    lib.add_box("RightCap", 6.7, 19.6, -5.6, 7.9, 2.3, 2.55, mats["monolith_light"], col, 0.03)
    add_bronze_verification_bell(12.2, -0.8, 2.55, mats, col)
    lib.add_ding_brazier(8.6, -2.4, 2.55, mats, col, lcol, scale=0.92, energy=2800.0, plinth=False)

    # 4. 4 Rows of Sharpened Wooden Cheval-de-Frise Barricades flanking the moat & bridge!
    add_cheval_de_frise(-10.8, -3.2, -3.5, 0.0, mats, col)
    add_cheval_de_frise( 3.2,  9.2, -3.8, 0.0, mats, col)
    add_cheval_de_frise(-7.2, -3.0,  3.2, 0.0, mats, col)
    add_cheval_de_frise( 3.0,  7.6,  3.2, 0.0, mats, col)

    # 5. Vertical Qin Banners, Armored Guards, Bell Striker & Checkpoint Travelers with 2 Pack Horses!
    for fx, fy, fz in [(-15.0, -3.2, 2.45), (-9.8, 11.4, 11.8), (-4.0, 10.6, 9.6), (4.0, 10.6, 9.6), (9.8, 11.4, 11.8), (15.5, 11.0, 9.6)]:
        add_vertical_flag(fx, fy, fz, 5.2, mats, col)
    # Guards on walls, gate, platforms, bell striker & checkpoint inspection!
    for gx, gy, gz, pose, rz in [
        (-13.8, -0.5, 2.45, "halberd", 0.2), (-10.6, -0.5, 2.45, "halberd", -0.2),
        (14.2, -1.2, 2.55, "drummer", -1.4),  # Bell striker raising mallet beside the bronze bell!
        (-3.2, 9.2, 0.0, "halberd", 0.0), (3.2, 9.2, 0.0, "halberd", 0.0),
        (-3.6, -5.8, 0.0, "halberd", 0.4), (1.6, -6.2, 0.0, "halberd", -0.4),
        (-5.5, -8.5, 0.0, "stand", 0.6), (-1.2, -7.8, 0.0, "stand", -0.4),
        (-6.0, 12.2, 10.0, "halberd", 0.0), (6.0, 12.2, 10.0, "halberd", 0.0), (14.5, 12.2, 10.0, "halberd", 0.0),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose=pose, rot_z=rz)
    # 2 Checkpoint Pack Horses standing before the moat bridge!
    for hx, hy, mk, rz in [(-4.2, -8.4, "horse_bay", 0.45), (-1.8, -8.8, "horse_dark", 0.30)]:
        bm_h = bmesh.new()
        bmesh.ops.create_uvsphere(bm_h, u_segments=12, v_segments=8, radius=0.42, matrix=Matrix.Translation((0, 0, 1.10)) @ Matrix.Diagonal((0.86, 1.95, 0.90, 1.0)))
        bmesh.ops.create_cone(bm_h, cap_ends=True, segments=8, radius1=0.24, radius2=0.14, depth=0.78, matrix=Matrix.Translation((0, 0.78, 1.48)) @ Matrix.Rotation(math.radians(32), 4, 'X'))
        bmesh.ops.create_cone(bm_h, cap_ends=True, segments=8, radius1=0.14, radius2=0.08, depth=0.50, matrix=Matrix.Translation((0, 1.08, 1.66)) @ Matrix.Rotation(math.radians(115), 4, 'X'))
        for lx, ly in [(-0.18, -0.50), (0.18, -0.46), (-0.18, 0.50), (0.18, 0.54)]:
            bmesh.ops.create_cone(bm_h, cap_ends=True, segments=7, radius1=0.04, radius2=0.10, depth=0.92, matrix=Matrix.Translation((lx, ly, 0.46)))
        lib.finalize("Z03_PackHorse", bm_h, (hx, hy, 0.0), mats[mk], col, smooth=True, rot=(0, 0, rz), auto_uv=False)

    # 6. Sheer Misty Stratified Canyon Walls framing the Outer Pass!
    lib.add_stratified_cliff("Z03_CliffW", -20.5, -20.0, 62.0, -4.0, 68.0, 1.0, mats["cliff"], col, seed=301, ny=120, nz=80, slope_out=6.5, pinch_in=3.0)
    lib.add_stratified_cliff("Z03_CliffE",  20.5, -20.0, 62.0, -4.0, 68.0, -1.0, mats["cliff"], col, seed=311, ny=120, nz=80, slope_out=6.5, pinch_in=3.0)
    lib.add_mist_mountain("Z03_FarPeak", 4.0, 138.0, 145.0, 46.0, mats["cliff_far"], col, seed=317, z_base=-6.0)

    # 7. Elevated 3/4 Checkpoint Camera matching Z03 Concept Art!
    lib.set_camera(scene, "Cam_Z03", loc=(-1.2, -19.2, 6.2), target=(0.8, 12.0, 4.0), lens=22.5)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z03_南外关阻马石壕与验声寨门_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z03_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
