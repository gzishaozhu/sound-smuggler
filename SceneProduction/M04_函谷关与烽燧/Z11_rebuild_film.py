# -*- coding: utf-8 -*-
"""
Z11 西崖螺旋登城石井 — 电影级 95+ 实景重构版 (Z11_rebuild_film.py)
严格对标 Z11 AI 电影级概念参考图（极具视觉震撼力的仰拍建筑奇观！）：
1. 井径 18m、深 38m 的巨石圆柱形垂直登城竖井，内壁沿顺时针盘旋 5.5 圈厚重巨石悬挑楼梯与弧形石栏杆！
2. 井心正中直通天际的 40m 高氧化铜绿青铜回纹传声中轴巨柱（每圈带 4 爪回纹青铜套箍，直抵圆形天井口！）
3. 顶部圆形露天采光天井倾泻而下的冷蓝体积耶稣光（Volumetric God Rays）+ 沿螺旋井壁盘旋而上的 24 盏暖橙铁架火把 + 巡阶秦军玄甲卫士！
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
    scene, col, lcol = lib.init_cycles_scene(samples=160, exposure=0.35)
    # Bright cool overcast sky visible through the circular open sky-well at z = 38m + interior god-ray mist!
    lib.setup_outdoor_atmosphere(scene, style="misty", sun_rot=(18, -12, 10), sun_energy=2.8,
                                 mist_center=(0, 0, 19), mist_size=(22, 22, 38), mist_density=0.011, mist_y_fade=False)
    mats = lib.make_standard_palette()

    R_shaft = 9.2
    H_shaft = 38.0
    # 1. Massive Cylindrical Dressed-Stone Vertical Shaft Wall (inward-facing masonry cylinder!)
    bm_w = bmesh.new(); segs = 48; nz = 24
    rings = []
    for iz in range(nz + 1):
        z = (iz / nz) * H_shaft
        rings.append([bm_w.verts.new((math.cos(j * math.tau / segs) * R_shaft, math.sin(j * math.tau / segs) * R_shaft, z)) for j in range(segs)])
    for iz in range(nz):
        for j in range(segs):
            jn = (j + 1) % segs
            bm_w.faces.new((rings[iz][j], rings[iz + 1][j], rings[iz + 1][jn], rings[iz][jn]))
    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
    lib.finalize("Z11_StoneShaftWall", bm_w, (0, 0, 0), mats["ashlar"], col, uv=0.55)
    # Solid dark stone floor well base below camera
    lib.add_box("ShaftFloor", -10.5, 10.5, -10.5, 10.5, -2.0, -0.5, mats["monolith"], col, 0.0)

    # 2. 5.5 Turns of Monumental Cantilevered Stone Spiral Stairway + Corbel Brackets + Continuous Curved Stone Parapet!
    bm_st = bmesh.new(); bm_par = bmesh.new(); bm_cor = bmesh.new()
    n_steps = 165
    r_in = R_shaft - 2.35; r_out = R_shaft + 0.15
    for i in range(n_steps):
        a0 = (i / n_steps) * (5.2 * math.tau) - math.radians(70)
        a1 = ((i + 1.08) / n_steps) * (5.2 * math.tau) - math.radians(70)
        z0 = 0.2 + (i / n_steps) * 35.5
        # Solid wedge stone stair tread + underside slab
        pts = [
            (math.cos(a0) * r_in, math.sin(a0) * r_in, z0),
            (math.cos(a0) * r_out, math.sin(a0) * r_out, z0),
            (math.cos(a1) * r_out, math.sin(a1) * r_out, z0),
            (math.cos(a1) * r_in, math.sin(a1) * r_in, z0),
            (math.cos(a0) * r_in, math.sin(a0) * r_in, z0 - 0.58),
            (math.cos(a0) * r_out, math.sin(a0) * r_out, z0 - 0.58),
            (math.cos(a1) * r_out, math.sin(a1) * r_out, z0 - 0.58),
            (math.cos(a1) * r_in, math.sin(a1) * r_in, z0 - 0.58),
        ]
        v = [bm_st.verts.new(p) for p in pts]
        bm_st.faces.new((v[0], v[1], v[2], v[3])); bm_st.faces.new((v[5], v[4], v[7], v[6]))
        bm_st.faces.new((v[0], v[3], v[7], v[4])); bm_st.faces.new((v[0], v[4], v[5], v[1]))
        # Continuous inner curved stone safety parapet (height 1.05m!)
        rp0, rp1 = r_in, r_in + 0.38
        pp = [
            (math.cos(a0) * rp0, math.sin(a0) * rp0, z0 + 1.05),
            (math.cos(a0) * rp1, math.sin(a0) * rp1, z0 + 1.05),
            (math.cos(a1) * rp1, math.sin(a1) * rp1, z0 + 1.05),
            (math.cos(a1) * rp0, math.sin(a1) * rp0, z0 + 1.05),
            (math.cos(a0) * rp0, math.sin(a0) * rp0, z0 - 0.10),
            (math.cos(a0) * rp1, math.sin(a0) * rp1, z0 - 0.10),
            (math.cos(a1) * rp1, math.sin(a1) * rp1, z0 - 0.10),
            (math.cos(a1) * rp0, math.sin(a1) * rp0, z0 - 0.10),
        ]
        vp = [bm_par.verts.new(p) for p in pp]
        bm_par.faces.new((vp[0], vp[1], vp[2], vp[3])); bm_par.faces.new((vp[0], vp[3], vp[7], vp[4]))
        bm_par.faces.new((vp[1], vp[5], vp[6], vp[2]))
        # Underside stone support corbels every 5 steps!
        if i % 5 == 0:
            ac = (a0 + a1) * 0.5
            bmesh.ops.create_cube(bm_cor, size=1.0, matrix=Matrix.Translation((math.cos(ac) * (R_shaft - 1.15), math.sin(ac) * (R_shaft - 1.15), z0 - 0.85))
                                  @ Matrix.Rotation(ac, 4, 'Z') @ Matrix.Diagonal((2.2, 0.48, 0.52, 1.0)))
    bmesh.ops.recalc_face_normals(bm_st, faces=bm_st.faces)
    bmesh.ops.recalc_face_normals(bm_par, faces=bm_par.faces)
    lib.finalize("Z11_SpiralStairs", bm_st, (0, 0, 0), mats["monolith"], col, uv=0.65)
    lib.finalize("Z11_SpiralParapet", bm_par, (0, 0, 0), mats["monolith_light"], col, uv=0.65)
    lib.finalize("Z11_SpiralCorbels", bm_cor, (0, 0, 0), mats["ashlar"], col, uv=0.65)

    # 3. HERO CENTERPIECE: 40m-Tall Colossal Verdigris-Patinated Bronze Acoustic Resonance Core Column with Carved Flanged Collars!
    bm_c = bmesh.new()
    bmesh.ops.create_cone(bm_c, cap_ends=True, segments=36, radius1=1.22, radius2=1.05, depth=41.0, matrix=Matrix.Translation((0, 0, 20.0)))
    lib.finalize("Z11_BronzeCoreColumn", bm_c, (0, 0, 0), mats["verdigris"], col, uv=0.45, smooth=True)

    bm_fl = bmesh.new()
    for iz in range(9):
        zc = 2.8 + iz * 4.2
        r_c = 1.24 - iz * 0.018
        # Double raised Qin acoustic flange rings + 4 protruding square key-fret bronze lugs per collar!
        bmesh.ops.create_cone(bm_fl, cap_ends=True, segments=32, radius1=r_c + 0.24, radius2=r_c + 0.24, depth=0.42, matrix=Matrix.Translation((0, 0, zc)))
        bmesh.ops.create_cone(bm_fl, cap_ends=True, segments=32, radius1=r_c + 0.14, radius2=r_c + 0.14, depth=0.88, matrix=Matrix.Translation((0, 0, zc)))
        for k in range(4):
            a = k * math.pi * 0.5 + math.pi * 0.25
            bmesh.ops.create_cube(bm_fl, size=1.0, matrix=Matrix.Translation((math.cos(a) * (r_c + 0.34), math.sin(a) * (r_c + 0.34), zc))
                                  @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.55, 0.62, 0.56, 1.0)))
    lib.finalize("Z11_BronzeCollars", bm_fl, (0, 0, 0), mats["bronze"], col, uv=0.5, smooth=True)

    # 4. Spiraling Wall Torches & Tiny Silhouetted Qin Patrol Guards Climbing the Shaft!
    for i in range(22):
        a = (i / 22.0) * (4.4 * math.tau) - math.radians(30)
        z = 2.2 + (i / 22.0) * 30.0
        tx, ty = math.cos(a) * (R_shaft - 0.55), math.sin(a) * (R_shaft - 0.55)
        lib.add_wall_torch(tx, ty, z, mats, col, lcol, energy=950.0, scale=0.95)
        if i % 2 == 0 and z < 24.0:
            gx, gy = math.cos(a + 0.15) * (R_shaft - 1.55), math.sin(a + 0.15) * (R_shaft - 1.55)
            lib.add_qin_guard(gx, gy, z - 0.85, mats, col, pose="halberd", rot_z=a)

    # 5. Blinding Cool-Blue Skylight Spotlight pouring down from Circular Sky-Well at z=44m!
    sp = bpy.data.lights.new("Z11_SkyWellGodRay", type='SPOT')
    sp.energy = 165000.0; sp.color = (0.72, 0.88, 1.0); sp.spot_size = math.radians(48); sp.spot_blend = 0.45; sp.shadow_soft_size = 2.2
    so = bpy.data.objects.new(sp.name, sp); so.location = (0.0, 2.0, 45.0)
    so.rotation_euler = (math.radians(-6), 0.0, 0.0)
    lcol.objects.link(so)

    # 6. Dramatic Worm's-Eye Extreme Upward Camera looking up the Bronze Column into the Bright Circular Sky-Well!
    lib.set_camera(scene, "Cam_Z11", loc=(0.0, -7.2, 2.1), target=(0.0, 0.4, 24.5), lens=16.5)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z11_西崖螺旋登城石井_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z11_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
