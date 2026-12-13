# -*- coding: utf-8 -*-
"""
Z21 跨谷高空烽燧传警双曲石桥 — 电影级 95+ 实景重构版 (Z21_rebuild_film.py)
严格对标 Z21 AI 电影级概念参考图：
1. 飞架百米云雾深渊的壮阔秦制『敞肩式双曲巨石拱桥』（宽大主跨圆拱 + 拱肩两侧多层小腹拱 + 粗石垛口桥面护栏 + 桥端排水石槽）
2. 桥面两侧对称列阵的 8 座炽燃铁笼烽火盆 + 沿桥快步巡逻执炬传警的秦甲斥候 + 前景迎风黑红秦字战旗
3. 桥尾右上方绝壁之巅：厚重双墩方形巨石关门堡与门洞火光 + 城堡垛口战旗
4. 绝杀立体高差纵深：透过百米高耸主桥拱洞向下俯瞰，云雾谷底隐约可见一座灯火温暖的微小下层秦军大营与关城院落！
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

sys.path.insert(0, r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01")
import m04_film_aaa_lib as lib


def add_open_spandrel_viaduct(y1, y2, z_deck, width, mats, col):
    """参考图灵魂：百米高空敞肩式巨石大跨拱桥（主跨大圆拱 + 两侧 4 个渐次收小拱肩腹拱 + 扎入深渊的高大主桥墩！）"""
    ym = (y1 + y2) * 0.5; span = y2 - y1; hw = width * 0.5
    # Main monumental semicircular arch centered at ym (radius = 13.5m, spring at z_deck - 16.0)
    ar = 13.5; z_sp = z_deck - 16.0; segs = 32
    bm_a = bmesh.new()
    # Thick curved stone main arch ring (thickness 1.8m)
    for i in range(segs):
        a0, a1 = math.pi * (i / segs), math.pi * ((i + 1) / segs)
        y0, z0 = ym - math.cos(a0) * ar, z_sp + math.sin(a0) * ar
        y1p, z1p = ym - math.cos(a1) * ar, z_sp + math.sin(a1) * ar
        ro = ar + 1.85
        yo0, zo0 = ym - math.cos(a0) * ro, z_sp + math.sin(a0) * ro
        yo1, zo1 = ym - math.cos(a1) * ro, z_sp + math.sin(a1) * ro
        vs = [bm_a.verts.new(p) for p in [(-hw, y0, z0), (-hw, y1p, z1p), (-hw, yo1, zo1), (-hw, yo0, zo0),
                                          (hw, y0, z0), (hw, y1p, z1p), (hw, yo1, zo1), (hw, yo0, zo0)]]
        bm_a.faces.new((vs[0], vs[1], vs[2], vs[3])); bm_a.faces.new((vs[5], vs[4], vs[7], vs[6]))
        bm_a.faces.new((vs[0], vs[4], vs[5], vs[1])); bm_a.faces.new((vs[3], vs[2], vs[6], vs[7]))
    bmesh.ops.recalc_face_normals(bm_a, faces=bm_a.faces)
    lib.finalize("Z21_MainArchRing", bm_a, (0, 0, 0), mats["monolith_light"], col, uv=0.7)

    # Massive main abutments & vertical piers plunging 55m down into the misty chasm!
    for sy in (-1, 1):
        py = ym + sy * (ar + 2.8)
        lib.add_box(f"MainPier_{sy}", -hw - 0.6, hw + 0.6, py - 2.6, py + 2.6, z_deck - 58.0, z_deck, mats["ashlar"], col, 0.08)

    # Open-spandrel arcade piers & small arched vaults resting ON TOP of the main arch haunches!
    for side in (-1, 1):
        for k, (dy, r_sp) in enumerate([(5.8, 1.45), (9.4, 1.75), (13.2, 2.05)]):
            cy_s = ym + side * dy
            # Arch ring Z at this dy:
            ang = math.acos(min(0.98, dy / (ar + 1.4)))
            z_base_s = z_sp + math.sin(ang) * (ar + 1.4) - 0.8
            # Spandrel pier columns on left & right of small opening
            for off in (-r_sp - 0.45, r_sp + 0.45):
                lib.add_box(f"SpPier_{side}_{k}_{off}", -hw, hw, cy_s + off - 0.45, cy_s + off + 0.45, z_base_s, z_deck, mats["ashlar"], col, 0.04)
            # Small arch spandrel wall above small opening
            bm_sp = bmesh.new()
            z_sm_sp = z_deck - r_sp - 1.15
            for i in range(12):
                a0, a1 = math.pi * (i / 12.0), math.pi * ((i + 1) / 12.0)
                ya0, za0 = cy_s + math.cos(a0) * r_sp, z_sm_sp + math.sin(a0) * r_sp
                ya1, za1 = cy_s + math.cos(a1) * r_sp, z_sm_sp + math.sin(a1) * r_sp
                vs = [bm_sp.verts.new(p) for p in [(-hw, ya0, za0), (-hw, ya1, za1), (-hw, ya1, z_deck), (-hw, ya0, z_deck),
                                                   (hw, ya0, za0), (hw, ya1, za1), (hw, ya1, z_deck), (hw, ya0, z_deck)]]
                bm_sp.faces.new((vs[0], vs[1], vs[2], vs[3])); bm_sp.faces.new((vs[5], vs[4], vs[7], vs[6]))
                bm_sp.faces.new((vs[0], vs[4], vs[5], vs[1])); bm_sp.faces.new((vs[3], vs[2], vs[6], vs[7]))
            bmesh.ops.recalc_face_normals(bm_sp, faces=bm_sp.faces)
            lib.finalize(f"Z21_SpandrelArch_{side}_{k}", bm_sp, (0, 0, 0), mats["ashlar"], col, uv=0.8)

    # Solid bridge deck roadbed + wet flagstones + full crenellated dual parapets!
    lib.add_box("BridgeRoadDeck", -hw - 0.4, hw + 0.4, y1 - 12.0, y2 + 6.0, z_deck - 0.9, z_deck, mats["monolith"], col, 0.04)
    lib.add_flagstones(-hw + 0.5, hw - 0.5, y1 - 12.0, y2 + 6.0, z_deck, mats["road_wet"], mats["mortar"], col, tile_w=1.25, tile_h=1.25, seed=210)
    # Dual crenellated parapets running the entire bridge length!
    bm_p = bmesh.new()
    for sx in (-hw + 0.25, hw - 0.25):
        bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Translation((sx, (y1 - 12 + y2 + 6) * 0.5, z_deck + 0.48)) @ Matrix.Diagonal((0.68, span + 18.0, 0.96, 1.0)))
        ym_cur = y1 - 11.0
        while ym_cur < y2 + 5.0:
            bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Translation((sx, ym_cur, z_deck + 1.24)) @ Matrix.Diagonal((0.68, 1.02, 0.64, 1.0)))
            ym_cur += 1.95
    bmesh.ops.bevel(bm_p, geom=bm_p.edges[:], offset=0.025, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Z21_BridgeParapet", bm_p, (0, 0, 0), mats["monolith"], col, uv=0.9)


def add_tiny_valley_fortress_below(cx, cy, z0, mats, col, lcol):
    """透过百米桥拱俯瞰的谷底云雾小关城与点点暖火营地（瞬间拉出史诗百米高差！）"""
    lib.add_box("ValFortGround", cx - 18.0, cx + 18.0, cy - 16.0, cy + 16.0, z0 - 2.0, z0, mats["mud_wet"], col, 0.0)
    # Perimeter crenellated walls + tiny gatehouse
    lib.add_box("ValWallS", cx - 16.0, cx + 16.0, cy - 14.0, cy - 12.2, z0, z0 + 5.0, mats["ashlar"], col, 0.05)
    lib.add_box("ValWallN", cx - 16.0, cx + 16.0, cy + 12.2, cy + 14.0, z0, z0 + 5.0, mats["ashlar"], col, 0.05)
    lib.add_box("ValWallW", cx - 16.0, cx - 14.2, cy - 14.0, cy + 14.0, z0, z0 + 5.0, mats["ashlar"], col, 0.05)
    lib.add_box("ValWallE", cx + 14.2, cx + 16.0, cy - 14.0, cy + 14.0, z0, z0 + 5.0, mats["ashlar"], col, 0.05)
    lib.add_box("ValGate", cx - 4.0, cx + 4.0, cy - 14.5, cy - 11.5, z0, z0 + 8.0, mats["ashlar"], col, 0.05)
    lib.add_box("ValGateHole", cx - 1.8, cx + 1.8, cy - 14.8, cy - 11.2, z0, z0 + 3.8, mats["dark_void"], col, 0.0)
    # 4 tiny barracks + 4 tiny warm campfires glowing warmly up through the valley mist!
    for bx, by in [(cx - 7.5, cy + 3.0), (cx + 7.5, cy + 3.0), (cx - 6.0, cy - 5.5), (cx + 6.5, cy - 5.0)]:
        lib.add_box(f"ValHut_{bx}_{by}", bx - 3.2, bx + 3.2, by - 2.0, by + 2.0, z0, z0 + 3.2, mats["ashlar"], col, 0.04)
    for fx, fy in [(cx - 3.0, cy - 2.0), (cx + 4.0, cy + 1.5), (cx - 8.0, cy - 8.5), (cx + 2.0, cy - 9.0)]:
        lib.add_vol_fire_volume((fx, fy, z0 + 0.1), 0.75, 0.75, 2.2, mats["fire_big"], col)
        ld = bpy.data.lights.new(f"ValFire_{fx}", type='POINT'); ld.energy = 6500.0; ld.color = (1.0, 0.36, 0.04)
        lo = bpy.data.objects.new(ld.name, ld); lo.location = (fx, fy, z0 + 1.8); lo.visible_glossy = False; lcol.objects.link(lo)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="misty", sun_rot=(42, -22, -26), sun_energy=2.3,
                                 mist_center=(-8, 35, -24), mist_size=(260, 260, 120), mist_density=0.0085, mist_y_fade=False)
    mats = lib.make_standard_palette()

    # 1. Monumental High-Altitude Open-Spandrel Qin Viaduct Bridge spanning y = 4..48m at z = 0m!
    add_open_spandrel_viaduct(4.0, 48.0, 0.0, 7.6, mats, col)

    # 2. Far-End Towering Cliffside Qin Square Gatehouse Bastion Fortress (y = 50..62m)!
    lib.add_box("FarGateCurtain", -24.0, 22.0, 50.0, 58.0, -45.0, 11.5, mats["ashlar"], col, 0.08)
    lib.add_corbelled_parapet("FarGatePar", -24.0, 22.0, 50.0, 54.0, 11.5, mats["monolith"], col, merlon_step=2.1)
    # Central massive flat-battlement Qin Gatehouse Tower straddling the bridge road!
    lib.add_stone_arch_wall("FarGateArch", 0.0, 49.6, 5.2, 6.2, 2.5, 0.0, 16.5, mats["ashlar"], mats["monolith_light"], col)
    lib.add_parapet_ring("FarGateTowerPar", -6.2, 6.2, 49.4, 55.2, 16.5, mats["monolith"], col, merlon_step=1.8)
    lib.add_box("FarGateVoid", -2.5, 2.5, 53.5, 56.0, 0.0, 4.6, mats["dark_void"], col, 0.0)
    # Flanking outer bastion watchtower on left cliff side
    lib.add_box("FarBastionL", -24.0, -14.5, 48.5, 57.5, -30.0, 14.2, mats["ashlar"], col, 0.08)
    lib.add_parapet_ring("FarBastionLPar", -24.0, -14.5, 48.5, 57.5, 14.2, mats["monolith"], col, merlon_step=1.9)

    # 3. 8 Blazing Iron-Basket Fire Braziers lining BOTH Bridge Parapets + Banners + Patrolling Soldiers!
    for by in (4.5, 15.5, 27.0, 38.5, 47.5):
        lib.add_ding_brazier(-3.1, by, 0.0, mats, col, lcol, scale=0.66, energy=1900.0, sparks=True, plinth=False)
        lib.add_ding_brazier( 3.1, by, 0.0, mats, col, lcol, scale=0.66, energy=1900.0, sparks=True, plinth=False)
    for bx, by, bz in [(-2.8, 49.2, 1.8), (2.8, 49.2, 1.8), (-11.0, 50.2, 12.2), (10.5, 50.2, 12.2)]:
        lib.add_wall_torch(bx, by, bz, mats, col, lcol, energy=1400.0, scale=1.05)

    for fx, fy, fz, h in [(-3.8, -3.5, 0.0, 6.2), (3.8, -1.5, 0.0, 6.0), (-8.5, 50.0, 11.8, 6.5), (8.5, 50.0, 11.8, 6.5), (-3.5, 50.0, 16.8, 6.2), (3.5, 50.0, 16.8, 6.2)]:
        lib.add_qin_banner(fx, fy, fz, h, mats, col, dir_sign=1.0, tilt_x=0.06, mat_key="banner")

    for gx, gy, gz, pose, rz in [
        (-1.8, 1.5, 0.0, "halberd", -15), (0.8, 10.5, 0.0, "halberd", 10), (-1.2, 12.8, 0.0, "stand", 20),
        (0.5, 21.0, 0.0, "halberd", -10), (1.8, 22.2, 0.0, "stand", -18), (-1.6, 26.5, 0.0, "halberd", 15),
        (-0.8, 34.5, 0.0, "halberd", 12), (1.4, 36.2, 0.0, "stand", -15), (-0.4, 43.0, 0.0, "halberd", 5),
        (1.6, 44.5, 0.0, "halberd", -12),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose=pose, rot_z=math.radians(rz))

    # 4. Tiny Warm-Lit Valley Courtyard Fortress far below through the towering main bridge arch!
    add_tiny_valley_fortress_below(-14.0, 24.0, -44.0, mats, col, lcol)

    # 5. Continuous Deep Canyon Valley Terrain + Solid Flanking Chasm Cliffs & Layered Far Peaks (ZERO floating rock sheets!)
    lib.add_box("CanyonAbyssBed", -160.0, 160.0, -50.0, 280.0, -58.0, -52.0, mats["cliff_far"], col, 0.0)
    lib.add_stratified_cliff("Z21_NearCliffS", -22.0, -24.0, 18.0, -58.0, 28.0, 1.0, mats["cliff"], col, seed=211, ny=70, nz=60, slope_out=7.0)
    lib.add_stratified_cliff("Z21_FarCliffN",  24.0, 28.0, 145.0, -58.0, 58.0, -1.0, mats["cliff"], col, seed=215, ny=90, nz=72, slope_out=9.0)
    lib.add_stratified_cliff("Z21_FarCliffW", -36.0, 38.0, 170.0, -58.0, 54.0, 1.0, mats["cliff"], col, seed=219, ny=90, nz=70, slope_out=9.0)
    # Massive rocky mountain mass grounding the far gatehouse fortress & closing the entire right edge!
    lib.add_mist_mountain("Z21_RightAnchorMtn", 38.0, 62.0, 110.0, 102.0, mats["cliff"], col, seed=221, z_base=-56.0)
    lib.add_mist_mountain("Z21_LeftAnchorMtn", -58.0, 48.0, 125.0, 92.0, mats["cliff"], col, seed=225, z_base=-56.0)
    lib.add_mist_mountain("Z21_MistPeak1", -52.0, 115.0, 165.0, 88.0, mats["cliff_far"], col, seed=223, z_base=-52.0)
    lib.add_mist_mountain("Z21_MistPeak2", -12.0, 185.0, 210.0, 96.0, mats["cliff_far"], col, seed=227, z_base=-54.0)

    # 6. Concept-Matched High Diagonal 3/4 Camera showcasing BOTH Open-Spandrel Arches & Warm-Lit Valley Courtyard Fortress Far Below!
    lib.set_camera(scene, "Cam_Z21", loc=(22.5, -10.5, 11.2), target=(-4.5, 28.0, -4.5), lens=21.5)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z21_跨谷高空烽燧传警双曲石桥_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z21_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
