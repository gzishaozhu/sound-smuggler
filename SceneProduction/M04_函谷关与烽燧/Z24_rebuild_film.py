# -*- coding: utf-8 -*-
"""
Z24 关北望秦大阙与黑铁封关巨闸 — 电影级 95+ 实景重构版 (Z24_rebuild_film.py)
严格对标 Z24 AI 电影级概念参考图：
1. 极度庄严对称的低机位一点透视：巍峨双阙重墩式秦制巨石关门楼（粗凿收分大石墩 + 出挑悬臂齿垛冠顶 + 中央高耸半圆巨石拱门）
2. 拱门核心重器：半降状态、锋刃森寒的『黑铁格栅尖刺封关巨闸』（Portcullis）+ 门墙外侧双滑轮组与直垂地面的粗壮黑铁提升巨链！
3. 绝杀明暗纵深对比：透过暗青巨石拱门洞与尖刺铁闸下方，直望关外明亮苍茫、云雾缭绕的广袤关中秦川丘陵原野！
4. 前景湿润反光石板大道 + 两侧阶梯石座、4 座炽燃三足青铜大鼎、两面悬垂金篆玄黑长旗、低空缭绕薄雾与 10 名对称持戟秦甲禁军！
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

sys.path.insert(0, r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01")
import m04_film_aaa_lib as lib


def add_spiked_portcullis_gate(cx, y, z_bottom, width, height, mats, col):
    """参考图灵魂：半降黑铁格栅尖刺封关巨闸 + 底部寒光尖刃！"""
    bm = bmesh.new()
    hw = width * 0.5
    # Vertical heavy iron bars with sharp forged downward spikes at bottom!
    n_v = 11
    for i in range(n_v):
        px = cx - hw + width * (i / (n_v - 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((px, y, z_bottom + height * 0.5)) @ Matrix.Diagonal((0.14, 0.16, height, 1.0)))
        # Forged pyramid downward spike tip!
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.12, radius2=0.008, depth=0.68,
                              matrix=Matrix.Translation((px, y, z_bottom - 0.34)) @ Matrix.Rotation(math.pi, 4, 'X'))
    # Horizontal crossbars riveting the portcullis grid
    n_h = 7
    for j in range(n_h):
        pz = z_bottom + 0.18 + (height - 0.36) * (j / (n_h - 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, y, pz)) @ Matrix.Diagonal((width + 0.25, 0.20, 0.16, 1.0)))
    lib.finalize("Z24_IronPortcullis", bm, (0, 0, 0), mats["iron"], col, uv=0.8)


def add_wall_pulley_and_chain(x, y, z_top, z_bot, mats, col):
    """门楼外墙对称大型青铜滑轮组 + 粗大黑铁提升链条"""
    bm = bmesh.new()
    # Upper & lower bronze pulley housings bolted to stone wall
    for zp in (z_top - 1.2, z_bot + 1.0):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, y - 0.35, zp)) @ Matrix.Diagonal((0.95, 0.72, 1.45, 1.0)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.55, radius2=0.55, depth=0.35,
                              matrix=Matrix.Translation((x, y - 0.42, zp)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
    # Massive interlocking iron chain links descending vertically down facade!
    z = z_bot + 0.2; k = 0
    while z < z_top + 1.8:
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, y - 0.52, z)) @ Matrix.Rotation((k % 2) * 1.57, 4, 'Z') @ Matrix.Diagonal((0.26, 0.12, 0.36, 1.0)))
        z += 0.26; k += 1
    lib.finalize("Z24_GateChainPulley", bm, (0, 0, 0), mats["iron"], col, uv=0.6)


def add_vertical_qin_standard(x, y, z, h, mats, col):
    """参考图左右两侧高挑竖幅金篆玄黑红边秦字长旗（含真实『秦』字纹与三叉垂尾 Alpha）！"""
    bm_p = bmesh.new()
    bmesh.ops.create_cone(bm_p, cap_ends=True, segments=8, radius1=0.055, radius2=0.035, depth=h)
    bmesh.ops.create_cone(bm_p, cap_ends=True, segments=6, radius1=0.035, radius2=0.035, depth=1.85,
                          matrix=Matrix.Translation((0, 0, h * 0.5 - 0.55)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
    bmesh.ops.create_cone(bm_p, cap_ends=True, segments=6, radius1=0.08, radius2=0.008, depth=0.55, matrix=Matrix.Translation((0, 0, h * 0.5 + 0.25)))
    lib.finalize("Z24_StandardPole", bm_p, (x, y, z + h * 0.5), mats["iron"], col, smooth=True)
    bm_b = bmesh.new(); bmesh.ops.create_grid(bm_b, x_segments=8, y_segments=12, size=1.0)
    uv = bm_b.loops.layers.uv.verify()
    for f in bm_b.faces:
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x + 0.5, lp.vert.co.y + 0.5)
    for v in bm_b.verts:
        u = v.co.x; t = 0.5 - v.co.y
        v.co.x = u * 1.56; v.co.z = -t * 3.95; v.co.y = math.sin(t * 4.5) * 0.08
    lib.finalize("Z24_StandardBanner", bm_b, (x, y - 0.08, z + h - 0.58), mats["gold_banner"], col, smooth=True, auto_uv=False)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="misty", sun_rot=(36, -12, 165), sun_energy=2.6,
                                 mist_center=(0, 26, 2.0), mist_size=(140, 120, 14), mist_density=0.011, mist_y_fade=False)
    mats = lib.make_standard_palette()
    # Rolling misty northern Qin grassland plain material visible through the open gate arch!
    mats["qin_plains"] = lib.make_qin_stone("Z24_QinPlains", "brown_mud_02", uv_scale=0.04, val=0.68, sat=0.45, tint_rgb=(0.56, 0.64, 0.46), bump_str=0.45, ao_fac=0.25, streak_fac=0.15)

    # 1. Symmetrical Wet Reflective Flagstone Avenue + Stepped Flanking Stone Plinths!
    lib.add_flagstones(-18.0, 18.0, -20.0, 24.0, 0.0, mats["cobble_wet"], mats["mortar"], col, tile_w=1.22, tile_h=1.18, seed=240)
    for side in (-1, 1):
        for s in range(4):
            lib.add_box(f"SideStep_{side}_{s}", side * (5.6 + s * 0.55), side * 18.5, -14.0, 10.5, s * 0.22, (s + 1) * 0.22, mats["monolith"], col, 0.025)

    # 2. HERO ARCHITECTURE: Monumental Symmetrical North Qin Twin-Towered Gatehouse ("望秦大阙", y = 9.5..18.5m)!
    # Central arched gate bridge section (x = -6.8..+6.8, spring_z = 5.4, ar = 4.35, top_z = 11.6)
    lib.add_stone_arch_wall("Z24_MainGateArch", 0.0, 9.8, 8.2, 6.8, 4.35, 5.4, 11.8, mats["ashlar"], mats["monolith_light"], col, segs=36)
    lib.add_corbelled_parapet("Z24_GateCenterPar", -6.8, 6.8, 9.8, 12.2, 11.8, mats["monolith"], col, merlon_step=1.85)
    # Recessed open heavy studded iron-bound timber gate leaves folded open inside arch jambs!
    for side in (-1, 1):
        lib.add_box(f"OpenDoorLeaf_{side}", side * 4.05, side * 4.32, 10.6, 15.6, 0.0, 7.6, mats["iron"], col, 0.03)

    # Colossal Battered Flanking Twin Que Towers (x = ±6.8..±14.2, height = 16.8m) with Heavy Corbelled Crenellated Crowns!
    for side in (-1, 1):
        tx1, tx2 = sorted([side * 6.5, side * 14.5])
        cx_t = (tx1 + tx2) * 0.5
        bm_t = bmesh.new()
        v0 = [bm_t.verts.new((cx_t - 4.3, 8.8, 0.0)), bm_t.verts.new((cx_t + 4.3, 8.8, 0.0)),
              bm_t.verts.new((cx_t + 4.3, 18.4, 0.0)), bm_t.verts.new((cx_t - 4.3, 18.4, 0.0))]
        v1 = [bm_t.verts.new((cx_t - 3.4, 9.6, 14.2)), bm_t.verts.new((cx_t + 3.4, 9.6, 14.2)),
              bm_t.verts.new((cx_t + 3.4, 17.6, 14.2)), bm_t.verts.new((cx_t - 3.4, 17.6, 14.2))]
        bm_t.faces.new(v0[::-1]); bm_t.faces.new(v1)
        for i in range(4): ni = (i + 1) % 4; bm_t.faces.new((v0[i], v0[ni], v1[ni], v1[i]))
        bmesh.ops.bevel(bm_t, geom=bm_t.edges[:], offset=0.08, segments=2, affect='EDGES', clamp_overlap=True)
        lib.finalize(f"Z24_QueTower_{side}", bm_t, (0, 0, 0), mats["ashlar"], col, uv=0.85)
        # Overhanging corbelled machicolated crown platform + battlements!
        lib.add_corbelled_parapet(f"Z24_TowerCrownS_{side}", cx_t - 3.7, cx_t + 3.7, 9.2, 18.0, 14.4, mats["monolith"], col, merlon_step=1.85)
        lib.add_parapet_ring(f"Z24_TowerCrownRing_{side}", cx_t - 3.7, cx_t + 3.7, 9.2, 18.0, 14.6, mats["monolith"], col, merlon_step=1.85)
        # Continuing outer curtain walls extending off frame left & right!
        lib.add_box(f"OuterWingWall_{side}", side * 14.0, side * 34.0, 11.2, 17.8, 0.0, 10.6, mats["ashlar"], col, 0.06)
        lib.add_corbelled_parapet(f"OuterWingPar_{side}", min(side * 14.0, side * 34.0), max(side * 14.0, side * 34.0), 11.2, 13.8, 10.6, mats["monolith"], col, merlon_step=2.0)

    # 3. Spiked Black-Iron Portcullis Gate (Half-Raised inside Arch!) + Twin Exterior Pulleys & Giant Iron Chains!
    add_spiked_portcullis_gate(0.0, 12.2, 5.2, 8.6, 5.4, mats, col)
    add_wall_pulley_and_chain(-5.6, 9.8, 11.5, 0.2, mats, col)
    add_wall_pulley_and_chain( 5.6, 9.8, 11.5, 0.2, mats, col)

    # 4. Through-the-Arch Bright Northern Qin Plains & Rolling Hills Horizon!
    bm_pl = bmesh.new(); nx, ny = 48, 48; pg = []
    for iy in range(ny + 1):
        ty = iy / ny; y = 20.0 + ty * 280.0; row = []
        for ix in range(nx + 1):
            tx = ix / nx; x = -120.0 + tx * 240.0
            hill = max(0.0, (y - 55.0) / 140.0) * (12.0 + 10.0 * math.sin(x * 0.032 + 0.8) + 6.0 * math.cos(y * 0.024 - x * 0.018))
            row.append(bm_pl.verts.new((x, y, -0.2 + hill)))
        pg.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm_pl.faces.new((pg[iy][ix], pg[iy][ix + 1], pg[iy + 1][ix + 1], pg[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_pl, faces=bm_pl.faces)
    lib.finalize("Z24_NorthernPlains", bm_pl, (0, 0, 0), mats["qin_plains"], col, uv=0.08, smooth=True)
    lib.add_mist_mountain("Z24_FarHills", 0.0, 320.0, 280.0, 48.0, mats["cliff_far"], col, seed=247, z_base=-4.0)

    # 5. Foreground Symmetrical Braziers, Vertical Gold-Black Qin Standards & 10 Ceremonial Halberdier Guards!
    for bx, by, bz, sc, en in [
        (-9.8, -4.2, 0.88, 1.02, 2600.0), (9.8, -4.2, 0.88, 1.02, 2600.0),
        (-7.4,  4.8, 0.88, 0.72, 1800.0), (7.4,  4.8, 0.88, 0.72, 1800.0),
    ]:
        lib.add_ding_brazier(bx, by, bz, mats, col, lcol, scale=sc, energy=en, sparks=True, plinth=False)

    add_vertical_qin_standard(-14.2, -1.5, 0.88, 9.6, mats, col)
    add_vertical_qin_standard( 14.2, -1.5, 0.88, 9.6, mats, col)

    for side in (-1, 1):
        for gx, gy, gz, rz in [
            (side * 12.6, -4.5, 0.88, side * 12), (side * 11.4, -3.5, 0.88, side * 16),
            (side * 8.6, 0.8, 0.88, side * 20), (side * 5.2, 6.2, 0.0, side * 42),
            (side * 3.8, 12.8, 0.0, side * 85),
        ]:
            lib.add_qin_guard(gx, gy, gz, mats, col, pose="halberd", rot_z=math.radians(rz))

    # 6. Monumental Low Symmetrical One-Point Hero Camera!
    lib.set_camera(scene, "Cam_Z24", loc=(0.0, -14.8, 2.55), target=(0.0, 12.0, 5.6), lens=21.5)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z24_关北望秦大阙与黑铁封关巨闸_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z24_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
