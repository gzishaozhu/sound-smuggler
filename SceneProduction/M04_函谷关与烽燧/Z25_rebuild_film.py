# -*- coding: utf-8 -*-
"""
Z25 关外北段秦直道哨坪与远山烽台 — 电影级 95+ 实景重构版 (Z25_rebuild_film.py)
严格对标 Z25 AI 电影级概念参考图：
1. 前景左侧高筑的方形巨石哨坪台（四围粗凿石垛、湿润反光石板台面、石阶入口、两块阴刻『秦界/关外』石碑、3 座炽燃青铜火盆、迎风黑红秦字战旗与两名远眺秦甲哨兵）
2. 中央纵贯天地直插苍茫雾海天际的史诗奇观——『秦直道』：笔直宏伟的高架条石护坡大道，沿黄土丘陵与山涧沟壑一路笔直延伸至数百米外云雾远山！
3. 远景层峦叠翠的冷青苍黄山丘群峰之间，星罗棋布点缀 6 座山巅炽燃狼烟的远程联防烽火台，一举展现大秦千里驰道与烽燧军情网的磅礴气魄！
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector, Matrix

sys.path.insert(0, r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01")
import m04_film_aaa_lib as lib


def add_distant_hilltop_beacon(x, y, z, mats, col, lcol, scale=1.0):
    lib.add_box(f"HillBcn_{x}_{y}", x - 2.4 * scale, x + 2.4 * scale, y - 2.4 * scale, y + 2.4 * scale, z - 6.0, z + 3.2 * scale, mats["ashlar"], col, 0.06)
    lib.add_vol_fire_volume((x, y, z + 3.0 * scale), 1.6 * scale, 1.6 * scale, 4.8 * scale, mats["fire"], col)
    sm_mat = lib.make_volumetric_smoke_plume(f"Z25_Sm_{int(x)}", density=2.2, color=(0.035, 0.042, 0.052))
    for nd in sm_mat.node_tree.nodes:
        if nd.type == 'MAP_RANGE':
            if abs(nd.inputs["To Min"].default_value - 2.8) < 0.2: nd.inputs["To Min"].default_value = 0.20
            if abs(nd.inputs["To Max"].default_value - 0.96) < 0.05: nd.inputs["To Max"].default_value = 0.64
    bm_s = bmesh.new(); bmesh.ops.create_cube(bm_s, size=2.0)
    for v in bm_s.verts: v.co.z = (v.co.z + 1.0) * 0.5
    ms = bpy.data.meshes.new(f"Z25_DistSmoke_{lib.next_idx()}"); bm_s.to_mesh(ms); bm_s.free()
    os_o = bpy.data.objects.new(ms.name, ms); os_o.location = (x, y, z + 5.2 * scale); os_o.scale = (5.5 * scale, 5.5 * scale, 22.0 * scale)
    os_o.rotation_euler = (0.0, math.radians(38), 0.0); os_o.data.materials.append(sm_mat); col.objects.link(os_o)
    ld = bpy.data.lights.new(f"HillBcnPt_{x}", type='POINT'); ld.energy = 6500.0 * scale; ld.color = (1.0, 0.34, 0.03)
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (x, y - 1.5, z + 4.8 * scale); lo.visible_glossy = False; lcol.objects.link(lo)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="dusk_storm", sun_rot=(36, -24, -32), sun_energy=2.3,
                                 mist_center=(22, 130, 6), mist_size=(340, 360, 72), mist_density=0.0052, mist_y_fade=False)
    mats = lib.make_standard_palette()
    # Weathered olive-grey northern Qin loess hill steppe terrain
    mats["loess_hills"] = lib.make_qin_stone(
        "Z25_LoessSteppe", "brown_mud_02", uv_scale=0.055, val=0.44, sat=0.50,
        tint_rgb=(0.56, 0.62, 0.42), bump_str=0.85, ao_fac=0.58, streak_fac=0.32, moss_fac=0.45
    )

    # 1. Vast Rolling Northern Qin Loess Hills & Misty Gullies Terrain (x=-140..+180, y=-20..+360)
    bm_tr = bmesh.new(); nx, ny = 96, 110; tg = []
    def hill_z(x, y):
        # Straight central causeway corridor runs diagonally along x = 0.5 + (y + 2.0) * (77.5 / 327.0)
        xc = 0.5 + (y + 2.0) * (77.5 / 327.0)
        dx = abs(x - xc)
        # Keep terrain cleanly BELOW the elevated stone highway corridor, with sharp eroded loess ravines & craggy ridges on flanks!
        corridor_mask = min(1.0, max(0.0, (dx - 8.5) / 14.0))
        flank = min(30.0, (max(0.0, dx - 14.0) / 52.0) ** 1.15 * 24.0)
        erod = 4.2 * (1.0 - abs(math.sin(x * 0.055 + y * 0.038))) + 2.4 * math.cos(x * 0.12 - y * 0.085) + 1.4 * math.sin(x * 0.22 + y * 0.19)
        return -5.2 + (flank + erod) * corridor_mask

    for iy in range(ny + 1):
        ty = iy / ny; y = -22.0 + ty * 380.0; row = []
        for ix in range(nx + 1):
            tx = ix / nx; x = -140.0 + tx * 320.0
            row.append(bm_tr.verts.new((x, y, hill_z(x, y))))
        tg.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm_tr.faces.new((tg[iy][ix], tg[iy][ix + 1], tg[iy + 1][ix + 1], tg[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_tr, faces=bm_tr.faces)
    lib.finalize("Z25_NorthernHills", bm_tr, (0, 0, 0), mats["loess_hills"], col, uv=0.06, smooth=True)

    # 2. HERO LANDSCAPE: Ramrod-Straight Elevated Stone-Kerbed Qin Imperial Straight Highway ("秦直道", 320m straight into the horizon!)
    p_start = Vector((0.5, -2.0, -2.2)); p_end = Vector((78.0, 325.0, -3.5))
    dv = p_end - p_start; L_road = dv.length; ang_r = math.atan2(dv.y, dv.x)
    # Main straight elevated stone embankment + dressed stone paving + low kerbs + stone mile-posts!
    bm_rd = bmesh.new(); n_seg = 64
    for i in range(n_seg):
        t = (i + 0.5) / n_seg; c = p_start.lerp(p_end, t); sl = L_road / n_seg + 0.15
        m_emb = Matrix.Translation((c.x, c.y, c.z - 4.2)) @ Matrix.Rotation(ang_r, 4, 'Z') @ Matrix.Diagonal((sl, 8.2, 8.4, 1.0))
        bmesh.ops.create_cube(bm_rd, size=1.0, matrix=m_emb)
    lib.finalize("Z25_StraightHighwayEmbankment", bm_rd, (0, 0, 0), mats["ashlar"], col, uv=0.65)
    # Wet stone paved deck + low stone parapet kerbs + mileposts every 18m!
    bm_dk = bmesh.new()
    m_deck = Matrix.Translation((p_start + p_end) * 0.5 + Vector((0, 0, 0.08))) @ Matrix.Rotation(ang_r, 4, 'Z') @ Matrix.Diagonal((L_road, 7.6, 0.22, 1.0))
    bmesh.ops.create_cube(bm_dk, size=1.0, matrix=m_deck)
    for side in (-1, 1):
        perp = Vector((-dv.y, dv.x, 0)).normalized()
        kc = (p_start + p_end) * 0.5 + perp * (side * 3.85) + Vector((0, 0, 0.48))
        bmesh.ops.create_cube(bm_dk, size=1.0, matrix=Matrix.Translation(kc) @ Matrix.Rotation(ang_r, 4, 'Z') @ Matrix.Diagonal((L_road, 0.55, 0.65, 1.0)))
        for mi in range(1, 16):
            mc = p_start.lerp(p_end, mi / 16.0) + perp * (side * 3.85) + Vector((0, 0, 1.05))
            bmesh.ops.create_cube(bm_dk, size=1.0, matrix=Matrix.Translation(mc) @ Matrix.Rotation(ang_r, 4, 'Z') @ Matrix.Diagonal((0.46, 0.52, 0.72, 1.0)))
    lib.finalize("Z25_HighwayDeckAndKerbs", bm_dk, (0, 0, 0), mats["cobble_wet"], col, uv=0.45)

    # 3. FOREGROUND-LEFT HERO: Raised Square Stone Sentry Watch-Platform ("哨坪") + Boundary Steles + 3 Braziers + Flag + 2 Sentries!
    # Platform centered at (-6.8, -4.5, z=0.0) standing 2.2m above surrounding grassy embankment!
    lib.add_box("SentryBase", -11.5, -2.0, -9.2, 0.2, -5.0, 0.0, mats["ashlar"], col, 0.06)
    lib.add_flagstones(-11.0, -2.5, -8.7, -0.3, 0.0, mats["cobble_wet"], mats["mortar"], col, tile_w=1.05, tile_h=1.05, seed=250)
    # Low crenellated stone parapet around the sentry platform with entry opening on south-east side!
    lib.add_parapet_ring("SentryParapet", -11.4, -2.1, -9.1, 0.1, -0.35, mats["monolith"], col, merlon_step=1.65)
    # Solid entrance stone steps descending from front-right of platform (-6.2..-3.0, y=-9.2..-11.6)
    bm_st = bmesh.new()
    for s in range(6):
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((-4.6, -9.3 - s * 0.42, -0.15 - s * 0.30 - 0.8)) @ Matrix.Diagonal((3.4, 0.46, 1.6, 1.0)))
    lib.finalize("Z25_PlatformStairs", bm_st, (0, 0, 0), mats["monolith_light"], col, uv=0.9)
    # Carved Qin Boundary Marker Steles ("秦界" & "关外") flanking the steps!
    lib.add_box("SteleQinJie", -7.2, -6.5, -10.8, -10.4, -2.0, -0.2, mats["monolith_light"], col, 0.05)
    lib.add_box("SteleGuanWai", -2.4, -1.7, -9.6, -9.2, -2.0, -0.1, mats["monolith_light"], col, 0.05)

    # 3 Blazing Bronze Braziers + Tall Vertical Qin Banner + 2 Armored Sentries gazing North down the Straight Highway!
    for bx, by in [(-10.2, -5.2), (-7.8, -6.6), (-6.8, -1.8), (-3.2, -2.2)]:
        lib.add_ding_brazier(bx, by, 0.0, mats, col, lcol, scale=0.62, energy=1850.0, sparks=True, plinth=False)
    lib.add_qin_banner(-8.2, -2.4, 0.0, 5.4, mats, col, dir_sign=-1.0, tilt_x=-0.04, mat_key="banner")
    lib.add_qin_guard(-5.8, -3.2, 0.0, mats, col, pose="halberd", rot_z=math.radians(-155))
    lib.add_qin_guard(-4.4, -3.8, 0.0, mats, col, pose="halberd", rot_z=math.radians(-145))

    # 4. 6 Distant Hilltop Relay Beacon Towers burning with Dark Wolf-Smoke across the Misty Horizon!
    for bx, by, sc in [(-54.0, 128.0, 1.15), (-18.0, 118.0, 1.05), (18.0, 175.0, 0.95), (56.0, 215.0, 0.85), (105.0, 155.0, 1.1), (118.0, 225.0, 0.95)]:
        add_distant_hilltop_beacon(bx, by, hill_z(bx, by), mats, col, lcol, scale=sc)

    # Layered Distant Blue-Grey Horizon Mountain Ranges closing the sky cleanly!
    lib.add_mist_mountain("Z25_HorizonL", -115.0, 295.0, 220.0, 72.0, mats["cliff_far"], col, seed=251, z_base=-12.0)
    lib.add_mist_mountain("Z25_HorizonC",   20.0, 345.0, 260.0, 62.0, mats["cliff_far"], col, seed=257, z_base=-14.0)
    lib.add_mist_mountain("Z25_HorizonR",  155.0, 315.0, 220.0, 68.0, mats["cliff_far"], col, seed=263, z_base=-12.0)

    # 5. Concept-Matched Elevated Panoramic Camera framing Sentry Platform Left + Endless Qin Straight Road & 6 Beacons!
    lib.set_camera(scene, "Cam_Z25", loc=(-5.8, -17.2, 4.9), target=(14.0, 48.0, 1.2), lens=24.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z25_关外北段秦直道哨坪与远山烽台_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z25_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
