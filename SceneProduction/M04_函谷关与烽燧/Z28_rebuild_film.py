# -*- coding: utf-8 -*-
"""
Z28 南关深涧单向青铜逃生水闸 — 电影级 95+ 实景重构版 (Z28_rebuild_film.py)
严格对标 Z28 AI 电影级概念参考图（终极水路逃生捷径！）：
1. 雄伟厚重的半圆巨石拱顶地下泄洪逃生水道（中央深邃镜面反光寒水渠 + 左右两侧湿润条石拉纤步道 + 拱顶天光采光口！）
2. 中央正对镜头的核心震撼机关：半升起状态、覆满苍翠铜绿包浆的『巨型交叉格栅尖刺青铜水闸』（跨度达 9m！闸齿下方倾泻挂落丝丝银白飞瀑水帘入渠！）
3. 两侧高墙悬臂安装的双座巨型青铜双齿轮卷扬鼓轮 + 斜拉上拱顶的粗壮黑铁提升巨链 + 两侧步道上的 4 座落地青铜拉索绞盘！
4. 透过半开水闸尖齿下方远望：一道宽阔湿滑的巨石长阶梯一路向上延伸进雾气缭绕的野外峡谷出口，两旁燃着温暖火盆，左步道两名执火把交接的秦甲守卫倒映在墨绿水渠之中！
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

sys.path.insert(0, r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01")
import m04_film_aaa_lib as lib


def add_verdigris_crossbraced_water_sluice(cx, y, z_bot, width, height, mats, col):
    """参考图绝对主角：半升起巨型铜绿包浆 X 形斜撑格栅尖刺青铜水闸！"""
    bm = bmesh.new(); hw = width * 0.5
    # Heavy outer border frame beams
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, y, z_bot + 0.22)) @ Matrix.Diagonal((width + 0.4, 0.42, 0.44, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, y, z_bot + height)) @ Matrix.Diagonal((width + 0.4, 0.42, 0.44, 1.0)))
    # Vertical & horizontal heavy bolted bronze lattice ribs (7 columns × 5 rows) + X-bracing inside EVERY cell!
    n_col, n_row = 8, 5
    cw = width / n_col; ch = height / n_row
    for i in range(n_col + 1):
        px = cx - hw + i * cw
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((px, y, z_bot + height * 0.5)) @ Matrix.Diagonal((0.22, 0.34, height, 1.0)))
        # Heavy triangular downward bronze sluice spike tooth at bottom of EVERY vertical bar!
        if i < n_col:
            bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.26, radius2=0.02, depth=0.95,
                                  matrix=Matrix.Translation((px + cw * 0.5, y, z_bot - 0.46)) @ Matrix.Rotation(math.pi, 4, 'X'))
    for j in range(1, n_row):
        pz = z_bot + j * ch
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, y, pz)) @ Matrix.Diagonal((width, 0.34, 0.22, 1.0)))
    # Diagonal X-cross braces inside every lattice cell (exact match to concept!)
    for i in range(n_col):
        for j in range(n_row):
            x_c = cx - hw + (i + 0.5) * cw; z_c = z_bot + (j + 0.5) * ch
            diag_l = math.hypot(cw, ch) * 0.88; ang = math.atan2(ch, cw)
            for sgn in (-1, 1):
                bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x_c, y, z_c)) @ Matrix.Rotation(sgn * ang, 4, 'Y') @ Matrix.Diagonal((diag_l, 0.14, 0.14, 1.0)))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.015, segments=1, affect='EDGES', clamp_overlap=True)
    lib.finalize("Z28_BronzeWaterSluice", bm, (0, 0, 0), mats["verdigris"], col, uv=0.45)


def add_wall_geared_drum_hoist(side_sign, y, z_h, mats, col):
    """参考图左右石壁高处悬臂安装的巨型青铜双齿轮卷扬鼓轮 + 上下粗铁链"""
    wx = side_sign * 5.2
    bm = bmesh.new()
    # Heavy wall-anchored iron brackets
    for dy in (-0.95, 0.95):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((wx + side_sign * 0.55, y + dy, z_h)) @ Matrix.Diagonal((1.65, 0.28, 0.42, 1.0)))
    # Horizontal ribbed drum + twin giant spoked bronze gear wheels!
    bmesh.ops.create_cone(bm, cap_ends=True, segments=22, radius1=0.58, radius2=0.58, depth=2.1,
                          matrix=Matrix.Translation((wx, y, z_h)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
    for dy in (-1.05, 1.05):
        rm = Matrix.Translation((wx, y + dy, z_h)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X')
        bmesh.ops.create_cone(bm, cap_ends=True, segments=26, radius1=1.22, radius2=1.22, depth=0.20, matrix=rm)
        for t in range(22):
            a = t * math.tau / 22.0
            bmesh.ops.create_cube(bm, size=1.0, matrix=rm @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((1.28, 0, 0)) @ Matrix.Diagonal((0.18, 0.12, 0.20, 1.0)))
    # Diagonal heavy iron hoisting chain running from wall gear drum up to the vault skylight pulley & down to floor winch!
    for p0, p1 in [
        (Vector((wx, y, z_h + 0.5)), Vector((side_sign * 3.8, y + 3.2, 10.6))),
        (Vector((wx, y, z_h - 0.5)), Vector((side_sign * 5.1, y, 1.2))),
        (Vector((wx, y + 0.8, z_h + 0.2)), Vector((side_sign * 4.2, 12.2, 7.6))),
    ]:
        n_l = int((p1 - p0).length / 0.26)
        for k in range(n_l):
            c = p0.lerp(p1, (k + 0.5) / max(1, n_l))
            q = (p1 - p0).to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ q @ Matrix.Rotation((k % 2) * 1.57, 4, 'Z') @ Matrix.Diagonal((0.20, 0.09, 0.28, 1.0)))
    lib.finalize("Z28_WallGearHoist", bm, (0, 0, 0), mats["bronze"], col, uv=0.5, smooth=True)


def add_floor_rope_winch(x, y, z0, mats, col):
    bm = bmesh.new()
    for dy in (-0.62, 0.62):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, dy, 0.62)) @ Matrix.Diagonal((0.24, 0.18, 1.24, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 0.08)) @ Matrix.Diagonal((1.05, 1.55, 0.16, 1.0)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=18, radius1=0.38, radius2=0.38, depth=1.35,
                          matrix=Matrix.Translation((0, 0, 0.78)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
    # Crank handle arm
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.28, -0.78, 1.15)) @ Matrix.Rotation(0.35, 4, 'Y') @ Matrix.Diagonal((0.10, 0.08, 0.95, 1.0)))
    lib.finalize("Z28_FloorWinch", bm, (x, y, z0), mats["bronze"], col, uv=0.6, smooth=True)


def make_cascading_stream_mat():
    m = bpy.data.materials.new("Z28_WaterSpill"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.78, 0.90, 0.96, 1.0); bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["Emission Color"].default_value = (0.55, 0.72, 0.80, 1.0); bsdf.inputs["Emission Strength"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4.5, 1.0, 0.25)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 3.2; ns.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.42; cr.color_ramp.elements[0].color = (0.02, 0.02, 0.02, 1.0)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (0.85, 0.85, 0.85, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], mix.inputs["Fac"]); nt.links.new(tr.outputs["BSDF"], mix.inputs[1]); nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="misty", sun_rot=(32, -16, -24), sun_energy=2.4,
                                 mist_center=(0, 26, 4.5), mist_size=(90, 110, 42), mist_density=0.013, mist_y_fade=False)
    mats = lib.make_standard_palette()
    mat_spill = make_cascading_stream_mat()

    # 1. Central Dark Reflective Canal + Flanking Wet Stone Towpaths (z = 0.85m above water!)
    lib.add_box("CanalBed", -4.2, 4.2, -12.0, 22.0, -1.8, -1.2, mats["cave_rock"], col, 0.0)
    lib.add_box("CanalWater", -3.4, 3.4, -12.0, 22.0, -0.35, -0.02, mats["water"], col, 0.0)
    for side in (-1, 1):
        x1, x2 = sorted([side * 3.1, side * 6.8])
        lib.add_box(f"TowpathBase_{side}", x1, x2, -12.0, 17.5, -1.6, 0.80, mats["ashlar"], col, 0.05)
        lib.add_flagstones(x1 + 0.1, x2 - 0.1, -11.5, 17.0, 0.82, mats["cobble_wet"], mats["mortar"], col, tile_w=1.05, tile_h=1.15, seed=280 + side)

    # 2. Monumental Ribbed Semicircular Stone Vault Tunnel (x = ±6.4m, R = 6.4m above z = 4.6m) WITH Bright Skylight Opening in Front of Sluice!
    lib.add_box("TunnelWallW", -7.8, -6.2, -12.0, 14.5, -1.6, 5.2, mats["ashlar"], col, 0.06)
    lib.add_box("TunnelWallE",  6.2,  7.8, -12.0, 14.5, -1.6, 5.2, mats["ashlar"], col, 0.06)
    lib.add_box("TunnelBackS", -7.8, 7.8, -13.0, -11.8, -1.6, 12.0, mats["ashlar"], col, 0.05)

    bm_v = bmesh.new(); n_ang = 24; n_y = 18; r_v = 6.4; z_sp = 4.6
    for iy in range(n_y):
        y1 = -12.0 + 26.5 * (iy / n_y); y2 = -12.0 + 26.5 * ((iy + 1) / n_y); ym = (y1 + y2) * 0.5
        for ia in range(n_ang):
            a0 = math.pi * (ia / n_ang); a1 = math.pi * ((ia + 1) / n_ang); am = (a0 + a1) * 0.5
            xm = math.cos(am) * r_v
            # Square skylight shaft carved right at the vault crown just before the bronze sluice gate (y = 6..11, |x| < 2.6)!
            if 6.2 < ym < 11.2 and abs(xm) < 2.8:
                continue
            x0, z0 = math.cos(a0) * r_v, z_sp + math.sin(a0) * r_v
            x1, z1 = math.cos(a1) * r_v, z_sp + math.sin(a1) * r_v
            ro = r_v + 1.2
            xo0, zo0 = math.cos(a0) * ro, z_sp + math.sin(a0) * ro
            xo1, zo1 = math.cos(a1) * ro, z_sp + math.sin(a1) * ro
            vs = [bm_v.verts.new(p) for p in [(x0, y1, z0), (x1, y1, z1), (x1, y2, z1), (x0, y2, z0),
                                              (xo0, y1, zo0), (xo1, y1, zo1), (xo1, y2, zo1), (xo0, y2, zo0)]]
            bm_v.faces.new((vs[0], vs[3], vs[2], vs[1])); bm_v.faces.new((vs[4], vs[5], vs[6], vs[7]))
    bmesh.ops.recalc_face_normals(bm_v, faces=bm_v.faces)
    lib.finalize("Z28_StoneBarrelVault", bm_v, (0, 0, 0), mats["ashlar"], col, uv=0.75)

    # Heavy projecting transverse masonry arch ribs along the vault!
    for ry in (-6.0, 1.5, 11.8):
        bm_r = bmesh.new()
        for ia in range(20):
            a0 = math.pi * (ia / 20.0); a1 = math.pi * ((ia + 1) / 20.0)
            r_in, r_out = r_v - 0.55, r_v + 0.15
            vs = [bm_r.verts.new(p) for p in [
                (math.cos(a0) * r_in, ry - 0.45, z_sp + math.sin(a0) * r_in), (math.cos(a1) * r_in, ry - 0.45, z_sp + math.sin(a1) * r_in),
                (math.cos(a1) * r_out, ry - 0.45, z_sp + math.sin(a1) * r_out), (math.cos(a0) * r_out, ry - 0.45, z_sp + math.sin(a0) * r_out),
                (math.cos(a0) * r_in, ry + 0.45, z_sp + math.sin(a0) * r_in), (math.cos(a1) * r_in, ry + 0.45, z_sp + math.sin(a1) * r_in),
                (math.cos(a1) * r_out, ry + 0.45, z_sp + math.sin(a1) * r_out), (math.cos(a0) * r_out, ry + 0.45, z_sp + math.sin(a0) * r_out),
            ]]
            bm_r.faces.new((vs[0], vs[1], vs[2], vs[3])); bm_r.faces.new((vs[5], vs[4], vs[7], vs[6]))
            bm_r.faces.new((vs[0], vs[4], vs[5], vs[1]))
        bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
        lib.finalize(f"Z28_VaultRib_{ry}", bm_r, (0, 0, 0), mats["monolith_light"], col, uv=0.8)

    # Bright cool sky daylight pouring straight down through the vault skylight onto the wet verdigris bronze sluice!
    ld_sk = bpy.data.lights.new("Z28_VaultSkylight", type='SPOT')
    ld_sk.energy = 38000.0; ld_sk.color = (0.66, 0.86, 1.0); ld_sk.spot_size = math.radians(58.0); ld_sk.spot_blend = 0.55; ld_sk.shadow_soft_size = 1.2
    lo_sk = bpy.data.objects.new(ld_sk.name, ld_sk); lo_sk.location = (0.0, 8.6, 14.8); lcol.objects.link(lo_sk)

    # 3. HERO CENTERPIECE: Colossal Half-Raised Verdigris Bronze Cross-Braced Spiked Water Sluice Gate + Delicate Side Water Trickles!
    add_verdigris_crossbraced_water_sluice(0.0, 12.2, 4.4, 11.4, 6.2, mats, col)
    # Delicate thin silvery water streams trickling off the outer spike teeth (leaving center 100% clear to see gate & climbing canyon stairs!)
    for sx, sw in [(-2.35, 0.42), (2.35, 0.42)]:
        bm_sp = bmesh.new(); bmesh.ops.create_grid(bm_sp, x_segments=6, y_segments=10, size=1.0)
        for v in bm_sp.verts:
            v.co.x = sx + v.co.x * sw; v.co.z = -0.1 + (v.co.y + 0.5) * 4.15; v.co.y = 12.15 + math.sin(v.co.x * 5.0) * 0.05
        lib.finalize(f"Z28_GateWaterfall_{sx}", bm_sp, (0, 0, 0), mat_spill, col, smooth=True, auto_uv=False)

    # 4. Symmetrical Wall-Mounted Double-Gear Bronze Hoisting Drums (with subtle rim fill so gear teeth gleam!) + 4 Floor Rope Winches!
    add_wall_geared_drum_hoist(-1.0, 3.8, 5.2, mats, col)
    add_wall_geared_drum_hoist( 1.0, 3.8, 5.2, mats, col)
    for sgn in (-1, 1):
        ld_g = bpy.data.lights.new(f"Z28_GearRim_{sgn}", type='POINT')
        ld_g.energy = 620.0; ld_g.color = (0.72, 0.88, 1.0); ld_g.shadow_soft_size = 0.65
        lo_g = bpy.data.objects.new(ld_g.name, ld_g); lo_g.location = (sgn * 3.4, 1.8, 5.4); lo_g.visible_glossy = False; lcol.objects.link(lo_g)
    for wx, wy in [(-5.1, -2.5), (-4.9, 3.8), (5.1, -2.5), (4.9, 3.8)]:
        add_floor_rope_winch(wx, wy, 0.82, mats, col)

    # 5. BEYOND THE RAISED SLUICE: Wide Monumental Wet Stone Escape Stairs climbing into Misty Canyon Gorge + Warm Braziers!
    bm_es = bmesh.new()
    for s in range(28):
        t = s / 28.0
        bmesh.ops.create_cube(bm_es, size=1.0, matrix=Matrix.Translation((0.0, 18.5 + s * 0.72, 0.0 + s * 0.34 - 0.5)) @ Matrix.Diagonal((7.6, 0.78, 1.0, 1.0)))
    lib.finalize("Z28_EscapeCanyonStairs", bm_es, (0, 0, 0), mats["monolith_light"], col, uv=0.75)
    # Flanking outdoor canyon cliff walls beyond the tunnel mouth + glowing staircase braziers!
    lib.add_stratified_cliff("Z28_ExitCliffW", -6.5, 14.5, 78.0, -4.0, 42.0, 1.0, mats["cliff"], col, seed=281, ny=60, nz=48)
    lib.add_stratified_cliff("Z28_ExitCliffE",  6.5, 14.5, 78.0, -4.0, 42.0, -1.0, mats["cliff"], col, seed=285, ny=60, nz=48)
    for bx, by, bz in [(-4.2, 22.5, 2.2), (4.2, 22.5, 2.2), (-3.8, 30.5, 5.8), (3.8, 30.5, 5.8)]:
        lib.add_ding_brazier(bx, by, bz, mats, col, lcol, scale=0.62, energy=2400.0, sparks=True, plinth=False)

    # 6. 2 Qin Guards conferring with a bright warm torch on the left towpath (reflecting warmly in dark canal!)
    lib.add_qin_guard(-4.0, 8.2, 0.82, mats, col, pose="stand", rot_z=math.radians(-68))
    lib.add_qin_guard(-2.9, 8.6, 0.82, mats, col, pose="stand", rot_z=math.radians(82))
    lib.add_wall_torch(-3.45, 8.4, 2.25, mats, col, lcol, energy=1250.0, scale=0.72)

    # 7. Concept-Matched Low Canal-Level Wide-Angle Camera looking under the Colossal Spiked Bronze Sluice Gate!
    lib.set_camera(scene, "Cam_Z28", loc=(0.2, -6.2, 2.35), target=(0.0, 16.0, 3.65), lens=18.5)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z28_南关深涧单向青铜逃生水闸_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z28_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
