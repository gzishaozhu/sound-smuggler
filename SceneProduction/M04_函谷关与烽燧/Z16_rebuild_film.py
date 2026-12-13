# -*- coding: utf-8 -*-
"""
Z16 瓮城下窃听地窖与百人藏兵暗窟 — 电影级 95+ 实景重构版 (Z16_rebuild_film.py)
严格对标 Z16 AI 电影级概念参考图：
1. 瓮城地底低矮厚重的巨石柱网与半圆券拱暗窟（粗凿分段方柱 + 纵横放射楔石拱券 + 湿润反光青石板地）
2. 顶部 4 口方形铁箅子（格栅天井）：刺破地窖浓尘雾气的 4 束锐利冷蓝天光丁达尔体积光柱，地面落满清晰的格栅光影！
3. 前景核心叙事：两名伏地倾听的秦甲伏兵 + 地上大型青铜/绿釉陶质『听瓮』，周围满布蹲伏待命的百人伏兵、戈戟、强弩、长木盾与散落稻草
4. 两侧石壁温暖摇曳的墙炬壁火，与顶棚冷蓝天井光柱形成极致的电影冷暖明暗张力！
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


def add_ceiling_grate_skylight(cx, cy, z_ceil, w, mats, col, lcol, spot_energy=18000.0, tilt_x=0.12, tilt_y=0.10):
    """瓮城地窖顶棚铁箅子格栅采光井 + 穿透雾气的锐利冷蓝丁达尔光束！"""
    hw = w * 0.5
    # Recessed stone coffer border around the grate
    for sx in (-hw - 0.25, hw + 0.25):
        lib.add_box(f"GrateRimX_{cx}_{sx}", cx + sx - 0.25, cx + sx + 0.25, cy - hw - 0.5, cy + hw + 0.5, z_ceil - 0.28, z_ceil + 1.2, mats["monolith"], col, 0.03)
    for sy in (-hw - 0.25, hw + 0.25):
        lib.add_box(f"GrateRimY_{cy}_{sy}", cx - hw, cx + hw, cy + sy - 0.25, cy + sy + 0.25, z_ceil - 0.28, z_ceil + 1.2, mats["monolith"], col, 0.03)
    # Cross-hatched heavy iron grate bars (9x9 grid casting authentic crisscross skylight shadows!)
    bm_g = bmesh.new()
    n_bars = 8
    for i in range(n_bars + 1):
        t = -hw + w * (i / n_bars)
        bmesh.ops.create_cube(bm_g, size=1.0, matrix=Matrix.Translation((t, 0, 0)) @ Matrix.Diagonal((0.065, w + 0.08, 0.12, 1.0)))
        bmesh.ops.create_cube(bm_g, size=1.0, matrix=Matrix.Translation((0, t, 0)) @ Matrix.Diagonal((w + 0.08, 0.065, 0.12, 1.0)))
    lib.finalize("Z16_IronGrate", bm_g, (cx, cy, z_ceil + 0.08), mats["iron"], col, uv=1.0)

    # Glowing overcast sky plate above the recessed shaft so looking up at the grate shows bright cool sky!
    m_sky = bpy.data.materials.new(f"Z16_GrateSky_{lib.next_idx()}"); m_sky.use_nodes = True
    nt = m_sky.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.72, 0.86, 1.0, 1.0); em.inputs["Strength"].default_value = 9.5
    nt.links.new(em.outputs["Emission"], o.inputs["Surface"])
    lib.add_box(f"GrateSky_{cx}_{cy}", cx - hw - 0.1, cx + hw + 0.1, cy - hw - 0.1, cy + hw + 0.1, z_ceil + 1.15, z_ceil + 1.25, m_sky, col, 0.0)

    # Powerful directional SPOT light firing down through the iron grate to carve crisp volumetric god-rays!
    ld = bpy.data.lights.new(f"Z16_GrateGodRay_{lib.next_idx()}", type='SPOT')
    ld.energy = spot_energy; ld.color = (0.68, 0.84, 1.0)
    ld.spot_size = math.radians(52.0); ld.spot_blend = 0.45; ld.shadow_soft_size = 0.25
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (cx, cy, z_ceil + 0.95)
    lo.rotation_euler = (tilt_x, tilt_y, 0.0)
    lcol.objects.link(lo)


def add_crouched_ambush_soldier(x, y, z, mats, col, rot_z=0.0, with_crossbow=False, with_halberd=False):
    """写实蹲伏待命或俯身窃听的秦甲伏兵（分层扎甲 + 玄黑布披风 + 自然发髻，彻底告别球肩铁人！）"""
    bm_a = bmesh.new(); bm_c = bmesh.new(); bm_s = bmesh.new()
    for sx in (-0.17, 0.17):
        bmesh.ops.create_cone(bm_c, cap_ends=True, segments=10, radius1=0.082, radius2=0.10, depth=0.52, matrix=Matrix.Translation((sx, -0.09, 0.24)) @ Matrix.Rotation(math.radians(30), 4, 'X'))
    # Sculpted hunched lamellar torso + flowing back cape
    bmesh.ops.create_cone(bm_a, cap_ends=True, segments=14, radius1=0.22, radius2=0.24, depth=0.48, matrix=Matrix.Translation((0, 0.02, 0.72)) @ Matrix.Rotation(math.radians(-18), 4, 'X') @ Matrix.Diagonal((1.05, 0.72, 1.0, 1.0)))
    bmesh.ops.create_cube(bm_c, size=1.0, matrix=Matrix.Translation((0, 0.16, 0.56)) @ Matrix.Rotation(math.radians(16), 4, 'X') @ Matrix.Diagonal((0.46, 0.08, 0.76, 1.0)))
    for sx in (-1, 1):
        bmesh.ops.create_cube(bm_a, size=1.0, matrix=Matrix.Translation((sx * 0.24, -0.02, 0.90)) @ Matrix.Rotation(sx * -0.35, 4, 'Y') @ Matrix.Diagonal((0.14, 0.20, 0.09, 1.0)))
        bmesh.ops.create_cone(bm_c, cap_ends=True, segments=8, radius1=0.052, radius2=0.064, depth=0.44, matrix=Matrix.Translation((sx * 0.25, -0.18, 0.68)) @ Matrix.Rotation(math.radians(52), 4, 'X'))
    # Shaded natural head + dark Qin hair topknot bun
    bmesh.ops.create_uvsphere(bm_s, u_segments=12, v_segments=8, radius=0.105, matrix=Matrix.Translation((0, -0.07, 1.10)) @ Matrix.Diagonal((0.88, 1.02, 1.12, 1.0)))
    bmesh.ops.create_uvsphere(bm_a, u_segments=10, v_segments=7, radius=0.11, matrix=Matrix.Translation((0, -0.05, 1.16)) @ Matrix.Diagonal((0.92, 1.04, 0.76, 1.0)))
    bmesh.ops.create_cone(bm_a, cap_ends=True, segments=8, radius1=0.045, radius2=0.035, depth=0.085, matrix=Matrix.Translation((0.02, -0.03, 1.24)))
    lib.finalize("Z16_AmbushArmor", bm_a, (x, y, z), mats["guard_armor"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)
    lib.finalize("Z16_AmbushCape", bm_c, (x, y, z), mats["guard_cape"], col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)
    lib.finalize("Z16_AmbushHead", bm_s, (x, y, z), mats.get("skin_matte", mats["guard_armor"]), col, smooth=True, rot=(0, 0, rot_z), auto_uv=False)

    if with_crossbow:
        bm_cb = bmesh.new()
        bmesh.ops.create_cube(bm_cb, size=1.0, matrix=Matrix.Translation((0, -0.45, 0.65)) @ Matrix.Diagonal((0.08, 0.78, 0.08, 1.0)))
        bmesh.ops.create_cube(bm_cb, size=1.0, matrix=Matrix.Translation((0, -0.78, 0.65)) @ Matrix.Diagonal((0.92, 0.06, 0.05, 1.0)))
        lib.finalize("Z16_Crossbow", bm_cb, (x, y, z), mats["timber"], col, rot=(0, 0, rot_z))
    if with_halberd:
        bm_h = bmesh.new()
        bmesh.ops.create_cone(bm_h, cap_ends=True, segments=6, radius1=0.022, radius2=0.018, depth=2.9, matrix=Matrix.Translation((0.36, -0.12, 1.45)))
        lib.finalize("Z16_Halberd", bm_h, (x, y, z), mats["timber"], col, smooth=True, rot=(0, 0, rot_z))


def add_listening_jar(x, y, z, mat, col, scale=1.0):
    """秦代军事地下窃听重器——『听瓮』（大腹收口青铜/绿釉陶瓮）"""
    bm = bmesh.new(); segs = 24
    prof = [(0.0, 0.24), (0.18, 0.36), (0.48, 0.44), (0.76, 0.38), (0.90, 0.22), (1.0, 0.26)]
    rings = [[bm.verts.new((math.cos(j * math.tau / segs) * r * scale, math.sin(j * math.tau / segs) * r * scale, t * 0.88 * scale)) for j in range(segs)] for t, r in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs; bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize("Z16_ListeningJar", bm, (x, y, z), mat, col, uv=0.8, smooth=True)


def add_low_arch_rib(p1, p2, spring_z, rise, width, mat, col):
    """连接两根石柱的厚重楔石低圆拱券肋"""
    v1 = Vector((p1[0], p1[1], 0)); v2 = Vector((p2[0], p2[1], 0))
    span = (v2 - v1).length; mid = (v1 + v2) * 0.5
    ang_z = math.atan2(v2.y - v1.y, v2.x - v1.x)
    bm = bmesh.new(); n_v = 13
    for i in range(n_v):
        t0, t1 = i / n_v, (i + 1) / n_v
        x0 = -span * 0.5 + span * t0; x1 = -span * 0.5 + span * t1
        z0 = spring_z + math.sin(math.pi * t0) * rise; z1 = spring_z + math.sin(math.pi * t1) * rise
        xm, zm = (x0 + x1) * 0.5, (z0 + z1) * 0.5
        seg_l = math.hypot(x1 - x0, z1 - z0); tilt = math.atan2(z1 - z0, x1 - x0)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((xm, 0, zm + 0.36)) @ Matrix.Rotation(-tilt, 4, 'Y') @ Matrix.Diagonal((seg_l + 0.04, width, 0.72, 1.0)))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.02, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Z16_VaultArchRib", bm, (mid.x, mid.y, 0.0), mat, col, uv=0.8, rot=(0, 0, ang_z))


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.22)
    lib.setup_interior_atmosphere(scene, bg_col=(0.010, 0.018, 0.026), bg_str=0.18,
                                  haze_center=(0, 14, 2.8), haze_size=(34, 44, 9.0), haze_density=0.022)
    mats = lib.make_standard_palette()

    # 1. Wet Flagstone Floor + Thick Stone Perimeter Walls + Heavy Vaulted Ceiling with 4 Grated Skylight Openings!
    lib.add_flagstones(-14.5, 14.5, -4.0, 34.0, 0.0, mats["cobble_wet"], mats["mortar"], col, tile_w=1.18, tile_h=1.12, seed=160)
    lib.add_box("WallW", -14.8, -13.6, -4.0, 34.0, -0.5, 6.0, mats["ashlar"], col, 0.05)
    lib.add_box("WallE", 13.6, 14.8, -4.0, 34.0, -0.5, 6.0, mats["ashlar"], col, 0.05)
    lib.add_box("WallN", -14.8, 14.8, 32.8, 34.2, -0.5, 6.0, mats["ashlar"], col, 0.05)
    lib.add_box("WallS", -14.8, 14.8, -5.0, -3.8, -0.5, 6.0, mats["ashlar"], col, 0.05)
    # Recessed wooden ambush exit door in far right back wall
    lib.add_box("BackDoor", 7.8, 10.6, 32.5, 33.1, 0.0, 3.0, mats["timber"], col, 0.03)

    # Ceiling slabs partitioned cleanly around the 4 open square skylight shafts:
    # Grate 1: (0.0, 4.8), Grate 2: (-6.5, 12.0), Grate 3: (6.5, 12.8), Grate 4: (6.8, 22.0)
    z_ceil = 4.95
    # Build ceiling with 4 cutouts via grid cells (every cell not inside a 2.6m grate hole gets a stone slab!)
    grates = [(0.2, 4.8, 2.8, 22000.0, 0.08, -0.05), (-6.6, 12.2, 2.5, 16500.0, 0.14, 0.10),
              (6.6, 12.6, 2.5, 17500.0, 0.12, -0.10), (6.6, 22.2, 2.4, 15000.0, 0.14, -0.08)]
    bm_c = bmesh.new()
    nx, ny = 24, 30
    for ix in range(nx):
        x1 = -14.0 + 28.0 * (ix / nx); x2 = -14.0 + 28.0 * ((ix + 1) / nx); xm = (x1 + x2) * 0.5
        for iy in range(ny):
            y1 = -4.0 + 37.5 * (iy / ny); y2 = -4.0 + 37.5 * ((iy + 1) / ny); ym = (y1 + y2) * 0.5
            in_hole = any(abs(xm - gx) < gw * 0.5 and abs(ym - gy) < gw * 0.5 for gx, gy, gw, *_ in grates)
            if not in_hole:
                bmesh.ops.create_cube(bm_c, size=1.0, matrix=Matrix.Translation((xm, ym, z_ceil + 0.35)) @ Matrix.Diagonal((x2 - x1 + 0.02, y2 - y1 + 0.02, 0.72, 1.0)))
    lib.finalize("Z16_VaultCeiling", bm_c, (0, 0, 0), mats["ashlar"], col, uv=0.8)

    for gx, gy, gw, en, tx, ty in grates:
        add_ceiling_grate_skylight(gx, gy, z_ceil, gw, mats, col, lcol, spot_energy=en, tilt_x=tx, tilt_y=ty)

    # 2. Chunky Stacked Megalithic Stone Column Grid & Intersecting Low Vault Arches!
    pier_xs = [-13.2, -0.2, 13.2]
    pier_ys = [0.2, 8.8, 17.6, 26.4]
    for px in pier_xs:
        for py in pier_ys:
            # Skip front-center pier at (-0.2, 0.2) so camera has dramatic unobstructed view of central pier at (-0.2, 8.8)!
            if abs(px) < 1.0 and py < 2.0:
                continue
            for ci in range(5):
                lib.add_box(f"Pier_{px}_{py}_{ci}", px - 0.68, px + 0.68, py - 0.68, py + 0.68, ci * 0.64, (ci + 1) * 0.64 - 0.02, mats["ashlar"], col, 0.04)
            lib.add_box(f"PierCap_{px}_{py}", px - 0.86, px + 0.86, py - 0.86, py + 0.86, 3.18, 3.55, mats["monolith_light"], col, 0.04)
    # Cross-vault segmental stone arch ribs spanning across X and Y between all piers!
    for py in (8.8, 17.6, 26.4):
        add_low_arch_rib((-13.2, py), (-0.2, py), 3.15, 1.55, 0.92, mats["monolith"], col)
        add_low_arch_rib((-0.2, py), (13.2, py), 3.15, 1.55, 0.92, mats["monolith"], col)
    for px in (-6.6, -0.2, 6.6):
        add_low_arch_rib((px, 0.2), (px, 8.8), 3.15, 1.35, 0.85, mats["monolith"], col)
        add_low_arch_rib((px, 8.8), (px, 17.6), 3.15, 1.35, 0.85, mats["monolith"], col)
        add_low_arch_rib((px, 17.6), (px, 26.4), 3.15, 1.35, 0.85, mats["monolith"], col)

    # 3. Hero Storytelling Group: Ceramic/Bronze Listening Jar ("听瓮") + Crouched Ambush Soldiers + Shields, Crossbows, Straw!
    add_listening_jar(-2.9, 5.2, 0.0, mats["verdigris"], col, scale=1.08)
    add_listening_jar(-7.2, 4.2, 0.0, mats["timber"], col, scale=0.88)
    # Two hero listeners kneeling beside the listening jar (directly under the first cold skylight shaft!)
    add_crouched_ambush_soldier(-4.0, 5.4, 0.0, mats, col, rot_z=math.radians(32), with_crossbow=False)
    add_crouched_ambush_soldier(-1.8, 5.4, 0.0, mats, col, rot_z=math.radians(-38), with_crossbow=False)

    # 18 Waiting Ambush Soldiers clustered around central stone piers & shadowy alcoves!
    rng = random.Random(1616)
    for sx, sy, rz, cb, hb in [
        (-7.4, 5.8, 25, False, True), (-6.2, 6.4, 15, True, False),
        (-1.4, 9.2, 22, False, True), (1.1, 9.4, -18, False, True), (2.4, 9.6, -24, True, False),
        (7.2, 6.0, -35, True, False), (8.4, 6.6, -42, False, True),
        (-5.6, 15.2, 12, False, True), (-4.0, 16.0, 8, True, False),
        (4.2, 15.8, -14, False, True), (5.8, 16.4, -20, False, False),
        (-8.8, 18.2, 30, False, True), (8.8, 17.8, -32, False, True),
        (-3.2, 22.8, 10, False, False), (2.8, 23.0, -10, False, True),
    ]:
        add_crouched_ambush_soldier(sx, sy, 0.0, mats, col, rot_z=math.radians(rz), with_crossbow=cb, with_halberd=hb)
    # Standing halberdiers guarding the rear pillars & far door
    for gx, gy, rz in [(3.8, 14.8, 170), (7.6, 13.8, -145), (9.0, 14.0, -165), (-3.8, 16.5, 165)]:
        lib.add_qin_guard(gx, gy, 0.0, mats, col, pose="halberd", rot_z=math.radians(rz))

    # Tall rectangular Qin war shields leaning against pillars & foreground left/right walls + scattered straw tufts!
    for shx, shy, rz in [(-8.6, 3.8, 0.45), (-1.1, 8.4, 0.25), (0.8, 8.3, -0.30), (9.2, 4.4, -0.45)]:
        lib.add_box(f"Shield_{shx}", shx - 0.36, shx + 0.36, shy - 0.05, shy + 0.05, 0.0, 1.48, mats["timber"], col, 0.02, rot=(0.18, 0, rz))
    bm_st = bmesh.new()
    for _ in range(180):
        stx = rng.uniform(-11.5, 11.5); sty = rng.uniform(1.8, 24.0)
        bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((stx, sty, 0.015)) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, 'Z') @ Matrix.Diagonal((rng.uniform(0.35, 0.95), 0.04, 0.025, 1.0)))
    lib.finalize("Z16_FloorStraw", bm_st, (0, 0, 0), mats["straw"], col, uv=1.0)

    # 4. Warm Amber Wall Torches along East & West Masonry Walls (warm edges vs cold central skylight beams!)
    for ty in (4.5, 13.0, 21.5, 29.0):
        lib.add_wall_torch(-13.25, ty, 2.2, mats, col, lcol, energy=560.0, scale=0.88)
        lib.add_wall_torch(13.25, ty, 2.2, mats, col, lcol, energy=560.0, scale=0.88)

    # 5. Low Dramatic Wide-Angle Vault Camera framing Central Pier, ALL 4 Cold Grate God-Rays & Foreground Listening-Jar Ambush!
    lib.set_camera(scene, "Cam_Z16", loc=(-0.2, -3.2, 2.05), target=(0.0, 14.5, 2.25), lens=17.5)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z16_瓮城下窃听地窖与百人藏兵暗窟_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z16_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
