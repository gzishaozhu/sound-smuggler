# -*- coding: utf-8 -*-
"""
Z10 西崖穿堂风消声岩窟与观谷台 — 电影级 95+ 实景重构版 (Z10_rebuild_film.py)
严格对标 Z10 AI 电影级概念参考图：
1. 粗犷天然悬崖岩石洞口框景（顶部垂岩与右侧洞壁天然包框）+ 室内湿润石板观谷平台与厚重巨石女儿墙垛口
2. 左侧石砌哨所拱室（带眺望箭窗与执弩警戒兵）+ 前景重木秦弩架、箭筒、铜警钟、油灯与炭火青铜矮火盆
3. 凭栏远眺的玄甲持戈守卫剪影 + 洞外云雾弥漫的百丈深峡，俯瞰遥远谷底灯光点点的雄关大营与关墙！
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

sys.path.insert(0, r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01")
import m04_film_aaa_lib as lib


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="misty", sun_rot=(40, -24, -30), sun_energy=2.0,
                                 mist_center=(22, 54, -18), mist_size=(180, 180, 88), mist_density=0.0085, mist_y_fade=False)
    mats = lib.make_standard_palette()

    # 1. Cliffside Lookout Cave Platform (x=-7..+2.8, y=-7..+6, z=0) & Thick Waist-High Stone Parapet along Canyon Edge!
    lib.add_flagstones(-6.5, 2.6, -6.5, 5.5, 0.0, mats["road_wet"], mats["mortar"], col, tile_w=1.15, tile_h=1.05, seed=1010)
    lib.add_box("CliffBaseBelow", -7.5, 3.0, -7.5, 6.2, -32.0, -0.04, mats["cave_rock"], col, 0.0)
    # Thick battered stone crenellated lookout parapet framing right edge of platform (x=2.2..2.9)
    lib.add_box("LookoutWallE", 2.0, 2.85, -4.5, 5.2, 0.0, 1.05, mats["ashlar"], col, 0.04)
    for ym in (-3.6, -1.6, 0.4, 2.4, 4.4):
        lib.add_box(f"LookoutMerl_{ym}", 2.0, 2.85, ym - 0.55, ym + 0.55, 1.05, 1.65, mats["monolith"], col, 0.04)

    # 2. Left Stone Masonry Sentry Bunker Alcove with Slit Embrasure Window + Crossbow Rack & Small Bronze Bell!
    lib.add_box("BunkerWallFront", -6.5, -2.2, 2.2, 3.4, 0.0, 4.4, mats["ashlar"], col, 0.05)
    lib.add_box("BunkerWallSide", -2.4, -1.4, -0.5, 3.4, 0.0, 4.4, mats["ashlar"], col, 0.05)
    lib.add_box("BunkerLintel", -6.5, -1.4, -0.8, 3.4, 3.1, 4.5, mats["ashlar"], col, 0.05)
    lib.add_box("BunkerLedge", -6.2, -4.2, -2.5, -0.6, 0.0, 1.15, mats["monolith"], col, 0.04)
    # Crossbow wooden rack + quivers + bronze warning hand-bell on left stone ledge
    bm_x = bmesh.new()
    for sx in (-0.8, 0.8):
        bmesh.ops.create_cube(bm_x, size=1.0, matrix=Matrix.Translation((sx, 0, 0.65)) @ Matrix.Diagonal((0.12, 0.62, 1.3, 1.0)))
    bmesh.ops.create_cube(bm_x, size=1.0, matrix=Matrix.Translation((0, 0, 1.15)) @ Matrix.Diagonal((1.9, 0.14, 0.12, 1.0)))
    for kx in (-0.5, 0.0, 0.5):
        bmesh.ops.create_cube(bm_x, size=1.0, matrix=Matrix.Translation((kx, 0.05, 0.72)) @ Matrix.Diagonal((0.08, 0.08, 1.1, 1.0)))
        bmesh.ops.create_cube(bm_x, size=1.0, matrix=Matrix.Translation((kx, 0.05, 0.96)) @ Matrix.Diagonal((0.75, 0.06, 0.06, 1.0)))
    lib.finalize("Z10_CrossbowRack", bm_x, (-4.4, -3.5, 0.0), mats["timber"], col, uv=0.6, rot=(0, 0, math.radians(35)))
    bm_bl = bmesh.new()
    bmesh.ops.create_cone(bm_bl, cap_ends=True, segments=16, radius1=0.22, radius2=0.14, depth=0.38)
    lib.finalize("Z10_WarnBell", bm_bl, (-5.1, -1.5, 1.35), mats["verdigris"], col, smooth=True)

    # Low glowing tripod bronze brazier in left foreground + warm cave bounce!
    lib.add_ding_brazier(-3.0, -2.6, 0.0, mats, col, lcol, scale=0.64, energy=2400.0, plinth=False)
    lib.add_wall_torch(-4.4, -1.2, 1.2, mats, col, lcol, energy=500.0, scale=0.45)

    # 3. Natural Rugged Rocky Cave Mouth Arch framing top, left & right edges of the viewport!
    bm_cv = bmesh.new(); segs = 28
    # Thick irregular rock arch shell wrapping camera cleanly from y = -8..+1.5
    for i in range(segs):
        a0 = math.radians(-18) + math.radians(216) * (i / segs)
        a1 = math.radians(-18) + math.radians(216) * ((i + 1) / segs)
        r0 = 6.2 + 0.65 * math.sin(a0 * 5.0) + 0.35 * math.cos(a0 * 9.0)
        r1 = 6.2 + 0.65 * math.sin(a1 * 5.0) + 0.35 * math.cos(a1 * 9.0)
        ro = 11.5
        cy_f, cy_b = -8.5, 2.2
        v = [
            bm_cv.verts.new((math.cos(a0) * r0, cy_f, 1.4 + math.sin(a0) * r0 * 0.72)),
            bm_cv.verts.new((math.cos(a1) * r1, cy_f, 1.4 + math.sin(a1) * r1 * 0.72)),
            bm_cv.verts.new((math.cos(a1) * r1, cy_b, 1.4 + math.sin(a1) * r1 * 0.72)),
            bm_cv.verts.new((math.cos(a0) * r0, cy_b, 1.4 + math.sin(a0) * r0 * 0.72)),
            bm_cv.verts.new((math.cos(a0) * ro, cy_f, 1.4 + math.sin(a0) * ro * 0.72)),
            bm_cv.verts.new((math.cos(a1) * ro, cy_f, 1.4 + math.sin(a1) * ro * 0.72)),
            bm_cv.verts.new((math.cos(a1) * ro, cy_b, 1.4 + math.sin(a1) * ro * 0.72)),
            bm_cv.verts.new((math.cos(a0) * ro, cy_b, 1.4 + math.sin(a0) * ro * 0.72)),
        ]
        bm_cv.faces.new((v[0], v[3], v[2], v[1])); bm_cv.faces.new((v[4], v[5], v[6], v[7]))
        bm_cv.faces.new((v[3], v[7], v[6], v[2]))
    bmesh.ops.recalc_face_normals(bm_cv, faces=bm_cv.faces)
    lib.finalize("Z10_CaveMouthArch", bm_cv, (0.2, 0.0, 0.0), mats["cave_rock"], col, uv=0.22, smooth=True)

    # 4. Hero Lookout Qin Halberdier at Parapet + Second Sentry in Bunker Alcove!
    lib.add_qin_guard(0.55, 0.85, 0.0, mats, col, pose="halberd", rot_z=math.radians(-42))
    lib.add_qin_guard(-3.6, 1.2, 0.0, mats, col, pose="stand", rot_z=math.radians(-70))

    # 5. Deep Misty Canyon Gorge Far Below + Illuminated Pass Fortress Complex squarely framed through the cave mouth!
    z_val = -22.0
    lib.add_box("ValGround", 2.0, 62.0, 10.0, 140.0, z_val - 2.0, z_val, mats["road_wet"], col, 0.0)
    for yw in (28.0, 50.0):
        lib.add_box(f"ValFortW_{yw}", 6.0, 44.0, yw, yw + 4.5, z_val, z_val + 9.5, mats["ashlar"], col, 0.1)
        lib.add_corbelled_parapet(f"ValFortP_{yw}", 6.0, 44.0, yw, yw + 4.5, z_val + 9.5, mats["monolith"], col)
        lib.add_box(f"ValFortGate_{yw}", 19.0, 27.0, yw - 0.5, yw + 5.0, z_val, z_val + 14.0, mats["ashlar"], col, 0.1)
        lib.add_box(f"ValFortHole_{yw}", 21.0, 25.0, yw - 0.8, yw + 5.2, z_val, z_val + 6.2, mats["dark_void"], col, 0.0)
        for bx in (14.0, 20.0, 26.0, 32.0):
            lib.add_vol_fire_volume((bx, yw + 0.5, z_val + 10.2), 0.9, 0.9, 2.8, mats["fire_big"], col)
            ld = bpy.data.lights.new(f"ValPt_{yw}_{bx}", type='POINT'); ld.energy = 8500.0; ld.color = (1.0, 0.36, 0.04)
            lo = bpy.data.objects.new(ld.name, ld); lo.location = (bx, yw - 1.0, z_val + 11.8); lo.visible_glossy = False; lcol.objects.link(lo)

    lib.add_stratified_cliff("Z10_FarCliffW", -6.0, 24.0, 130.0, -32.0, 48.0, 1.0, mats["cliff"], col, seed=1001, ny=96, nz=68, slope_out=9.0, pinch_in=4.0)
    lib.add_stratified_cliff("Z10_FarCliffE", 52.0, 6.0, 130.0, -32.0, 52.0, -1.0, mats["cliff"], col, seed=1009, ny=96, nz=68, slope_out=9.0, pinch_in=6.0)
    lib.add_mist_mountain("Z10_FarPeak", 24.0, 148.0, 145.0, 58.0, mats["cliff_far"], col, seed=1019, z_base=-26.0)

    # 6. Camera inside the rocky cave framing the parapet lookout, warning bell & plunging misty fortress valley!
    lib.set_camera(scene, "Cam_Z10", loc=(-2.8, -6.2, 2.55), target=(10.5, 26.0, -4.8), lens=19.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z10_西崖穿堂风消声岩窟与观谷台_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z10_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
