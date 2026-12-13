# -*- coding: utf-8 -*-
"""
Z27 东绝壁百米高空快撤悬栈 — 电影级 95+ 实景重构版 (Z27_rebuild_film.py)
严格对标 Z27 AI 电影级概念参考图（录音后 60 秒余波警戒高空快撤悬栈！）：
1. 左侧逼仄高耸的百丈湿苔垂直黑青绝壁，崖壁嵌满铁环与悬垂粗麻安全扶绳、崖壁凿孔伸出的悬挑托木
2. 紧贴绝壁凌空盘旋折返的三段惊险『百米高空快撤木石悬栈』（前景雨湿木板桥面 + 矮石护墩与 1.0m 重木包铁扶手栏杆 + 中段陡峭折返向下斜撑木石阶梯 + 下段贴崖蛇形俯冲云海的长栈道！）
3. 沿栈道急奔持火把的 6 名秦甲斥候，火光映亮湿润黑褐木板反光！
4. 右侧百米惊魂深渊云海：层层绝壁雾谷深处，隐约可见一座灯火辉煌、千炬闪烁的谷底秦军雄关大营缩影，极致高差震撼直追 3A 大片！
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

sys.path.insert(0, r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01")
import m04_film_aaa_lib as lib


def add_cliff_plank_flight(p1, p2, width, mats, col, steps=False, rail_side=1.0, struts=True):
    """一段凌空贴崖而建的雨湿重木悬栈（木板/阶梯 + 底部斜撑悬挑木托架 + 外侧矮石墙与 1.0m 铁箍木扶手！）"""
    v1 = Vector(p1); v2 = Vector(p2); dv = v2 - v1
    horiz = math.hypot(dv.x, dv.y); ang_z = math.atan2(dv.y, dv.x)
    pitch = math.atan2(dv.z, horiz)
    n_p = max(12, int(horiz / 0.42))
    hw = width * 0.5
    perp = Vector((-dv.y, dv.x, 0)).normalized()

    bm_pl = bmesh.new(); bm_st = bmesh.new(); bm_tm = bmesh.new()
    for i in range(n_p):
        t = (i + 0.5) / n_p; c = v1.lerp(v2, t)
        # Individual slightly varied wet timber planks or stepped treads!
        m_pl = Matrix.Translation((c.x, c.y, c.z)) @ Matrix.Rotation(ang_z, 4, 'Z') @ Matrix.Diagonal((horiz / n_p - 0.03, width, 0.14 if not steps else 0.24, 1.0))
        bmesh.ops.create_cube(bm_pl, size=1.0, matrix=m_pl)
        # Low rough stone parapet base along outer abyss edge + heavy timber top rail at z = +1.0m!
        rc = c + perp * (rail_side * (hw - 0.22))
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((rc.x, rc.y, rc.z + 0.34)) @ Matrix.Rotation(ang_z, 4, 'Z') @ Matrix.Diagonal((horiz / n_p + 0.04, 0.44, 0.68, 1.0)))
        if i % 5 == 0:
            # Vertical timber rail post & angled underside cliff bracket struts!
            bmesh.ops.create_cube(bm_tm, size=1.0, matrix=Matrix.Translation((rc.x, rc.y, rc.z + 0.55)) @ Matrix.Rotation(ang_z, 4, 'Z') @ Matrix.Diagonal((0.20, 0.22, 1.15, 1.0)))
            if struts:
                # Diagonal timber support strut angled from outer deck edge back into the left vertical cliff face!
                p_out = c + perp * (rail_side * (hw - 0.2)) + Vector((0, 0, -0.15))
                p_in = c - perp * (rail_side * (hw + 1.8)) + Vector((0, 0, -3.2))
                seg = p_in - p_out; mid = (p_out + p_in) * 0.5; q = seg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
                bmesh.ops.create_cube(bm_tm, size=1.0, matrix=Matrix.Translation(mid) @ q @ Matrix.Diagonal((0.22, 0.22, seg.length, 1.0)))
                # Horizontal crossbeam under planks
                bmesh.ops.create_cube(bm_tm, size=1.0, matrix=Matrix.Translation((c.x, c.y, c.z - 0.22)) @ Matrix.Rotation(ang_z, 4, 'Z') @ Matrix.Diagonal((0.24, width + 1.4, 0.24, 1.0)))
    # Continuous top heavy timber handrail beam along outer edge (height = 1.02m!)
    rail_p1 = v1 + perp * (rail_side * (hw - 0.22)) + Vector((0, 0, 0.98))
    rail_p2 = v2 + perp * (rail_side * (hw - 0.22)) + Vector((0, 0, 0.98))
    rseg = rail_p2 - rail_p1; rmid = (rail_p1 + rail_p2) * 0.5; rq = rseg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(bm_tm, size=1.0, matrix=Matrix.Translation(rmid) @ rq @ Matrix.Diagonal((0.22, 0.24, rseg.length + 0.2, 1.0)))

    lib.finalize("Z27_Planks", bm_pl, (0, 0, 0), mats["planks"], col, uv=0.7)
    lib.finalize("Z27_StoneBaseRail", bm_st, (0, 0, 0), mats["ashlar"], col, uv=0.85)
    lib.finalize("Z27_TimberStrutsRail", bm_tm, (0, 0, 0), mats["timber"], col, uv=0.6)


def add_wall_safety_rope(pts, mats, col):
    """嵌在左崖壁上的铁环与下垂弧线粗麻安全扶绳"""
    bm_i = bmesh.new(); bm_r = bmesh.new()
    for p in pts:
        bmesh.ops.create_cone(bm_i, cap_ends=True, segments=12, radius1=0.14, radius2=0.14, depth=0.06,
                              matrix=Matrix.Translation(p) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
    for i in range(len(pts) - 1):
        p0, p1 = Vector(pts[i]), Vector(pts[i + 1])
        for k in range(10):
            t0, t1 = k / 10.0, (k + 1) / 10.0
            a = p0.lerp(p1, t0) - Vector((0, 0, math.sin(t0 * math.pi) * 0.42))
            b = p0.lerp(p1, t1) - Vector((0, 0, math.sin(t1 * math.pi) * 0.42))
            seg = b - a; mid = (a + b) * 0.5; q = seg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cone(bm_r, cap_ends=True, segments=8, radius1=0.038, radius2=0.038, depth=seg.length + 0.02, matrix=Matrix.Translation(mid) @ q)
    lib.finalize("Z27_CliffIronRings", bm_i, (0, 0, 0), mats["iron"], col, smooth=True)
    lib.finalize("Z27_SafetyRope", bm_r, (0, 0, 0), mats["rope"], col, smooth=True)


def add_valley_fortress_town_far_below(cx, cy, z0, mats, col, lcol):
    """参考图右下方云雾谷底灯火通明的秦军大营与关城缩影（极致百米高差！）"""
    lib.add_box("TownBase", cx - 26.0, cx + 26.0, cy - 22.0, cy + 22.0, z0 - 4.0, z0, mats["mud_wet"], col, 0.0)
    # Outer fortified square stone city walls + 4 corner towers + central gatehouse!
    for wname, x1, x2, y1, y2 in [
        ("TW_S", cx - 24, cx + 24, cy - 20, cy - 17.5), ("TW_N", cx - 24, cx + 24, cy + 17.5, cy + 20),
        ("TW_W", cx - 24, cx - 21.5, cy - 20, cy + 20), ("TW_E", cx + 21.5, cx + 24, cy - 20, cy + 20),
    ]:
        lib.add_box(wname, x1, x2, y1, y2, z0, z0 + 6.5, mats["ashlar"], col, 0.06)
    for tx in (cx - 22.5, cx + 22.5):
        for ty in (cy - 18.5, cy + 18.5):
            lib.add_box(f"TTow_{tx}_{ty}", tx - 3.2, tx + 3.2, ty - 3.2, ty + 3.2, z0, z0 + 10.5, mats["ashlar"], col, 0.06)
    # Inner barracks rows + warm campfires & wall braziers twinkling warmly through the deep gorge mist!
    for bx in (cx - 12, cx, cx + 12):
        for by in (cy - 8, cy + 6):
            lib.add_box(f"THut_{bx}_{by}", bx - 4.2, bx + 4.2, by - 3.0, by + 3.0, z0, z0 + 4.2, mats["ashlar"], col, 0.05)
    for fx, fy, fz in [
        (cx - 22, cy - 18, z0 + 7.2), (cx, cy - 18, z0 + 7.2), (cx + 22, cy - 18, z0 + 7.2),
        (cx - 22, cy + 18, z0 + 7.2), (cx + 22, cy + 18, z0 + 7.2),
        (cx - 8, cy - 1, z0 + 0.5), (cx + 6, cy + 2, z0 + 0.5), (cx + 1, cy - 12, z0 + 0.5),
    ]:
        lib.add_vol_fire_volume((fx, fy, fz), 1.0, 1.0, 2.8, mats["fire_big"], col)
        ld = bpy.data.lights.new(f"TownFire_{fx}_{fy}", type='POINT'); ld.energy = 12000.0; ld.color = (1.0, 0.36, 0.04)
        lo = bpy.data.objects.new(ld.name, ld); lo.location = (fx, fy, fz + 2.2); lo.visible_glossy = False; lcol.objects.link(lo)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="misty", sun_rot=(42, -20, -28), sun_energy=2.3,
                                 mist_center=(24, 65, -24), mist_size=(260, 260, 125), mist_density=0.0085, mist_y_fade=False)
    mats = lib.make_standard_palette()

    # 1. Towering Vertical Wet-Moss Cliff Face on Left (x = -3.8..+2.0 curving back along y = -12..+85m)!
    lib.add_stratified_cliff("Z27_EastMainCliff", -3.2, -16.0, 88.0, -68.0, 54.0, 1.0, mats["cliff"], col, seed=271, ny=120, nz=84, slope_out=4.5, pinch_in=8.0)
    for px, py, pz, psc in [(12.0, 18.0, -2.5, 1.4), (16.0, 32.0, -14.0, 1.6), (22.0, 48.0, -22.0, 1.8), (62.0, 52.0, -12.0, 2.2)]:
        lib.add_cliff_pine(px, py, pz, psc, mats, col, seed=int(abs(px) * 19))

    # 2. THREE DRAMATIC SWITCHBACK CLIFFSIDE ESCAPE PLANKWAY FLIGHTS clinging sheerly over the 100m abyss (railing on RIGHT abyss side!)
    add_cliff_plank_flight((-0.5, -8.5, 0.0), (1.8, 7.5, 1.6), width=3.2, mats=mats, col=col, steps=False, rail_side=-1.0, struts=True)
    lib.add_box("BendLanding1", 0.2, 4.4, 6.8, 10.2, 1.1, 1.65, mats["planks"], col, 0.02)
    add_cliff_plank_flight((3.4, 8.8, 1.5), (14.5, 22.0, -5.2), width=2.8, mats=mats, col=col, steps=True, rail_side=-1.0, struts=True)
    add_cliff_plank_flight((14.2, 23.0, -5.5), (12.8, 42.0, -24.5), width=2.5, mats=mats, col=col, steps=True, rail_side=-1.0, struts=True)

    # Iron cliff-wall rings + sagging hemp safety rope running along foreground cliff face!
    add_wall_safety_rope([(-1.8, -6.5, 1.45), (-1.4, -2.5, 1.75), (-1.0, 1.5, 2.05), (-0.5, 5.5, 2.35)], mats, col)

    # 3. 6 Torch-Bearing Qin Scouts Rushing Along the Dizzying Switchback Plankways!
    for gx, gy, gz, rz, has_t in [
        (0.4, 2.6, 1.1, -12, True), (1.4, 5.2, 1.35, -18, True),
        (7.5, 13.5, -1.2, -35, True), (9.8, 16.5, -2.6, -40, False),
        (12.8, 20.2, -4.4, -45, True), (13.6, 21.8, -5.1, -30, False),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose="halberd", rot_z=math.radians(rz))
        if has_t:
            lib.add_wall_torch(gx - 0.55, gy - 0.15, gz + 1.35, mats, col, lcol, energy=1150.0, scale=0.78)

    # 4. RIGHT-HALF VERTIGO ABYSS: Continuous Dark Canyon Valley Floor (ZERO white bottom void!) + Glowing Fortress Town Far Below!
    lib.add_box("AbyssValleyFloor", -140.0, 220.0, -40.0, 300.0, -56.0, -51.5, mats["cliff_far"], col, 0.0)
    add_valley_fortress_town_far_below(48.0, 88.0, -48.0, mats, col, lcol)
    lib.add_stratified_cliff("Z27_OppositeCliffE", 82.0, 12.0, 185.0, -68.0, 48.0, -1.0, mats["cliff"], col, seed=277, ny=100, nz=70, slope_out=9.0, pinch_in=6.0)
    lib.add_mist_mountain("Z27_FarPeakL", 22.0, 165.0, 125.0, 96.0, mats["cliff_far"], col, seed=281, z_base=-56.0)
    lib.add_mist_mountain("Z27_FarPeakR", 76.0, 215.0, 165.0, 108.0, mats["cliff_far"], col, seed=283, z_base=-58.0)

    # 5. Concept-Matched Dizzying High-Cliff Perspective Camera looking along Wet Planks & Down into Misty Fortress Gorge!
    lib.set_camera(scene, "Cam_Z27", loc=(0.6, -7.8, 3.15), target=(15.5, 32.0, -6.8), lens=19.5)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z27_东绝壁百米高空快撤悬栈_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z27_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
