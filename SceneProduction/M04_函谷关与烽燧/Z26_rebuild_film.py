# -*- coding: utf-8 -*-
"""
Z26 主鼓楼东侧单向落闸滑道与暗门厅 — 电影级 95+ 实景重构版 (Z26_rebuild_film.py)
严格对标 Z26 AI 电影级概念参考图（录音后 60 秒余波警戒单向撤离捷径！）：
1. 地下岩石与巨石垒砌的秘密逃生暗厅（左半部天然湿冷岩壁 + 右半部规整青灰巨石券拱门墙 + 湿润镜面青石板地）
2. 左侧核心撤离机关：从上方天光岩井陡峭倾泻而下的大型铆钉青铜/黑铁弧形『单向快撤滑道』，底端接石砌缓冲座与厚重磨损牛皮缓冲垫！
3. 右侧半开的重木黑铁铆钉『单向暗门』：门外透出冷青迷雾悬崖峡谷微光，门内横贯带有大型青铜齿轮与壁顶吊链滑轮的『单向齿轮落栓巨横梁』！
4. 两名秦甲机关守卒（一人持火把扳动暗门齿轮长柄杠杆，一人守卫滑道旁）+ 铁笼火盆与摇曳壁火把，冷雾暗门天光与暖火倒影张力拉满！
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

sys.path.insert(0, r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01")
import m04_film_aaa_lib as lib


def add_curved_metal_escape_chute(mats, col):
    """参考图左侧核心机关：陡峭弧形 U 槽铆钉青铜黑铁单向撤离滑道 + 底部石砌缓冲槽与牛皮垫！"""
    bm = bmesh.new()
    # Spine curve descending smoothly from high rock chute mouth (-3.8, 9.5, 8.8) down to landing pad (-2.2, 1.2, 0.55)!
    n_len = 28; n_arc = 16; r_u = 1.05
    rings = []
    for i in range(n_len + 1):
        t = i / n_len
        # Curved descent profile (steep at top, leveling gently at bottom landing!)
        y = 10.2 - t * 8.6
        x = -3.8 + t * 1.6
        z = 0.65 + ((1.0 - t) ** 1.65) * 8.2
        # Tangent vector along chute descent
        dt = 0.01; t2 = min(1.0, t + dt)
        y2 = 10.2 - t2 * 8.6; x2 = -3.8 + t2 * 1.6; z2 = 0.65 + ((1.0 - t2) ** 1.65) * 8.2
        tang = Vector((x2 - x, y2 - y, z2 - z)).normalized()
        side_v = Vector((1.0, 0.18, 0.0)).normalized()
        up_v = side_v.cross(tang).normalized()
        row = []
        for j in range(n_arc + 1):
            ang = -math.pi * 0.92 + math.pi * 0.84 * (j / n_arc)  # Deep concave U-trough
            # Outer lip flare
            p = Vector((x, y, z)) + side_v * (math.cos(ang) * r_u) + up_v * ((1.0 + math.sin(ang)) * r_u * 0.85)
            row.append(bm.verts.new(p))
        rings.append(row)
    for i in range(n_len):
        for j in range(n_arc):
            bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][j + 1], rings[i][j + 1]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.12)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize("Z26_MetalEscapeChute", bm, (0, 0, 0), mats["bronze"], col, uv=0.55, smooth=True)

    # Heavy timber trestle legs supporting the steep metal chute from underneath
    for t_s in (0.28, 0.56, 0.80):
        ys = 10.2 - t_s * 8.6; xs = -3.8 + t_s * 1.6; zs = 0.65 + ((1.0 - t_s) ** 1.65) * 8.2
        for dx in (-0.95, 0.95):
            lib.add_box(f"ChuteLeg_{t_s}_{dx}", xs + dx - 0.14, xs + dx + 0.14, ys - 0.16, ys + 0.16, 0.0, zs + 0.4, mats["timber"], col, 0.02)

    # Stone U-shaped landing bumper cradle at bottom of chute cushioned with weathered oxhide pelts!
    lib.add_box("BumpBase", -3.45, -0.95, -0.25, 2.0, 0.0, 0.62, mats["monolith"], col, 0.04)
    lib.add_box("BumpWallL", -3.55, -2.95, -0.25, 2.0, 0.62, 1.48, mats["monolith"], col, 0.04)
    lib.add_box("BumpWallR", -1.45, -0.85, -0.25, 2.0, 0.62, 1.48, mats["monolith"], col, 0.04)
    # Clean flat-draped weathered oxhide cushion pad nestled inside the stone landing bumper (ZERO flying ribbon!)
    lib.add_box("OxhidePadMain", -2.92, -1.48, -0.15, 1.85, 0.62, 0.72, mats["drum_skin"], col, 0.03)
    lib.add_box("OxhideDrapeL", -3.58, -2.92, 0.2, 1.4, 1.44, 1.54, mats["drum_skin"], col, 0.02)
    lib.add_box("OxhideDrapeR", -1.48, -0.82, 0.3, 1.5, 1.44, 1.54, mats["drum_skin"], col, 0.02)


def add_geared_oneway_secret_door(mats, col):
    """参考图右侧半开重木铆钉暗门 + 横贯门扇的大型青铜齿轮锁定横梁与吊链滑轮！"""
    # Heavy stone masonry arch wall angled along the right wall (x = +3.6, y = 0.0..10.5, facing left-south into room!)
    # Place it cleanly along y = 6.2, x = +0.5..+7.5 facing the camera slightly angled for dramatic 3/4 view!
    lib.add_stone_arch_wall("Z26_SecretDoorWall", 3.2, 6.2, 1.5, 4.2, 1.85, 2.8, 6.6, mats["ashlar"], mats["monolith_light"], col, segs=24)
    # Massive half-open iron-studded timber door leaf swung inward on left hinges (leaving right half open to bright misty canyon!)
    lib.add_box("SecretDoorTimber", 1.38, 3.15, 6.35, 6.62, 0.0, 4.45, mats["timber"], col, 0.02, rot=(0, 0, math.radians(-26)))
    # Horizontal geared iron/bronze locking beam spanning right across the door into twin geared racks on left & right jambs!
    lib.add_box("LockingCrossBeam", 0.55, 5.85, 5.75, 6.08, 1.95, 2.32, mats["bronze"], col, 0.02)
    # Twin toothed locking gears & overhead pulley wheels + sagging iron ceiling chains!
    bm_g = bmesh.new()
    for gx in (0.95, 5.45):
        rm = Matrix.Translation((gx, 5.88, 2.14)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X')
        bmesh.ops.create_cone(bm_g, cap_ends=True, segments=20, radius1=0.52, radius2=0.52, depth=0.22, matrix=rm)
        for t in range(14):
            a = t * math.tau / 14.0
            bmesh.ops.create_cube(bm_g, size=1.0, matrix=rm @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((0.58, 0, 0)) @ Matrix.Diagonal((0.14, 0.09, 0.20, 1.0)))
        # Upper wall pulley wheel & vertical hoisting chain
        bmesh.ops.create_cone(bm_g, cap_ends=True, segments=16, radius1=0.28, radius2=0.28, depth=0.18,
                              matrix=Matrix.Translation((gx, 5.95, 4.65)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
        for k in range(18):
            bmesh.ops.create_cube(bm_g, size=1.0, matrix=Matrix.Translation((gx, 5.85, 0.4 + k * 0.24)) @ Matrix.Rotation((k % 2) * 1.57, 4, 'Z') @ Matrix.Diagonal((0.14, 0.07, 0.24, 1.0)))
    # Overhead catenary chain looping from chute ceiling across to door wall
    for k in range(24):
        t = k / 23.0; cx = -2.2 + t * 3.4; cz = 5.4 - math.sin(t * math.pi) * 1.15
        bmesh.ops.create_cube(bm_g, size=1.0, matrix=Matrix.Translation((cx, 5.2, cz)) @ Matrix.Rotation((k % 2) * 1.57, 4, 'X') @ Matrix.Diagonal((0.20, 0.08, 0.12, 1.0)))
    lib.finalize("Z26_DoorGearChains", bm_g, (0, 0, 0), mats["iron"], col, uv=0.6)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.20)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(35, -16, -24), sun_energy=1.8,
                                 mist_center=(2.5, 28, 2.5), mist_size=(90, 90, 42), mist_density=0.0045, mist_y_fade=True)
    mats = lib.make_standard_palette()

    # 1. Wet Flagstone Floor + Rugged Natural Cave Walls Left & Back + Masonry Vault Ceiling with Open Chute Shaft!
    lib.add_flagstones(-7.0, 7.5, -5.0, 11.0, 0.0, mats["cobble_wet"], mats["mortar"], col, tile_w=1.08, tile_h=1.05, seed=260)
    lib.add_box("CaveWallW", -7.5, -5.6, -5.0, 12.0, -0.5, 9.5, mats["cave_rock"], col, 0.10)
    lib.add_box("CaveWallBackL", -6.5, -0.5, 9.8, 12.2, -0.5, 9.5, mats["cave_rock"], col, 0.10)
    lib.add_box("WallE", 6.8, 8.2, -5.0, 8.0, -0.5, 7.2, mats["ashlar"], col, 0.06)
    lib.add_box("WallS", -7.5, 8.2, -6.2, -5.0, -0.5, 7.5, mats["ashlar"], col, 0.06)
    # Heavy stone ceiling over the right half + lintel beam leaving the steep rocky skylight shaft open above the chute!
    lib.add_box("CeilBeam", -5.8, 7.5, -4.5, 7.5, 5.65, 6.65, mats["monolith"], col, 0.06)
    # Cool misty daylight pouring down the vertical chute rock shaft!
    ld_ch = bpy.data.lights.new("Z26_ChuteShaftSky", type='SPOT')
    ld_ch.energy = 24000.0; ld_ch.color = (0.64, 0.84, 1.0); ld_ch.spot_size = math.radians(58.0); ld_ch.spot_blend = 0.5
    lo_ch = bpy.data.objects.new(ld_ch.name, ld_ch); lo_ch.location = (-3.8, 9.2, 9.8)
    lo_ch.rotation_euler = (math.radians(-32), math.radians(-10), 0.0); lcol.objects.link(lo_ch)

    # 2. Hero Escape Chute Left + Geared One-Way Secret Door Right!
    add_curved_metal_escape_chute(mats, col)
    add_geared_oneway_secret_door(mats, col)

    # Bright Misty Cliff Gorge visible directly outside the half-open one-way secret door!
    lib.add_stratified_cliff("Z26_OutsideCliffL", -4.0, 11.0, 75.0, -32.0, 42.0, 1.0, mats["cliff"], col, seed=261, ny=50, nz=40)
    lib.add_stratified_cliff("Z26_OutsideCliffR", 14.0, 11.0, 75.0, -32.0, 44.0, -1.0, mats["cliff"], col, seed=265, ny=50, nz=40)
    ld_ex = bpy.data.lights.new("Z26_ExitMistGlow", type='AREA')
    ld_ex.shape = 'RECTANGLE'; ld_ex.size = 2.8; ld_ex.size_y = 4.2; ld_ex.energy = 1950.0; ld_ex.color = (0.60, 0.82, 1.0)
    lo_ex = bpy.data.objects.new(ld_ex.name, ld_ex); lo_ex.location = (3.8, 9.2, 2.5)
    lo_ex.rotation_euler = (math.radians(-86), 0.0, 0.0); lcol.objects.link(lo_ex)

    # 3. 2 Qin Escape Mechanism Operators + Wall Torches & Low Iron Floor Braziers!
    lib.add_qin_guard(-0.2, 4.2, 0.0, mats, col, pose="halberd", rot_z=math.radians(15))
    lib.add_qin_guard(2.2, 4.0, 0.0, mats, col, pose="stand", rot_z=math.radians(-20))
    # Torch held by door operator!
    lib.add_wall_torch(2.65, 3.85, 1.45, mats, col, lcol, energy=950.0, scale=0.68)
    for tx, ty, tz in [(-5.4, 1.2, 2.6), (0.3, 5.4, 2.8), (6.4, 2.6, 2.9)]:
        lib.add_wall_torch(tx, ty, tz, mats, col, lcol, energy=780.0, scale=0.92)
    lib.add_ding_brazier(0.4, 5.5, 0.0, mats, col, lcol, scale=0.52, energy=1250.0, sparks=True, plinth=False)
    lib.add_ding_brazier(5.6, 4.4, 0.0, mats, col, lcol, scale=0.58, energy=1500.0, sparks=True, plinth=False)

    # 4. Concept-Matched Subterranean Wide-Angle Camera framing Sweeping Chute Left & Half-Open Misty Exit Door Right!
    lib.set_camera(scene, "Cam_Z26", loc=(0.8, -3.6, 2.15), target=(0.2, 7.5, 2.35), lens=19.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z26_主鼓楼东侧单向落闸滑道与暗门厅_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z26_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
