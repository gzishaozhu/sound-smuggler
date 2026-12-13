# -*- coding: utf-8 -*-
"""
Z07 东崖军械铸铜坊与鼓皮石库 — 电影级 95+ 实景重构版 (Z07_rebuild_film.py)
严格对标 Z07 AI 电影级概念参考图：
1. 宏大天然巨岩洞窟工坊（左后方巨岩洞口直通云雾峡谷，粗犷天然石柱与高拱洞顶）
2. 左侧铸铜区核心奇观：砌石冶铜高炉（炉口烈焰炽白）+ 重木转臂吊车斜吊倾倒炽热橙金铜液的巨型青铜坩埚 + 冒烟沙型铸模 + 成垛青铜锭与铁笼炭火
3. 右侧鼓皮石库区：3 间带铜绿铁栅门的石砌储藏库 + 上层高架成捆柴木原木库 + 2 座巨型重木绷鼓皮拉绳架（绷紧古牛皮大鼓面）+ 6 只成品与半成品空心木鼓身
4. 10 名劳作铸铜工匠、拉鼓皮匠人与玄甲监工（活体尺度 + 冷天光 vs 炽熔铜液极端对比光影！）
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


def add_smelting_furnace_and_crane(mats, col, lcol):
    """左侧核心：圆锥石砌炼铜炉 + 重木吊车 + 倾倒炽金铜液的巨型发光坩埚与铸模！"""
    # Beehive stone smelting furnace at (-9.5, 8.5, 0)
    bm_f = bmesh.new(); segs = 24
    prof = [(0.0, 2.2), (0.35, 2.05), (0.62, 1.55), (0.78, 0.95), (1.0, 0.88)]
    rings = [[bm_f.verts.new((math.cos(j * math.tau / segs) * r, math.sin(j * math.tau / segs) * r, t * 4.8)) for j in range(segs)] for t, r in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs; bm_f.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
    lib.finalize("Z07_Furnace", bm_f, (-9.8, 8.2, 0.0), mats["ashlar"], col, uv=0.6, smooth=True)
    # Glowing furnace mouth facing +X/-Y
    lib.add_box("FurnaceMouth", -8.6, -7.8, 6.2, 7.6, 0.4, 2.1, mats["molten"], col, 0.05)
    lib.add_vol_fire_volume((-8.0, 6.8, 0.6), 0.95, 0.95, 2.4, mats["fire_big"], col)
    ld_f = bpy.data.lights.new("Z07_FurnacePt", type='POINT'); ld_f.energy = 3800.0; ld_f.color = (1.0, 0.34, 0.025); ld_f.shadow_soft_size = 0.65
    lo_f = bpy.data.objects.new(ld_f.name, ld_f); lo_f.location = (-7.4, 6.5, 1.4); lo_f.visible_glossy = False; lcol.objects.link(lo_f)

    # Heavy Timber Jib Crane hoisting the tilted glowing molten bronze crucible!
    bm_c = bmesh.new()
    bmesh.ops.create_cube(bm_c, size=1.0, matrix=Matrix.Translation((-6.5, 10.2, 3.6)) @ Matrix.Diagonal((0.46, 0.46, 7.2, 1.0)))
    # Sloped jib boom reaching toward (-3.8, 6.2, 6.4)
    p0 = Vector((-6.5, 10.2, 5.2)); p1 = Vector((-3.6, 6.0, 6.8))
    seg = p1 - p0; mid = (p0 + p1) * 0.5; q = seg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(bm_c, size=1.0, matrix=Matrix.Translation(mid) @ q @ Matrix.Diagonal((0.36, 0.36, seg.length, 1.0)))
    # Support brace
    p0b = Vector((-6.5, 10.2, 2.8)); p1b = Vector((-4.8, 7.8, 6.0))
    segb = p1b - p0b; midb = (p0b + p1b) * 0.5; qb = segb.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(bm_c, size=1.0, matrix=Matrix.Translation(midb) @ qb @ Matrix.Diagonal((0.26, 0.26, segb.length, 1.0)))
    # Vertical iron chain & yoke holding crucible at (-3.8, 6.2, 3.6)
    bmesh.ops.create_cone(bm_c, cap_ends=True, segments=8, radius1=0.06, radius2=0.06, depth=2.8, matrix=Matrix.Translation((-3.8, 6.2, 5.3)))
    lib.finalize("Z07_TimberCrane", bm_c, (0, 0, 0), mats["timber"], col, uv=0.5)

    # Tilted Giant Crucible pouring blazing molten bronze stream into stone mold!
    bm_cr = bmesh.new()
    bmesh.ops.create_cone(bm_cr, cap_ends=True, segments=20, radius1=0.72, radius2=1.05, depth=1.65)
    lib.finalize("Z07_Crucible", bm_cr, (-4.1, 6.2, 3.5), mats["bronze"], col, smooth=True, rot=(0.0, math.radians(52), math.radians(-20)))
    lib.add_box("CrucibleGlow", -4.0, -3.2, 5.6, 6.6, 3.2, 4.1, mats["molten"], col, 0.12)
    # Pouring glowing liquid molten bronze stream hitting stone mold pit!
    bm_st = bmesh.new()
    bmesh.ops.create_cone(bm_st, cap_ends=True, segments=12, radius1=0.14, radius2=0.22, depth=2.55)
    lib.finalize("Z07_MoltenStream", bm_st, (-3.15, 6.1, 2.2), mats["molten"], col, smooth=True, rot=(0.0, math.radians(8), 0.0))

    # 2 Stone Casting Molds with glowing orange molten troughs + Stacked Bronze Ingots!
    for mx, my in [(-3.1, 6.0), (-6.8, 2.6)]:
        lib.add_box(f"CastMold_{mx}", mx - 1.2, mx + 1.2, my - 1.1, my + 1.1, 0.0, 1.05, mats["monolith"], col, 0.04)
        lib.add_box(f"MoldGlow_{mx}", mx - 0.65, mx + 0.65, my - 0.55, my + 0.55, 0.96, 1.10, mats["molten"], col, 0.02)
    ld_m = bpy.data.lights.new("Z07_MoltenPt", type='POINT'); ld_m.energy = 5800.0; ld_m.color = (1.0, 0.40, 0.035); ld_m.shadow_soft_size = 0.55
    lo_m = bpy.data.objects.new(ld_m.name, ld_m); lo_m.location = (-3.1, 5.6, 2.4); lo_m.visible_glossy = False; lcol.objects.link(lo_m)

    # Stacked pyramids of cast bronze ingots on wooden pallets!
    bm_in = bmesh.new()
    for px, py in [(-5.4, -0.6), (-1.4, 3.4)]:
        for layer, n in [(0, 4), (1, 3), (2, 2)]:
            for k in range(n):
                ix = px + (k - (n - 1) * 0.5) * 0.44
                bmesh.ops.create_cube(bm_in, size=1.0, matrix=Matrix.Translation((ix, py, 0.14 + layer * 0.18)) @ Matrix.Diagonal((0.36, 1.05, 0.16, 1.0)))
    lib.finalize("Z07_BronzeIngots", bm_in, (0, 0, 0), mats["bronze_gold"], col)


def add_drum_stretching_rack(cx, cy, z0, rot_z, mats, col):
    """参考图右侧核心：重木绷鼓皮四柱大架 + 拉绳绷紧的 2.8m 古牛皮大鼓面！"""
    bm_f = bmesh.new()
    for sx in (-1.75, 1.75):
        bmesh.ops.create_cube(bm_f, size=1.0, matrix=Matrix.Translation((sx, 0, 2.0)) @ Matrix.Diagonal((0.24, 0.24, 4.0, 1.0)))
        bmesh.ops.create_cube(bm_f, size=1.0, matrix=Matrix.Translation((sx, 0, 0.14)) @ Matrix.Diagonal((0.32, 1.4, 0.26, 1.0)))
    bmesh.ops.create_cube(bm_f, size=1.0, matrix=Matrix.Translation((0, 0, 3.8)) @ Matrix.Diagonal((4.0, 0.26, 0.26, 1.0)))
    bmesh.ops.create_cube(bm_f, size=1.0, matrix=Matrix.Translation((0, 0, 0.35)) @ Matrix.Diagonal((3.7, 0.22, 0.22, 1.0)))
    lib.finalize("Z07_StretchRack", bm_f, (cx, cy, z0), mats["timber"], col, uv=0.6, rot=(0, 0, rot_z))
    # Huge stretched oxhide drumhead & barrel held inside the timber frame!
    lib.add_qin_war_drum(cx, cy, z0 + 0.15, 1.28, mats, col, rot_z=rot_z)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.22)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(40, 26, 38), sun_energy=2.1,
                                 mist_center=(-26, 62, 8), mist_size=(140, 140, 68), mist_density=0.0028, mist_y_fade=True)
    mats = lib.make_standard_palette()

    # 1. Vast Wet Flagstone Foundry Cavern Floor + Overhead Natural Craggy Cave Roof & Huge Cavern Pillars!
    lib.add_flagstones(-14.0, 15.0, -10.0, 22.0, 0.0, mats["road_wet"], mats["mortar"], col, tile_w=1.45, tile_h=1.35, seed=707)
    lib.add_box("CaveCeiling", -15.0, 16.5, -10.0, 24.0, 9.2, 16.5, mats["cave_rock"], col, 0.20)
    # Massive natural rock cave columns framing left canyon opening & cavern depth!
    for px, py, pw in [(-11.8, -2.5, 3.2), (-2.2, 11.2, 3.0), (12.8, 12.0, 3.6)]:
        lib.add_box(f"CaveCol_{px}", px - pw * 0.5, px + pw * 0.5, py - pw * 0.5, py + pw * 0.5, 0.0, 9.8, mats["cave_rock"], col, 0.22)

    # 2. Right Cavern Wall: 3 Stone Drum-Hide Storage Vaults with Oxidized Bronze Grate Doors & Overhead Timber Log Lofts!
    lib.add_box("VaultWallBack", 10.6, 15.5, -8.0, 22.0, 0.0, 9.6, mats["ashlar"], col, 0.08)
    for vy in (0.5, 7.5, 14.5):
        lib.add_box(f"VaultFrame_{vy}", 10.2, 11.2, vy - 1.9, vy + 1.9, 0.0, 4.4, mats["verdigris"], col, 0.04)
        lib.add_box(f"VaultVoid_{vy}", 10.4, 11.8, vy - 1.45, vy + 1.45, 0.0, 3.8, mats["dark_void"], col, 0.0)
        # Bronze grate bars inside vault doorway
        bm_g = bmesh.new()
        for k in range(6):
            bmesh.ops.create_cube(bm_g, size=1.0, matrix=Matrix.Translation((10.5, vy - 1.2 + k * 0.48, 1.9)) @ Matrix.Diagonal((0.08, 0.08, 3.7, 1.0)))
        lib.finalize(f"Z07_VaultGrate_{vy}", bm_g, (0, 0, 0), mats["verdigris"], col)
        # Overhead stacked seasoned timber log loft above vault (z = 4.8..7.2)!
        bm_lg = bmesh.new()
        for row in range(5):
            for col_i in range(7):
                bmesh.ops.create_cone(bm_lg, cap_ends=True, segments=8, radius1=0.14, radius2=0.14, depth=2.6,
                                      matrix=Matrix.Translation((10.2, vy - 1.5 + col_i * 0.46, 5.0 + row * 0.30)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
        lib.finalize(f"Z07_LogLoft_{vy}", bm_lg, (0, 0, 0), mats["timber"], col, smooth=True)

    # 3. Left Foundry Zone: Stone Smelting Furnace + Timber Jib Crane + Pouring Molten Crucible + Ingot Stacks!
    add_smelting_furnace_and_crane(mats, col, lcol)

    # 4. Right Drum-Making Workshop Zone: 2 Huge Stretched Drum Racks + 5 Assembled/Hollow War Drum Barrels!
    add_drum_stretching_rack(7.8, 2.2, 0.0, math.radians(-68), mats, col)
    add_drum_stretching_rack(0.8, 14.5, 0.0, math.radians(-10), mats, col)
    for dx, dy, dr, rz in [(3.2, -1.8, 0.92, 0.4), (5.0, -3.5, 0.95, 0.6), (4.8, 8.8, 0.85, 0.1), (7.6, 8.8, 0.85, 0.1), (0.8, -5.2, 0.78, 0.0)]:
        lib.add_qin_war_drum(dx, dy, 0.0, dr, mats, col, rot_z=rz)

    # 5. 9 Craftsmen & Armored Qin Overseer + Small Iron Workshop Braziers!
    for gx, gy, pose, rz in [
        (-7.8, 3.2, "stand", 0.6), (-5.2, 3.0, "stand", -0.8), (-2.2, 7.0, "stand", -1.2),
        (0.2, 5.2, "halberd", -0.3),  # Armored Qin overseer!
        (6.4, 2.0, "drummer", 1.5), (4.2, -1.2, "stand", -0.6), (6.0, -2.8, "stand", -1.2), (3.8, 7.6, "stand", 0.2),
    ]:
        lib.add_qin_guard(gx, gy, 0.0, mats, col, pose=pose, rot_z=rz)
    lib.add_wall_torch(-2.6, 9.6, 3.2, mats, col, lcol, energy=1200.0)
    lib.add_ding_brazier(-3.6, 0.5, 0.0, mats, col, lcol, scale=0.58, energy=2200.0, plinth=False)

    # 6. Dramatic Misty Exterior Canyon Cliffs closing the cavern archway cleanly (ZERO blank white sky gap!)
    lib.add_stratified_cliff("Z07_OutCliffW", -26.0, 12.0, 96.0, -16.0, 56.0, 1.0, mats["cliff"], col, seed=709, ny=70, nz=50, slope_out=7.0)
    lib.add_mist_mountain("Z07_OutPeak", 2.0, 78.0, 98.0, 56.0, mats["cliff_far"], col, seed=719, z_base=-14.0)
    lib.add_mist_mountain("Z07_OutPeakL", -24.0, 92.0, 88.0, 54.0, mats["cliff_far"], col, seed=727, z_base=-14.0)

    # 7. Dramatic Wide Workshop Camera showing Molten Foundry Left & Drum Workshop Right!
    lib.set_camera(scene, "Cam_Z07", loc=(0.5, -9.8, 3.35), target=(0.8, 8.5, 2.65), lens=20.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z07_东崖军械铸铜坊与鼓皮石库_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z07_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
