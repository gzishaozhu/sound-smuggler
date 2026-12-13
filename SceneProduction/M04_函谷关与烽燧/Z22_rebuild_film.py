# -*- coding: utf-8 -*-
"""
Z22 东脊狼烟柴草囤台与校旗坪 — 电影级 95+ 实景重构版 (Z22_rebuild_film.py)
严格对标 Z22 AI 电影级概念参考图：
1. 前景与中景：沿东山悬崖绝脊筑起的阶梯式巨石囤台与校旗坪（粗石垛口、湿润反光青石板地、逐级登高的双段石阶）
2. 校旗坪核心叙事道具：
   - 左侧木案与地面堆满捆扎齐整的『狼烟枯枝柴草捆』+ 搬运柴草的秦卒
   - 右侧两排长型重木『校旗架』整齐插立 10 面黑底红边秦字令旗 + 校旗士卒
   - 三足铁火盆、粮草木箱与粗麻绳卷
3. 右上方远景制高点奇观：巍峨耸立在峻峭岩峰上的多角墩巨石主烽燧堡，堡顶 3 座炽燃大火盆滚滚浓黑狼烟冲天而起，直插阴云风暴苍穹！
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


def add_brushwood_stack(cx, cy, z0, mats, col, on_table=True, seed=22):
    """狼烟燃料柴草捆堆（木架平台 + 密密麻麻捆扎枯枝束）"""
    zb = z0
    if on_table:
        lib.add_box(f"WoodTbl_{cx}_{cy}", cx - 1.35, cx + 1.35, cy - 0.85, cy + 0.85, z0 + 0.68, z0 + 0.80, mats["planks"], col, 0.02)
        for lx in (-1.15, 1.15):
            for ly in (-0.68, 0.68):
                lib.add_box(f"TblLeg_{cx}_{lx}_{ly}", cx + lx - 0.08, cx + lx + 0.08, cy + ly - 0.08, cy + ly + 0.08, z0, z0 + 0.68, mats["timber"], col, 0.01)
        zb = z0 + 0.80
    rng = random.Random(seed)
    bm = bmesh.new()
    # 3 stacked layers of tied cylindrical brushwood bundles!
    for layer in range(3):
        n_b = 5 - layer
        for i in range(n_b):
            bx = -0.95 + layer * 0.24 + i * 0.44
            bz = layer * 0.26 + 0.16
            bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.16, radius2=0.15, depth=1.55,
                                  matrix=Matrix.Translation((bx, rng.uniform(-0.08, 0.08), bz)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X') @ Matrix.Rotation(rng.uniform(-0.08, 0.08), 4, 'Z'))
            # Individual protruding sticks around bundle ends for organic silhouette
            for _ in range(5):
                bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.024, radius2=0.015, depth=1.75,
                                      matrix=Matrix.Translation((bx + rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), bz + rng.uniform(-0.10, 0.10))) @ Matrix.Rotation(math.pi * 0.5 + rng.uniform(-0.1, 0.1), 4, 'X') @ Matrix.Rotation(rng.uniform(-0.12, 0.12), 4, 'Z'))
    lib.finalize("Z22_BrushwoodStack", bm, (cx, cy, zb), mats["straw"], col, uv=0.8)


def add_signal_flag_rack(cx, cy, z0, mats, col, n_flags=5, rot_z=0.0):
    """参考图校旗坪标志性木质校旗架（齐整插立一排玄黑红边秦字令旗！）"""
    length = n_flags * 0.72 + 0.6
    bm_r = bmesh.new()
    for sx in (-length * 0.45, length * 0.45):
        bmesh.ops.create_cube(bm_r, size=1.0, matrix=Matrix.Translation((sx, 0, 0.72)) @ Matrix.Diagonal((0.14, 0.14, 1.44, 1.0)))
        bmesh.ops.create_cube(bm_r, size=1.0, matrix=Matrix.Translation((sx, 0, 0.08)) @ Matrix.Diagonal((0.16, 1.15, 0.16, 1.0)))
    bmesh.ops.create_cube(bm_r, size=1.0, matrix=Matrix.Translation((0, 0, 1.18)) @ Matrix.Diagonal((length, 0.12, 0.14, 1.0)))
    bmesh.ops.create_cube(bm_r, size=1.0, matrix=Matrix.Translation((0, 0, 0.42)) @ Matrix.Diagonal((length, 0.12, 0.14, 1.0)))
    lib.finalize("Z22_FlagRack", bm_r, (cx, cy, z0), mats["timber"], col, uv=0.6, rot=(0, 0, rot_z))

    # Row of 5 upright spear-tipped Qin signal flags slotted neatly into the rack!
    for i in range(n_flags):
        fx = -length * 0.40 + (i + 0.5) * (length * 0.80 / n_flags)
        p = Vector((cx, cy, z0)) + Matrix.Rotation(rot_z, 4, 'Z').to_3x3() @ Vector((fx, 0, 0))
        bm_p = bmesh.new()
        bmesh.ops.create_cone(bm_p, cap_ends=True, segments=6, radius1=0.032, radius2=0.022, depth=3.85, matrix=Matrix.Translation((0, 0, 1.92)))
        lib.finalize(f"Z22_RackPole_{i}", bm_p, p, mats["timber"], col, smooth=True, rot=(0, 0, rot_z))
        bm_f = bmesh.new(); bmesh.ops.create_grid(bm_f, x_segments=8, y_segments=6, size=1.0)
        uv = bm_f.loops.layers.uv.verify()
        for f in bm_f.faces:
            for lp in f.loops:
                lp[uv].uv = (lp.vert.co.x + 0.5, lp.vert.co.y + 0.5)
        for v in bm_f.verts:
            u = v.co.x + 0.5; vv = v.co.y
            v.co.x = u * 1.45; v.co.z = 2.95 + vv * 0.96 - 0.08 * u * u; v.co.y = math.sin(u * 5.0 + i) * 0.08 * u
        lib.finalize(f"Z22_RackFlag_{i}", bm_f, p, mats["banner"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(40, -20, -28), sun_energy=2.35,
                                 mist_center=(-12, 58, -12), mist_size=(260, 260, 115), mist_density=0.0075, mist_y_fade=False)
    mats = lib.make_standard_palette()

    # 1. Foreground Staging Terrace ("囤台与校旗坪": x=-7.5..+7.5, y=-8..+14, z=0) + Stepped Stone Ascent!
    lib.add_box("StageBase", -8.0, 8.0, -8.5, 14.5, -28.0, 0.0, mats["ashlar"], col, 0.08)
    lib.add_flagstones(-7.4, 7.4, -8.0, 14.0, 0.0, mats["road_wet"], mats["mortar"], col, tile_w=1.22, tile_h=1.18, seed=220)
    # Left & Right crenellated battlements enclosing the ridge staging terrace
    bm_p = bmesh.new()
    for sx in (-7.45, 7.45):
        bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Translation((sx, 3.0, 0.52)) @ Matrix.Diagonal((0.76, 22.0, 1.04, 1.0)))
        for ym in range(-7, 14, 2):
            bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Translation((sx, float(ym), 1.38)) @ Matrix.Diagonal((0.76, 1.05, 0.72, 1.0)))
    bmesh.ops.bevel(bm_p, geom=bm_p.edges[:], offset=0.025, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Z22_StageParapet", bm_p, (0, 0, 0), mats["monolith"], col, uv=0.95)

    # Mid-Platform (z = 2.6m) & Climbing Stone Stairs leading up to the Grand Summit Fortress!
    lib.add_box("MidTerrace", -10.5, 6.5, 16.5, 27.0, -26.0, 2.6, mats["ashlar"], col, 0.08)
    lib.add_parapet_ring("MidTerracePar", -10.5, 6.5, 16.5, 27.0, 2.6, mats["monolith"], col, merlon_step=1.95)
    bm_st = bmesh.new()
    for s in range(10):
        t = s / 10.0; zh = t * 2.6
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((-2.2, 12.2 + t * 4.4, zh * 0.5)) @ Matrix.Diagonal((5.2, 0.52, max(0.25, zh), 1.0)))
    # Upper switchback stone stairway climbing right-upward from MidTerrace (z=2.6) to Upper Fortress Gate (z=10.5)!
    for s in range(22):
        t = s / 22.0; zh = 2.6 + t * 7.8
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((1.5 + t * 11.5, 26.0 + t * 15.0, (2.2 + zh) * 0.5)) @ Matrix.Diagonal((4.2, 0.78, zh - 2.2, 1.0)))
    lib.finalize("Z22_AscentStairs", bm_st, (0, 0, 0), mats["monolith_light"], col, uv=0.9)

    # 2. UPPER-RIGHT SPECTACLE: Monolithic Summit Stone Beacon Fortress perched on Craggy Peak with 3 Roaring Smoking Beacons!
    fx, fy, fz = 16.0, 48.0, 10.5
    # Sharp jagged rocky cliff peak supporting the summit fortress (ZERO smooth green cone!)
    bm_pk = bmesh.new(); nx, ny = 64, 64; pg = []
    for iy in range(ny + 1):
        ty = iy / ny; y = 16.0 + ty * 74.0; row = []
        for ix in range(nx + 1):
            tx = ix / nx; x = -18.0 + tx * 84.0
            d = math.hypot((x - fx) * 0.80, (y - fy) * 0.88)
            crag1 = 3.6 * (1.0 - abs(math.sin(x * 0.24 + y * 0.22)))
            crag2 = 1.8 * (1.0 - abs(math.sin(x * 0.52 - y * 0.44)))
            z = fz + 0.5 - max(0.0, d - 11.5) * 1.05 + crag1 + crag2
            row.append(bm_pk.verts.new((x, y, z)))
        pg.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm_pk.faces.new((pg[iy][ix], pg[iy][ix + 1], pg[iy + 1][ix + 1], pg[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_pk, faces=bm_pk.faces)
    lib.finalize("Z22_SummitPeakRock", bm_pk, (0, 0, 0), mats["cliff"], col, uv=0.16, smooth=True)
    for px, py, pz, psc in [(28.0, 34.0, 2.0, 1.8), (34.0, 42.0, -2.0, 2.0), (-12.0, 32.0, -4.0, 1.8)]:
        lib.add_cliff_pine(px, py, pz, psc, mats, col, seed=int(abs(px) * 7))

    # Main Monolithic Multi-Bastion Stone Summit Fortress deeply rooted into rocky crag (ZERO overhang!)
    lib.add_box("FortMain", fx - 12.5, fx + 12.5, fy - 8.5, fy + 9.5, fz - 16.0, fz + 12.2, mats["ashlar"], col, 0.08)
    lib.add_parapet_ring("FortMainPar", fx - 12.5, fx + 12.5, fy - 8.5, fy + 9.5, fz + 12.2, mats["monolith"], col, merlon_step=2.0)
    # 3 Projecting Fortress Bastion Towers crowned with 3 roaring DARK charcoal wolf-smoke beacons!
    mats_sm = lib.make_volumetric_smoke_plume("Z22_SummitWolfSmoke", density=2.6, color=(0.030, 0.036, 0.044))
    for nd in mats_sm.node_tree.nodes:
        if nd.type == 'MAP_RANGE':
            if abs(nd.inputs["To Min"].default_value - 2.8) < 0.2:
                nd.inputs["To Min"].default_value = 0.22
            if abs(nd.inputs["To Max"].default_value - 0.96) < 0.05:
                nd.inputs["To Max"].default_value = 0.66
    for bx, by, bh, sc in [(fx - 10.2, fy - 7.0, 14.0, 1.7), (fx + 0.5, fy - 8.2, 15.8, 2.2), (fx + 11.2, fy - 4.5, 14.0, 1.7)]:
        lib.add_box(f"FortTower_{bx}", bx - 3.6, bx + 3.6, by - 3.6, by + 3.6, fz - 14.0, fz + bh, mats["ashlar"], col, 0.08)
        lib.add_parapet_ring(f"FortTowerPar_{bx}", bx - 3.6, bx + 3.6, by - 3.6, by + 3.6, fz + bh, mats["monolith"], col, merlon_step=1.8)
        lib.add_ding_brazier(bx, by, fz + bh + 0.2, mats, col, lcol, scale=sc, energy=4800.0, sparks=True, fire_key="fire", plinth=False)
        bm_s = bmesh.new(); bmesh.ops.create_cube(bm_s, size=2.0)
        for v in bm_s.verts: v.co.z = (v.co.z + 1.0) * 0.5
        ms = bpy.data.meshes.new(f"Z22_Smoke_{lib.next_idx()}"); bm_s.to_mesh(ms); bm_s.free()
        os_o = bpy.data.objects.new(ms.name, ms); os_o.location = (bx + 0.5, by, fz + bh + 3.0); os_o.scale = (6.2, 6.2, 24.0)
        os_o.rotation_euler = (0.0, math.radians(42), 0.0); os_o.data.materials.append(mats_sm); col.objects.link(os_o)
    # Gate doorway + warm gate braziers on summit fortress front
    lib.add_box("FortGateVoid", fx - 2.2, fx + 2.2, fy - 9.0, fy - 8.0, fz, fz + 4.4, mats["dark_void"], col, 0.0)
    lib.add_ding_brazier(fx - 3.5, fy - 10.5, fz, mats, col, lcol, scale=0.85, energy=3200.0, plinth=False)
    lib.add_ding_brazier(fx + 3.5, fy - 10.5, fz, mats, col, lcol, scale=0.85, energy=3200.0, plinth=False)

    # 3. FOREGROUND STORYTELLING PROPS: Wolf-Dung Brushwood Stacks + Twin Signal-Flag Racks + Braziers + Crates + 9 Soldiers!
    add_brushwood_stack(-3.8, -0.5, 0.0, mats, col, on_table=True, seed=221)
    add_brushwood_stack(-4.4, 5.2, 0.0, mats, col, on_table=True, seed=222)
    add_brushwood_stack(-2.2, 10.2, 0.0, mats, col, on_table=False, seed=223)

    add_signal_flag_rack(3.8, 3.2, 0.0, mats, col, n_flags=5, rot_z=math.radians(82))
    add_signal_flag_rack(2.8, 9.2, 0.0, mats, col, n_flags=5, rot_z=math.radians(82))

    # Braziers + supply crates + standing banners along upper walls
    for bx, by, bz in [(4.2, -2.5, 0.0), (0.8, 8.2, 0.0), (-5.8, 12.2, 0.0), (-2.0, 21.5, 2.6)]:
        lib.add_ding_brazier(bx, by, bz, mats, col, lcol, scale=0.68, energy=2100.0, sparks=True, plinth=False)
    for crx, cry in [(-2.2, -5.2), (5.8, -3.5), (1.8, 5.8)]:
        lib.add_box(f"FuelCrate_{crx}", crx - 0.62, crx + 0.62, cry - 0.48, cry + 0.48, 0.0, 0.88, mats["planks"], col, 0.02)

    for fx_b, fy_b, fz_b in [(-8.8, 18.0, 3.2), (-5.5, 22.0, 3.2), (1.2, 23.0, 3.2), (5.2, 22.0, 3.2)]:
        lib.add_qin_banner(fx_b, fy_b, fz_b, 5.8, mats, col, dir_sign=1.0, tilt_x=0.06, mat_key="banner")

    for gx, gy, gz, pose, rz in [
        (-1.4, -1.8, 0.0, "stand", -35), (-3.6, 3.6, 0.0, "stand", -40), (-4.8, 6.8, 0.0, "stand", 18),
        (2.4, 2.5, 0.0, "stand", 78), (5.8, -4.8, 0.0, "halberd", -12), (6.5, -3.8, 0.0, "halberd", -20),
        (-3.2, 16.5, 2.6, "halberd", 10), (-6.8, 19.5, 2.6, "halberd", -15), (4.5, 29.0, 5.4, "halberd", 15),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose=pose, rot_z=math.radians(rz))

    # 4. Left & Far Misty Mountain Gorge Backdrop!
    lib.add_stratified_cliff("Z22_LeftAbyss", -16.0, -20.0, 95.0, -56.0, 4.0, 1.0, mats["cliff"], col, seed=225, ny=80, nz=60, slope_out=9.0)
    lib.add_mist_mountain("Z22_FarLeftPeak", -48.0, 95.0, 125.0, 78.0, mats["cliff_far"], col, seed=227, z_base=-48.0)
    lib.add_mist_mountain("Z22_FarCenterPeak", -14.0, 160.0, 165.0, 88.0, mats["cliff_far"], col, seed=233, z_base=-48.0)
    lib.add_mist_mountain("Z22_FarRightPeak", 62.0, 145.0, 155.0, 84.0, mats["cliff_far"], col, seed=239, z_base=-46.0)

    # 5. Concept-Matched Elevated 3/4 Ridge Camera looking across Fuel Stacks & Flag Racks toward Summit Beacon Fortress!
    lib.set_camera(scene, "Cam_Z22", loc=(4.2, -10.8, 6.2), target=(4.8, 32.0, 9.8), lens=23.5)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z22_东脊狼烟柴草囤台与校旗坪_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z22_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
