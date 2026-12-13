# -*- coding: utf-8 -*-
"""
Z18 主楼下青铜共鸣地宫与地下声闸 — 电影级 95+ 实景重构版 (Z18_rebuild_film.py)
严格对标 Z18 AI 电影级概念参考图：
1. 宏大严整的对称地下巨石拱顶共鸣地宫（中央高耸半圆巨石桶拱 + 两侧拱廊列柱 + 湿润镜面青石板走道）
2. 中央深邃方形下沉雾气共鸣井：4 根通天直上的铜绿包浆雕纹青铜共鸣巨柱，从井底薄雾一路直穿穹顶天光采光圆井！
3. 顶部对称纵贯全殿的青铜导声巨管与悬垂青铜传声喇叭口群
4. 左右对称两座巨型青铜格栅声闸门（铁链吊挂在巨型铜框内）+ 闸前辐条青铜大齿轮绞盘与双人操闸秦甲工兵
5. 穹顶倾泻而下的冷青天光光柱，与左右拱廊熊熊暖焰壁炬、脚边青铜火盆在湿润石地倒影中交织成 3A 殿堂级构图！
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

sys.path.insert(0, r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01")
import m04_film_aaa_lib as lib


def add_resonance_bronze_column(cx, cy, z1, z2, radius, mats, col):
    """通天直上的雕箍铜绿青铜共鸣巨柱"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=radius, radius2=radius, depth=z2 - z1,
                          matrix=Matrix.Translation((0, 0, (z1 + z2) * 0.5)))
    # Fluted vertical ribs around shaft
    for k in range(12):
        a = k * math.tau / 12.0
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((math.cos(a) * radius * 0.96, math.sin(a) * radius * 0.96, (z1 + z2) * 0.5)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.12, 0.14, z2 - z1, 1.0)))
    lib.finalize("Z18_ResonanceCol", bm, (cx, cy, 0.0), mats["verdigris"], col, uv=0.45, smooth=True)

    # Ornate cast-bronze collar bands every 2.8m along the column height!
    bm_r = bmesh.new()
    z = z1 + 1.6
    while z < z2 - 0.8:
        bmesh.ops.create_cone(bm_r, cap_ends=True, segments=32, radius1=radius * 1.24, radius2=radius * 1.24, depth=0.42, matrix=Matrix.Translation((0, 0, z)))
        bmesh.ops.create_cone(bm_r, cap_ends=True, segments=32, radius1=radius * 1.32, radius2=radius * 1.32, depth=0.14, matrix=Matrix.Translation((0, 0, z - 0.24)))
        bmesh.ops.create_cone(bm_r, cap_ends=True, segments=32, radius1=radius * 1.32, radius2=radius * 1.32, depth=0.14, matrix=Matrix.Translation((0, 0, z + 0.24)))
        z += 2.85
    lib.finalize("Z18_ColBands", bm_r, (cx, cy, 0.0), mats["bronze"], col, uv=0.5, smooth=True)


def add_acoustic_sluice_gate_and_winch(side_sign, y_center, mats, col):
    """参考图左右对称巨型青铜垂直声闸 + 粗铁吊链 + 前方辐条青铜齿轮绞盘！"""
    gx = side_sign * 5.8
    # Massive vertical slotted bronze gate frame standing on walkway edge (z = -2.0..8.6m)
    bm_fr = bmesh.new()
    for dy in (-3.2, 3.2):
        bmesh.ops.create_cube(bm_fr, size=1.0, matrix=Matrix.Translation((gx, y_center + dy, 3.8)) @ Matrix.Diagonal((0.82, 0.85, 9.6, 1.0)))
    bmesh.ops.create_cube(bm_fr, size=1.0, matrix=Matrix.Translation((gx, y_center, 8.35)) @ Matrix.Diagonal((0.92, 7.4, 0.92, 1.0)))
    # Slotted acoustic louver gate panel suspended halfway inside frame (z = -1.2..4.2m)
    bmesh.ops.create_cube(bm_fr, size=1.0, matrix=Matrix.Translation((gx, y_center, 4.1)) @ Matrix.Diagonal((0.46, 5.8, 0.65, 1.0)))
    bmesh.ops.create_cube(bm_fr, size=1.0, matrix=Matrix.Translation((gx, y_center, 0.1)) @ Matrix.Diagonal((0.46, 5.8, 0.65, 1.0)))
    for i in range(11):
        yb = y_center - 2.5 + i * 0.50
        bmesh.ops.create_cube(bm_fr, size=1.0, matrix=Matrix.Translation((gx, yb, 2.1)) @ Matrix.Diagonal((0.28, 0.18, 3.6, 1.0)))
    bmesh.ops.bevel(bm_fr, geom=bm_fr.edges[:], offset=0.02, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Z18_AcousticSluice", bm_fr, (0, 0, 0), mats["verdigris"], col, uv=0.5)

    # Heavy iron hoisting chains from top crossbeam down to the gate louver!
    bm_ch = bmesh.new()
    for dy in (-2.0, 2.0):
        for k in range(14):
            bmesh.ops.create_cube(bm_ch, size=1.0, matrix=Matrix.Translation((gx, y_center + dy, 4.45 + k * 0.27)) @ Matrix.Rotation((k % 2) * 1.57, 4, 'Z') @ Matrix.Diagonal((0.18, 0.08, 0.28, 1.0)))
    lib.finalize("Z18_SluiceChains", bm_ch, (0, 0, 0), mats["iron"], col, uv=0.8)

    # Foreground Geared Bronze Winch Mechanism standing outside the gate (wx = side_sign * 7.7, y = y_center - 3.9)!
    wx = side_sign * 7.8; wy = y_center - 4.0
    bm_w = bmesh.new()
    bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((wx, wy, 0.14)) @ Matrix.Diagonal((2.1, 1.8, 0.28, 1.0)))
    for dy in (-0.65, 0.65):
        bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((wx, wy + dy, 0.85)) @ Matrix.Diagonal((0.28, 0.22, 1.45, 1.0)))
    bmesh.ops.create_cone(bm_w, cap_ends=True, segments=20, radius1=0.38, radius2=0.38, depth=1.65,
                          matrix=Matrix.Translation((wx, wy, 1.25)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
    # Large spoked bronze gear wheel facing camera + handwheel crank!
    for off_y, rad, nt in [(-0.85, 0.85, 22), (0.85, 0.92, 24)]:
        bm_rot = Matrix.Translation((wx, wy + off_y, 1.25)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X')
        bmesh.ops.create_cone(bm_w, cap_ends=True, segments=24, radius1=rad, radius2=rad, depth=0.18, matrix=bm_rot)
        for t in range(nt):
            a = t * math.tau / nt
            bmesh.ops.create_cube(bm_w, size=1.0, matrix=bm_rot @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((rad + 0.06, 0, 0)) @ Matrix.Diagonal((0.14, 0.10, 0.16, 1.0)))
    lib.finalize("Z18_SluiceWinch", bm_w, (0, 0, 0), mats["bronze"], col, uv=0.5, smooth=True)


def add_overhead_pipe_and_horn(side_sign, y_pos, z_pipe, mats, col):
    """顶部青铜导声管与垂挂式喇叭口声学反射器"""
    px = side_sign * 7.6
    # Vertical elbow dropping down to the sluice gate + inward-facing acoustic flare horn!
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.36, radius2=0.36, depth=4.6,
                          matrix=Matrix.Translation((px, y_pos, z_pipe - 2.3)))
    # Flared bronze megaphone horn pointing inward toward central resonance columns!
    segs = 28
    prof = [(0.0, 0.34), (0.6, 0.42), (1.3, 0.65), (1.9, 1.15), (2.2, 1.48), (2.25, 1.40), (1.7, 0.82), (0.8, 0.38)]
    rings = [[bm.verts.new((px - side_sign * d, y_pos + math.cos(j * math.tau / segs) * r, z_pipe - 1.2 + math.sin(j * math.tau / segs) * r)) for j in range(segs)] for d, r in prof]
    for i in range(len(rings) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize("Z18_PipeHorn", bm, (0, 0, 0), mats["verdigris"], col, uv=0.5, smooth=True)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.25)
    lib.setup_interior_atmosphere(scene, bg_col=(0.014, 0.024, 0.036), bg_str=0.22,
                                  haze_center=(0, 18, 6.0), haze_size=(40, 56, 30), haze_density=0.0125)
    mats = lib.make_standard_palette()

    # 1. Symmetrical Wet Flagstone Side Walkways + Stepped Sunken Central Acoustic Pit (x=-5.2..+5.2, y=1.8..28, z=-8.5..0)!
    # Front bridge/apron floor (y = -8..+2.0) + Left & Right wide walkways + Rear bridge
    lib.add_flagstones(-16.5, 16.5, -8.0, 2.0, 0.0, mats["cobble_wet"], mats["mortar"], col, tile_w=1.25, tile_h=1.15, seed=180)
    lib.add_flagstones(-16.5, -5.2, 2.0, 32.0, 0.0, mats["cobble_wet"], mats["mortar"], col, tile_w=1.25, tile_h=1.15, seed=181)
    lib.add_flagstones(5.2, 16.5, 2.0, 32.0, 0.0, mats["cobble_wet"], mats["mortar"], col, tile_w=1.25, tile_h=1.15, seed=182)
    lib.add_flagstones(-16.5, 16.5, 28.0, 44.0, 0.0, mats["cobble_wet"], mats["mortar"], col, tile_w=1.25, tile_h=1.15, seed=183)

    # Stepped stone ledges descending into the deep central sunken resonance pit!
    for si, dz in enumerate((0.0, -0.55, -1.10, -1.65)):
        ins = si * 0.45
        lib.add_box(f"PitWallW_{si}", -5.6 + ins, -5.0 + ins, 2.0, 28.0, dz - 0.55, dz, mats["ashlar"], col, 0.03)
        lib.add_box(f"PitWallE_{si}", 5.0 - ins, 5.6 - ins, 2.0, 28.0, dz - 0.55, dz, mats["ashlar"], col, 0.03)
        lib.add_box(f"PitWallN_{si}", -5.4 + ins, 5.4 - ins, 27.4 - ins, 28.0 - ins, dz - 0.55, dz, mats["ashlar"], col, 0.03)
    # Deep pit walls plunging to z = -9m + flooded mirror floor
    lib.add_box("PitDeepW", -4.2, -3.5, 2.0, 27.0, -9.5, -1.65, mats["ashlar"], col, 0.04)
    lib.add_box("PitDeepE", 3.5, 4.2, 2.0, 27.0, -9.5, -1.65, mats["ashlar"], col, 0.04)
    lib.add_box("PitDeepN", -4.2, 4.2, 26.2, 27.2, -9.5, -1.65, mats["ashlar"], col, 0.04)
    lib.add_box("PitDeepS", -4.2, 4.2, 1.4, 2.2, -9.5, -0.05, mats["ashlar"], col, 0.04)
    lib.add_box("PitWater", -4.0, 4.0, 1.8, 26.6, -9.0, -8.5, mats["water"], col, 0.0)
    # Symmetrical foreground corner steps framing bottom-left & bottom-right leading down toward the pit rim!
    for side in (-1, 1):
        for s in range(5):
            lib.add_box(f"CornerStep_{side}_{s}", side * (5.2 + s * 0.45), side * (7.2 + s * 0.45), 0.2 + s * 0.42, 0.72 + s * 0.42, -0.1, 0.16 * (5 - s), mats["monolith_light"], col, 0.02)

    # 2. Monumental Ribbed Barrel-Vaulted Cathedral Nave + Side Arched Colonnade Aisles + Sunlit Circular Oculus Shafts!
    # Outer aisle walls & far apse wall with central dark arched tunnel
    lib.add_box("OuterWallW", -17.2, -16.2, -8.0, 44.0, -1.0, 14.0, mats["ashlar"], col, 0.05)
    lib.add_box("OuterWallE", 16.2, 17.2, -8.0, 44.0, -1.0, 14.0, mats["ashlar"], col, 0.05)
    lib.add_stone_arch_wall("FarApseWall", 0.0, 41.5, 2.5, 17.2, 3.6, 0.0, 16.0, mats["ashlar"], mats["monolith_light"], col)
    lib.add_box("FarVoid", -4.2, 4.2, 43.8, 46.0, 0.0, 5.2, mats["dark_void"], col, 0.0)

    # Symmetrical Heavy Arcade Piers & Side Arches flanking the central nave (x = ±10.4m)
    for side in (-1, 1):
        ax = side * 10.6
        for py in (-2.0, 8.0, 18.0, 28.0, 38.0):
            lib.add_box(f"NavePier_{side}_{py}", ax - 1.15, ax + 1.15, py - 1.25, py + 1.25, 0.0, 8.2, mats["ashlar"], col, 0.05)
            lib.add_box(f"NavePierCap_{side}_{py}", ax - 1.38, ax + 1.38, py - 1.48, py + 1.48, 8.2, 8.85, mats["monolith_light"], col, 0.04)
        # Side-aisle transverse ceilings & arches (connecting nave piers to outer walls)
        lib.add_box(f"AisleCeil_{side}", side * 10.6, side * 16.6, -8.0, 44.0, 8.8, 10.6, mats["ashlar"], col, 0.04)

    # Overhead Ribbed Stone Barrel Vault (spanning x = -11..+11, z = 8.4..19.2m) WITH Open Central Skylight Oculus Shafts at y=9 & y=22!
    bm_v = bmesh.new(); n_ang = 24; n_y = 26; r_v = 11.0; z_sp = 8.2
    for iy in range(n_y):
        y1 = -8.0 + 50.0 * (iy / n_y); y2 = -8.0 + 50.0 * ((iy + 1) / n_y); ym = (y1 + y2) * 0.5
        for ia in range(n_ang):
            a0 = math.pi * (ia / n_ang); a1 = math.pi * ((ia + 1) / n_ang); am = (a0 + a1) * 0.5
            xm = math.cos(am) * r_v
            # Open two dramatic sunlit circular oculus wells right above the 4 bronze resonance columns!
            in_oculus = (math.hypot(xm, ym - 9.2) < 4.2) or (math.hypot(xm, ym - 22.8) < 4.2)
            if not in_oculus:
                x0, z0 = math.cos(a0) * r_v, z_sp + math.sin(a0) * r_v
                x1, z1 = math.cos(a1) * r_v, z_sp + math.sin(a1) * r_v
                ro = r_v + 1.2
                xo0, zo0 = math.cos(a0) * ro, z_sp + math.sin(a0) * ro
                xo1, zo1 = math.cos(a1) * ro, z_sp + math.sin(a1) * ro
                vs = [bm_v.verts.new(p) for p in [(x0, y1, z0), (x1, y1, z1), (x1, y2, z1), (x0, y2, z0),
                                                  (xo0, y1, zo0), (xo1, y1, zo1), (xo1, y2, zo1), (xo0, y2, zo0)]]
                bm_v.faces.new((vs[0], vs[3], vs[2], vs[1])); bm_v.faces.new((vs[4], vs[5], vs[6], vs[7]))
                bm_v.faces.new((vs[0], vs[1], vs[5], vs[4])); bm_v.faces.new((vs[3], vs[7], vs[6], vs[2]))
    bmesh.ops.recalc_face_normals(bm_v, faces=bm_v.faces)
    lib.finalize("Z18_BarrelVault", bm_v, (0, 0, 0), mats["ashlar"], col, uv=0.75)

    # Heavy Transverse Vault Ribs + Circular Masonry Oculus Chimneys rising above vault!
    for oy in (9.2, 22.8):
        bm_oc = bmesh.new(); segs = 32
        for k in range(segs):
            a0 = k * math.tau / segs; a1 = (k + 1) * math.tau / segs
            ri, ro = 4.1, 4.9
            vs = [bm_oc.verts.new(p) for p in [
                (math.cos(a0) * ri, oy + math.sin(a0) * ri, 17.6), (math.cos(a1) * ri, oy + math.sin(a1) * ri, 17.6),
                (math.cos(a1) * ri, oy + math.sin(a1) * ri, 28.0), (math.cos(a0) * ri, oy + math.sin(a0) * ri, 28.0),
                (math.cos(a0) * ro, oy + math.sin(a0) * ro, 17.6), (math.cos(a1) * ro, oy + math.sin(a1) * ro, 17.6),
                (math.cos(a1) * ro, oy + math.sin(a1) * ro, 28.0), (math.cos(a0) * ro, oy + math.sin(a0) * ro, 28.0),
            ]]
            bm_oc.faces.new((vs[0], vs[1], vs[2], vs[3]))
        bmesh.ops.recalc_face_normals(bm_oc, faces=bm_oc.faces)
        lib.finalize(f"Z18_OculusWell_{oy}", bm_oc, (0, 0, 0), mats["ashlar"], col, uv=0.8)
        # Radiant cold daylight pouring straight down the oculus shaft onto the 4 verdigris resonance columns!
        ld_oc = bpy.data.lights.new(f"Z18_OculusSun_{oy}", type='SPOT')
        ld_oc.energy = 68000.0; ld_oc.color = (0.68, 0.86, 1.0); ld_oc.spot_size = math.radians(48.0); ld_oc.spot_blend = 0.55; ld_oc.shadow_soft_size = 1.6
        lo_oc = bpy.data.objects.new(ld_oc.name, ld_oc); lo_oc.location = (0.0, oy, 26.5); lcol.objects.link(lo_oc)

    # 3. HERO CENTERPIECE: 4 Towering Fluted Verdigris Bronze Acoustic Resonance Columns rising through the Sunken Pit!
    for cx, cy in [(-2.05, 8.8), (2.05, 8.8), (-1.95, 22.8), (1.95, 22.8)]:
        add_resonance_bronze_column(cx, cy, -9.0, 27.5, 0.68, mats, col)

    # 4. Overhead Longitudinal Bronze Acoustic Pipes + Flared Horn Outlets on Both Sides!
    for side in (-1, 1):
        bm_p = bmesh.new()
        bmesh.ops.create_cone(bm_p, cap_ends=True, segments=20, radius1=0.42, radius2=0.42, depth=46.0,
                              matrix=Matrix.Translation((side * 7.6, 18.0, 12.2)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
        lib.finalize(f"Z18_LongPipe_{side}", bm_p, (0, 0, 0), mats["verdigris"], col, uv=0.5, smooth=True)
        for yp in (6.5, 16.5, 26.5):
            add_overhead_pipe_and_horn(side, yp, 12.2, mats, col)

    # 5. Twin Symmetrical Colossal Bronze Acoustic Sluice Gates + Foreground Geared Winches + Qin Operators!
    for side in (-1, 1):
        add_acoustic_sluice_gate_and_winch(side, 8.2, mats, col)
        add_acoustic_sluice_gate_and_winch(side, 22.6, mats, col)
        # 2 Operators cranking each foreground winch!
        lib.add_qin_guard(side * 9.3, 3.8, 0.0, mats, col, pose="stand", rot_z=math.radians(side * 85))
        lib.add_qin_guard(side * 8.6, 5.2, 0.0, mats, col, pose="stand", rot_z=math.radians(side * 110))
        lib.add_qin_guard(side * 8.8, 18.8, 0.0, mats, col, pose="stand", rot_z=math.radians(side * 85))

    # 6. Warm Symmetrical Wall Torches, Corner Braziers & Subtle Cool Rim on Sluice Winches & Overhead Bronze Horns!
    for side in (-1, 1):
        lib.add_ding_brazier(side * 12.6, 1.4, 0.0, mats, col, lcol, scale=0.82, energy=2400.0, sparks=True, plinth=False)
        for ty in (1.5, 11.5, 21.5, 31.5):
            lib.add_wall_torch(side * 12.2, ty, 3.1, mats, col, lcol, energy=780.0, scale=1.0)
            lib.add_wall_torch(side * 15.8, ty + 4.5, 2.8, mats, col, lcol, energy=520.0, scale=0.85)
        # Subtle catchlights revealing the geared bronze winches & overhead verdigris acoustic horns clearly!
        for ly, lz, en in [(2.2, 2.6, 850.0), (5.5, 11.0, 2600.0)]:
            ld_c = bpy.data.lights.new(f"Z18_Catch_{side}_{ly}", type='POINT')
            ld_c.energy = en; ld_c.color = (0.72, 0.88, 1.0); ld_c.shadow_soft_size = 0.85
            lo_c = bpy.data.objects.new(ld_c.name, ld_c); lo_c.location = (side * 6.8, ly, lz); lo_c.visible_glossy = False; lcol.objects.link(lo_c)

    # 7. Symmetrical One-Point Cathedral Hero Camera framing Pit, 4 Columns, Overhead Bronze Horns & Geared Winches!
    lib.set_camera(scene, "Cam_Z18", loc=(0.0, -7.2, 3.65), target=(0.0, 18.0, 4.9), lens=17.5)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z18_主楼下青铜共鸣地宫与地下声闸_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z18_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
