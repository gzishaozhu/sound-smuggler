# -*- coding: utf-8 -*-
"""
M04 函谷关与烽燧 · v04 电影级 460m × 560m 连续大世界一体化总装 (Film-AAA Seamless World)
将全 7 大地貌片区 (P01-P07) 与 28 座地标 (Z01-Z28) 完整融为一体：
- 沿用 v03 验证通过的 200x240 高密 78° 绝壁峡谷母地形 + 1.4km 秦岭远山剪影
- 全面升级为 m04_film_aaa_lib v2.0 2K 实拍 PBR 材质、阴云风暴天穹、真实小篆做旧「秦」字横/竖旗
- 集成双阙青铜传声巨号、三孔过街石桥、大瓮城十字青铜导声槽、主关楼巨型战鼓重台、
  柔边半透东崖瀑布与竹简石窟、盘山秦长城与巨型单大拱跨谷桥、+76m 冲天黑烟主烽燧、
  关北望秦双阙黑铁带刺巨闸、双侧百米绝壁悬栈与谷底暗渠逃生水闸、秦甲卫士与柴火铜鼎火盆！
- 输出打包贴图的 M04_Master_World_FilmAAA_v04.blend 及 6 张 1280×720 Cycles OptiX 大世界实景核验图。
"""
import os
import sys
import math
import random
import bpy
import bmesh
from mathutils import Vector, Matrix

SCRIPT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import m04_film_aaa_lib as lib
import m04_world_lib as wlib

OUT_DIR = os.path.join(SCRIPT_DIR, "05_Master_World_FilmAAA_v04")
os.makedirs(OUT_DIR, exist_ok=True)


def make_col(name, parent):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


def add_merlons_line(bm, p0, p1, z_base, step=2.1, mw=1.1, mh=0.95, thick=0.65):
    v0 = Vector((p0[0], p0[1], 0.0))
    v1 = Vector((p1[0], p1[1], 0.0))
    dv = v1 - v0
    L = dv.length
    if L < 1.0:
        return
    ang = math.atan2(dv.y, dv.x)
    mid = (v0 + v1) * 0.5
    bmesh.ops.create_cube(
        bm, size=1.0,
        matrix=Matrix.Translation((mid.x, mid.y, z_base + 0.35)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((L, thick, 0.70, 1.0))
    )
    n = max(1, int(L / step))
    for i in range(n):
        t = (i + 0.5) / n
        p = v0.lerp(v1, t)
        bmesh.ops.create_cube(
            bm, size=1.0,
            matrix=Matrix.Translation((p.x, p.y, z_base + 0.70 + mh * 0.5)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((mw, thick, mh, 1.0))
        )


def add_qin_bastion_tower(name, cx, cy, z0, w, d, h, mats, col, rot_z=0.0, mat_key="ashlar", batter=0.08):
    """Pure Qin battered megalithic flat-crenellated bastion tower with corbelled stone cornice."""
    bm = bmesh.new()
    hw, hd = w * 0.5, d * 0.5
    tw, td = hw * (1.0 - batter), hd * (1.0 - batter)
    v0 = [bm.verts.new((-hw, -hd, 0.0)), bm.verts.new((hw, -hd, 0.0)),
          bm.verts.new((hw, hd, 0.0)), bm.verts.new((-hw, hd, 0.0))]
    v1 = [bm.verts.new((-tw, -td, h)), bm.verts.new((tw, -td, h)),
          bm.verts.new((tw, td, h)), bm.verts.new((-tw, td, h))]
    bm.faces.new(v0[::-1]); bm.faces.new(v1)
    for i in range(4):
        ni = (i + 1) % 4
        bm.faces.new((v0[i], v0[ni], v1[ni], v1[i]))
    # Corbelled stone overhang slab
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, h + 0.25)) @ Matrix.Diagonal((tw * 2.0 + 0.85, td * 2.0 + 0.85, 0.55, 1.0)))
    # 4-sided Qin crenellated parapet ring
    px, py = tw + 0.12, td + 0.12
    add_merlons_line(bm, (-px, -py), (px, -py), h + 0.52)
    add_merlons_line(bm, (-px, py), (px, py), h + 0.52)
    add_merlons_line(bm, (-px, -py), (-px, py), h + 0.52)
    add_merlons_line(bm, (px, -py), (px, py), h + 0.52)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize(name, bm, (cx, cy, z0), mats[mat_key], col, uv=0.16, rot=(0.0, 0.0, rot_z))


def add_arch_gatewall(name, cx, cy, z0, total_w, depth, wall_h, arch_w, arch_spring_h, mats, col, rot_z=0.0):
    """Monumental semicircular stone-arch gatewall spanning the canyon pass."""
    bm = bmesh.new()
    hw = total_w * 0.5
    hd = depth * 0.5
    ar = arch_w * 0.5
    # Left & right flank walls
    side_w = max(1.0, hw - ar)
    for sgn in (-1, 1):
        bmesh.ops.create_cube(
            bm, size=1.0,
            matrix=Matrix.Translation((sgn * (ar + side_w * 0.5), 0.0, wall_h * 0.5)) @ Matrix.Diagonal((side_w, depth, wall_h, 1.0))
        )
    # Semicircular arch spandrel & voussoir soffit
    segs = 22
    for i in range(segs):
        a0 = math.pi * (i / segs)
        a1 = math.pi * ((i + 1) / segs)
        x0, z_a0 = -math.cos(a0) * ar, arch_spring_h + math.sin(a0) * ar
        x1, z_a1 = -math.cos(a1) * ar, arch_spring_h + math.sin(a1) * ar
        if z_a0 < wall_h or z_a1 < wall_h:
            zt = wall_h
            vs = [
                bm.verts.new((x0, -hd, min(z_a0, zt - 0.1))), bm.verts.new((x1, -hd, min(z_a1, zt - 0.1))),
                bm.verts.new((x1, -hd, zt)), bm.verts.new((x0, -hd, zt)),
                bm.verts.new((x0, hd, min(z_a0, zt - 0.1))), bm.verts.new((x1, hd, min(z_a1, zt - 0.1))),
                bm.verts.new((x1, hd, zt)), bm.verts.new((x0, hd, zt)),
            ]
            bm.faces.new((vs[0], vs[1], vs[2], vs[3]))
            bm.faces.new((vs[5], vs[4], vs[7], vs[6]))
            bm.faces.new((vs[0], vs[4], vs[5], vs[1]))
            bm.faces.new((vs[3], vs[2], vs[6], vs[7]))
    add_merlons_line(bm, (-hw + 0.3, -hd + 0.35), (hw - 0.3, -hd + 0.35), wall_h)
    add_merlons_line(bm, (-hw + 0.3, hd - 0.35), (hw - 0.3, hd - 0.35), wall_h)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize(name, bm, (cx, cy, z0), mats["ashlar"], col, uv=0.16, rot=(0.0, 0.0, rot_z))


def add_vertical_qin_banner(name, cx, cy, z_top, w, h, rot_z, mats, col):
    bm = bmesh.new(); nx, ny = 6, 12; grid = []
    for iy in range(ny + 1):
        v = iy / ny; z = -v * h; row = []
        for ix in range(nx + 1):
            u = ix / nx; lx = (u - 0.5) * w
            row.append(bm.verts.new((lx, -0.10 * math.sin(v * math.pi * 2.0 + u) * v, z)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_{lib.next_idx()}")
    bm.to_mesh(mesh); bm.free()
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            uv_layer.data[li].uv = (co.x / w + 0.5, 1.0 + co.z / h)
    obj = bpy.data.objects.new(mesh.name, mesh)
    obj.location = (cx, cy, z_top); obj.rotation_euler = (0.0, 0.0, rot_z)
    obj.data.materials.append(mats["gold_banner"])
    for p in mesh.polygons:
        p.use_smooth = True
    col.objects.link(obj)


def add_wolf_smoke_column(name, cx, cy, z0, sx, sz, tilt_deg, mats, col, lcol, fire_scale=1.6, energy=45000.0):
    """Volumetric roaring beacon flame + billowing dark charcoal wolf-smoke plume + wind-swept embers."""
    lib.add_vol_fire_volume((cx, cy, z0 + fire_scale * 1.15), fire_scale * 1.3, fire_scale * 1.3, fire_scale * 2.5, mats["fire_big"], col)
    ld = bpy.data.lights.new(f"{name}_Light", type='POINT')
    ld.energy = energy; ld.color = (1.0, 0.36, 0.03); ld.shadow_soft_size = fire_scale * 1.1
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (cx, cy - fire_scale * 1.2, z0 + fire_scale * 1.4); lo.visible_glossy = False
    lcol.objects.link(lo)

    m_sm = lib.make_volumetric_smoke_plume(f"{name}_SmokeMat", density=1.35, color=(0.14, 0.16, 0.19))
    bm_sm = bmesh.new(); bmesh.ops.create_cube(bm_sm, size=2.0)
    for v in bm_sm.verts:
        v.co.z = (v.co.z + 1.0) * 0.5
    mesh_sm = bpy.data.meshes.new(f"{name}_SmokeMesh"); bm_sm.to_mesh(mesh_sm); bm_sm.free()
    obj_sm = bpy.data.objects.new(mesh_sm.name, mesh_sm)
    obj_sm.location = (cx + 1.0, cy, z0 + fire_scale * 1.4)
    obj_sm.scale = (sx, sx, sz)
    obj_sm.rotation_euler = (math.radians(-6), math.radians(tilt_deg), math.radians(-10))
    obj_sm.data.materials.append(m_sm)
    col.objects.link(obj_sm)


def make_feathered_waterfall_mat():
    m = bpy.data.materials.new("M04_v04_Waterfall")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.58, 0.72, 0.80, 1.0)
    bs.inputs["Roughness"].default_value = 0.24
    bs.inputs["Emission Color"].default_value = (0.42, 0.58, 0.68, 1.0)
    bs.inputs["Emission Strength"].default_value = 0.16
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    sub_x = nt.nodes.new("ShaderNodeMath"); sub_x.operation = 'SUBTRACT'; sub_x.inputs[1].default_value = 0.5
    abs_x = nt.nodes.new("ShaderNodeMath"); abs_x.operation = 'ABSOLUTE'
    map_x = nt.nodes.new("ShaderNodeMapRange"); map_x.inputs["From Min"].default_value = 0.10; map_x.inputs["From Max"].default_value = 0.48
    map_x.inputs["To Min"].default_value = 1.0; map_x.inputs["To Max"].default_value = 0.0; map_x.clamp = True
    nt.links.new(sep.outputs["X"], sub_x.inputs[0]); nt.links.new(sub_x.outputs["Value"], abs_x.inputs[0]); nt.links.new(abs_x.outputs["Value"], map_x.inputs["Value"])
    sub_z = nt.nodes.new("ShaderNodeMath"); sub_z.operation = 'SUBTRACT'; sub_z.inputs[1].default_value = 0.5
    abs_z = nt.nodes.new("ShaderNodeMath"); abs_z.operation = 'ABSOLUTE'
    map_z = nt.nodes.new("ShaderNodeMapRange"); map_z.inputs["From Min"].default_value = 0.18; map_z.inputs["From Max"].default_value = 0.49
    map_z.inputs["To Min"].default_value = 1.0; map_z.inputs["To Max"].default_value = 0.0; map_z.clamp = True
    nt.links.new(sep.outputs["Z"], sub_z.inputs[0]); nt.links.new(sub_z.outputs["Value"], abs_z.inputs[0]); nt.links.new(abs_z.outputs["Value"], map_z.inputs["Value"])
    em = nt.nodes.new("ShaderNodeMath"); em.operation = 'MULTIPLY'
    nt.links.new(map_x.outputs["Result"], em.inputs[0]); nt.links.new(map_z.outputs["Result"], em.inputs[1])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (16.0, 2.0, 1.4)
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 5.5; ns.inputs["Detail"].default_value = 8.0
    rm = nt.nodes.new("ShaderNodeValToRGB")
    rm.color_ramp.elements[0].position = 0.34; rm.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rm.color_ramp.elements[1].position = 0.80; rm.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"]); nt.links.new(ns.outputs["Fac"], rm.inputs["Fac"])
    fm = nt.nodes.new("ShaderNodeMath"); fm.operation = 'MULTIPLY'
    nt.links.new(em.outputs["Value"], fm.inputs[0]); nt.links.new(rm.outputs["Color"], fm.inputs[1])
    nt.links.new(fm.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1]); nt.links.new(bs.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def add_monumental_cross_valley_arch_bridge(name, p_start, p_end, width, mats, col):
    """Z21: Monumental single-arch stone viaduct spanning 178m across the deep Hangu Pass gorge."""
    bm = bmesh.new()
    ps, pe = Vector(p_start), Vector(p_end)
    span_vec = pe - ps
    L = span_vec.length
    ang_z = math.atan2(span_vec.y, span_vec.x)
    mid_xy = (ps + pe) * 0.5
    deck_z = max(ps.z, pe.z) + 2.0
    hw = width * 0.5

    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, deck_z - 1.2)) @ Matrix.Diagonal((L, width, 2.4, 1.0)))
    add_merlons_line(bm, (-L * 0.48, -hw + 0.35), (L * 0.48, -hw + 0.35), deck_z)
    add_merlons_line(bm, (-L * 0.48, hw - 0.35), (L * 0.48, hw - 0.35), deck_z)

    arch_r = 32.0
    spring_z = deck_z - 34.0
    segs = 28
    for i in range(segs):
        a0 = math.pi * (i / segs)
        a1 = math.pi * ((i + 1) / segs)
        x0, z0 = -math.cos(a0) * arch_r, spring_z + math.sin(a0) * arch_r
        x1, z1 = -math.cos(a1) * arch_r, spring_z + math.sin(a1) * arch_r
        vs = [
            bm.verts.new((x0, -hw, z0)), bm.verts.new((x1, -hw, z1)),
            bm.verts.new((x1, -hw, deck_z - 1.0)), bm.verts.new((x0, -hw, deck_z - 1.0)),
            bm.verts.new((x0, hw, z0)), bm.verts.new((x1, hw, z1)),
            bm.verts.new((x1, hw, deck_z - 1.0)), bm.verts.new((x0, hw, deck_z - 1.0)),
        ]
        bm.faces.new((vs[0], vs[1], vs[2], vs[3]))
        bm.faces.new((vs[5], vs[4], vs[7], vs[6]))
        bm.faces.new((vs[0], vs[4], vs[5], vs[1]))
        bm.faces.new((vs[3], vs[2], vs[6], vs[7]))

    for sx in (-arch_r - 4.0, arch_r + 4.0):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sx, 0, deck_z - 22.0)) @ Matrix.Diagonal((8.5, width + 1.8, 44.0, 1.0)))
    for sx in (-arch_r - 24.0, -arch_r - 44.0, arch_r + 24.0, arch_r + 44.0):
        if abs(sx) < L * 0.48:
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sx, 0, deck_z - 14.0)) @ Matrix.Diagonal((5.5, width + 0.8, 28.0, 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize(name, bm, (mid_xy.x, mid_xy.y, 0.0), mats["ashlar"], col, uv=0.14, rot=(0, 0, ang_z))


def add_cliff_plankway(name, pts, width, mats, col):
    bm_d = bmesh.new(); bm_p = bmesh.new()
    for i in range(len(pts) - 1):
        p0, p1 = Vector(pts[i]), Vector(pts[i + 1])
        seg = p1 - p0; L = seg.length
        if L < 0.5:
            continue
        mid = (p0 + p1) * 0.5
        ang_z = math.atan2(seg.y, seg.x) - math.pi * 0.5
        bmesh.ops.create_cube(bm_d, size=1.0, matrix=Matrix.Translation(mid) @ Matrix.Rotation(ang_z, 4, 'Z') @ Matrix.Diagonal((width, L + 0.6, 0.45, 1.0)))
        side_sign = 1.0 if mid.x < 0 else -1.0
        par_off = Vector((math.cos(ang_z) * (width * 0.46) * side_sign, math.sin(ang_z) * (width * 0.46) * side_sign, 0.68))
        bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Translation(mid + par_off) @ Matrix.Rotation(ang_z, 4, 'Z') @ Matrix.Diagonal((0.35, L + 0.6, 0.95, 1.0)))
        n_sup = max(2, int(L / 5.5))
        for k in range(n_sup):
            sp = p0.lerp(p1, (k + 0.5) / n_sup)
            bmesh.ops.create_cube(bm_d, size=1.0, matrix=Matrix.Translation(sp + Vector((-side_sign * 1.4, 0, -2.2))) @ Matrix.Rotation(ang_z, 4, 'Z') @ Matrix.Rotation(side_sign * 0.55, 4, 'Y') @ Matrix.Diagonal((0.42, 0.42, 5.4, 1.0)))
    lib.finalize(f"{name}_TimberDeck", bm_d, (0, 0, 0), mats["timber"], col, uv=0.5)
    lib.finalize(f"{name}_Parapet95cm", bm_p, (0, 0, 0), mats["monolith"], col, uv=0.5)


def build_terrain_and_water(mats, col):
    """200x240 high-density 460m x 560m sheer canyon terrain + 1.4km jagged Qinling peaks + wet Qin highway + stream."""
    nx, ny = 200, 240
    x0, x1 = -230.0, 230.0
    y0, y1 = -60.0, 500.0
    bm = bmesh.new(); grid = []
    for iy in range(ny + 1):
        y = y0 + (y1 - y0) * (iy / ny); row = []
        for ix in range(nx + 1):
            x = x0 + (x1 - x0) * (ix / nx)
            row.append(bm.verts.new((x, y, wlib.canyon_height(x, y))))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lib.finalize("M04_v04_SheerCanyonTerrain", bm, (0, 0, 0), mats["cliff"], col, uv=0.055, smooth=True)

    # Expansive 1.4km distant jagged Qinling mountains + eastern/western flank skirts sealing 100% of horizon!
    bm_bg = bmesh.new(); bnx, bny = 76, 48; bgrid = []
    for iy in range(bny + 1):
        y = 320.0 + 880.0 * (iy / bny); row = []
        for ix in range(bnx + 1):
            x = -820.0 + 1640.0 * (ix / bnx)
            ridge = (
                76.0 + 58.0 * math.sin(x * 0.0085 + 0.5) * math.cos(y * 0.007)
                + 34.0 * math.sin(x * 0.021 - y * 0.015)
                + 18.0 * math.cos(x * 0.042 + y * 0.032)
            )
            gap = 1.0 - 0.62 * math.exp(-((x - 18.0) / 115.0) ** 2) * math.exp(-((y - 520.0) / 135.0) ** 2)
            # Outside |x|>215, keep mountain ridge continuous down to y=320 so far-right/left horizons have ZERO sky gaps!
            flank = wlib._smoothstep(200.0, 260.0, abs(x))
            y_blend = max(wlib._smoothstep(475.0, 565.0, y), flank * wlib._smoothstep(320.0, 420.0, y))
            z = max(9.0, ridge * gap) * y_blend + 10.0 * (1.0 - y_blend)
            if abs(x) < 225.0 and y < 495.0:
                z = min(z, -8.0)
            row.append(bm_bg.verts.new((x, y, z)))
        bgrid.append(row)
    for iy in range(bny):
        for ix in range(bnx):
            bm_bg.faces.new((bgrid[iy][ix], bgrid[iy][ix + 1], bgrid[iy + 1][ix + 1], bgrid[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_bg, faces=bm_bg.faces)
    lib.finalize("M04_v04_DistantQinlingPeaks", bm_bg, (0, 0, 0), mats["cliff_far"], col, uv=0.018, smooth=True)

    # 560m S-Curved Wet Flagstone Qin Straight Road (continuous all the way through North Exit!)
    bm_r = bmesh.new(); steps = 180; rows = []
    for iy in range(steps + 1):
        y = -52.0 + 620.0 * (iy / steps)
        ax = wlib.canyon_axis_x(min(y, 500.0))
        hw = 7.2
        if y < 12.0:
            hw = 21.0
        elif 168.0 <= y <= 222.0:
            hw = 23.0
        elif 284.0 <= y <= 346.0:
            hw = 29.0
        elif y > 455.0:
            hw = 16.0
        zc = 0.0
        zc += 9.5 * (1.0 - wlib._smoothstep(-18.0, 42.0, y))
        zc += 2.0 * wlib._smoothstep(245.0, 315.0, y)
        zc += 8.5 * wlib._smoothstep(405.0, 442.0, y)
        zc += 3.5 * wlib._smoothstep(455.0, 500.0, y)
        zc += 0.16
        rows.append((bm_r.verts.new((ax - hw * 0.55, y, zc)), bm_r.verts.new((ax + hw, y, zc))))
    for iy in range(steps):
        bm_r.faces.new((rows[iy][0], rows[iy][1], rows[iy + 1][1], rows[iy + 1][0]))
    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    lib.finalize("M04_v04_QinStraightRoad", bm_r, (0, 0, 0), mats["road_wet"], col, uv=0.18)

    # Cold Mountain Stream Ribbon
    bm_w = bmesh.new(); wsteps = 84; wrows = []
    for iy in range(wsteps + 1):
        y = 18.0 + 258.0 * (iy / wsteps)
        ax = wlib.canyon_axis_x(y)
        sx = ax - 10.5 - 3.0 * math.sin(y * 0.025)
        wrows.append((bm_w.verts.new((sx - 5.8, y, -2.55)), bm_w.verts.new((sx + 5.8, y, -2.55))))
    for iy in range(wsteps):
        bm_w.faces.new((wrows[iy][0], wrows[iy][1], wrows[iy + 1][1], wrows[iy + 1][0]))
    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
    lib.finalize("M04_v04_ColdMountainStream", bm_w, (0, 0, 0), mats["water"], col)

    # Feathered Translucent East Cliff Waterfall (Z19)
    m_wf = make_feathered_waterfall_mat()
    bm_wf = bmesh.new()
    for iz in range(14):
        z0 = 3.0 + iz * 2.6; z1 = z0 + 2.65
        v0 = bm_wf.verts.new((66.0, 290.0, z0)); v1 = bm_wf.verts.new((66.0, 297.5, z0))
        v2 = bm_wf.verts.new((67.5, 297.5, z1)); v3 = bm_wf.verts.new((67.5, 290.0, z1))
        bm_wf.faces.new((v0, v1, v2, v3))
    lib.finalize("Z19_EastCliffWaterfall", bm_wf, (0, 0, 0), m_wf, col, smooth=True)


def build_all_7_zones_v04(mats, root_col, lcol):
    # ==================== P01: 关南秦驿大营与外关峡口 (Z01-Z04) ====================
    c1 = make_col("P01_SouthPass_Z01_Z04", root_col)
    x01 = wlib.canyon_axis_x(-18.0)
    lib.add_box("Z01_CampTerrace", x01 - 24, x01 + 24, -34, 2, 4.0, 9.5, mats["ashlar"], c1, 0.10)
    lib.add_parapet_ring("Z01_CampPar", x01 - 24, x01 + 24, -34, 2, 9.5, mats["monolith"], c1, merlon_step=2.4)
    add_qin_bastion_tower("Z01_TallyTowerW", x01 - 16, -16, 9.5, 9.5, 9.5, 8.5, mats, c1)
    add_qin_bastion_tower("Z01_TallyTowerE", x01 + 16, -16, 9.5, 9.5, 9.5, 8.5, mats, c1)
    # Central Qin Command Hall on South Camp terrace
    lib.add_box("Z01_HallCore", x01 - 7.0, x01 + 7.0, -28.0, -18.0, 9.5, 14.2, mats["timber"], c1, 0.04)
    lib.add_box("Z01_HallRoof", x01 - 9.0, x01 + 9.0, -30.0, -16.0, 14.2, 15.8, mats["monolith"], c1, 0.06)
    for bx, by in [(x01 - 10, -1), (x01 + 10, -1), (x01 - 10, -15), (x01 + 10, -15)]:
        lib.add_ding_brazier(bx, by, 9.5, mats, c1, lcol, scale=1.05, energy=4800.0, sparks=True, plinth=True)
    for fx, fy, fz in [(x01 - 16, -16, 19.0), (x01 + 16, -16, 19.0), (x01 - 12, 1, 10.5), (x01 + 12, 1, 10.5)]:
        lib.add_qin_banner(fx, fy, fz, 7.2, mats, c1, dir_sign=1.0, tilt_x=0.06, mat_key="banner")

    # Z02 Twin Stream Stone Bridges
    for by in (54.0, 82.0):
        xb = wlib.canyon_axis_x(by); ab = wlib.canyon_axis_angle(by)
        add_arch_gatewall(f"Z02_StreamBridge_{int(by)}", xb - 7.5, by, -4.5, 26.0, 7.5, 5.2, 8.5, 1.0, mats, c1, rot_z=ab)
        lib.add_ding_brazier(xb - 14.0, by - 3.0, 1.0, mats, c1, lcol, scale=0.78, energy=3200.0, sparks=True, plinth=False)
        lib.add_ding_brazier(xb - 1.0, by - 3.0, 1.0, mats, c1, lcol, scale=0.78, energy=3200.0, sparks=True, plinth=False)

    # Z03 Outer Blocking Pass Gatehouse + Twin Gate Towers (Y=125m)
    x03, y03 = wlib.canyon_axis_x(125.0), 125.0; ang03 = wlib.canyon_axis_angle(y03)
    add_arch_gatewall("Z03_OuterPassGate", x03, y03, 0.0, 58.0, 8.5, 13.0, 10.5, 4.8, mats, c1, rot_z=ang03)
    add_qin_bastion_tower("Z03_GateTwW", x03 - 10.5, y03, 0.0, 9.5, 10.5, 19.5, mats, c1, rot_z=ang03)
    add_qin_bastion_tower("Z03_GateTwE", x03 + 10.5, y03, 0.0, 9.5, 10.5, 19.5, mats, c1, rot_z=ang03)
    lib.add_qin_banner(x03 - 10.5, y03, 20.5, 7.5, mats, c1, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
    lib.add_qin_banner(x03 + 10.5, y03, 20.5, 7.5, mats, c1, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
    lib.add_ding_brazier(x03 - 9.5, y03 - 7.5, 0.2, mats, c1, lcol, scale=0.95, energy=4200.0, sparks=True, plinth=True)
    lib.add_ding_brazier(x03 + 9.5, y03 - 7.5, 0.2, mats, c1, lcol, scale=0.95, energy=4200.0, sparks=True, plinth=True)

    # ==================== P02: 狭谷中段·传声双阙与过街石拱桥 (Z05-Z08) ====================
    c2 = make_col("P02_MidTwinQue_Z05_Z08", root_col)
    x05, y05 = wlib.canyon_axis_x(195.0), 195.0; ang05 = wlib.canyon_axis_angle(y05)
    for sgn, nm in [(-1, "West"), (1, "East")]:
        qx = x05 + sgn * 16.5
        add_qin_bastion_tower(f"Z05_{nm}QueBase", qx, y05, 0.0, 12.5, 12.5, 16.5, mats, c2, rot_z=ang05)
        add_qin_bastion_tower(f"Z05_{nm}QueTop", qx, y05, 16.5, 8.2, 8.2, 6.2, mats, c2, rot_z=ang05)
        # Inward-facing bronze acoustic horn + south-facing acoustic horn (proper verified scale!)
        lib.add_bronze_horn(qx - sgn * 3.8, y05, 19.6, -sgn, 0.98, ang05, math.radians(5.0), mats, c2)
        lib.add_bronze_horn(qx, y05 - 5.2, 19.2, -1.0, 0.85, -math.pi * 0.5 + ang05, math.radians(4.0), mats, c2)
        add_vertical_qin_banner(f"Z05_{nm}VertFlag", qx, y05 - 6.3, 14.5, 2.5, 6.8, ang05, mats, c2)
        lib.add_qin_banner(qx, y05, 23.6, 8.2, mats, c2, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
    # Overpass Viaduct Arch Bridge behind Twin Que
    add_arch_gatewall("Z05_OverpassArchBridge", x05, y05 + 10.0, 0.0, 32.0, 5.8, 14.0, 14.5, 5.0, mats, c2, rot_z=ang05)
    for dy in (-18.0, -4.0, 12.0):
        lib.add_ding_brazier(x05 - 9.5, y05 + dy, 0.2, mats, c2, lcol, scale=0.95, energy=4400.0, sparks=True, plinth=True)
        lib.add_ding_brazier(x05 + 9.5, y05 + dy, 0.2, mats, c2, lcol, scale=0.95, energy=4400.0, sparks=True, plinth=True)
    # Z06 West Law Hall & Z07 East Bronze Forge Cave with molten fire glow
    add_qin_bastion_tower("Z06_WestLawHall", x05 - 36, y05 - 6, 4.0, 15.0, 22.0, 10.5, mats, c2)
    add_qin_bastion_tower("Z07_EastFoundryHall", x05 + 36, y05 - 6, 4.0, 15.0, 22.0, 10.5, mats, c2)
    lib.add_vol_fire_volume((x05 + 27, y05 - 6, 6.2), 2.2, 2.2, 3.8, mats["fire_big"], c2)
    ld_fg = bpy.data.lights.new("Z07_ForgeGlow", type='POINT')
    ld_fg.energy = 26000.0; ld_fg.color = (1.0, 0.36, 0.03); ld_fg.shadow_soft_size = 2.0
    lo_fg = bpy.data.objects.new(ld_fg.name, ld_fg); lo_fg.location = (x05 + 25, y05 - 6, 7.5); lo_fg.visible_glossy = False
    lcol.objects.link(lo_fg)
    # Z08 Mid Stone Bridge
    x08, y08 = wlib.canyon_axis_x(252.0), 252.0
    lib.add_box("Z08_MidStoneBridge", x08 - 30, x08 + 30, y08 - 6, y08 + 6, -3.0, 2.5, mats["ashlar"], c2, 0.08)

    # ==================== P03: 西绝壁栈道群与西脊烽燧链 (Z09-Z14) ====================
    c3 = make_col("P03_WestCliffRidge_Z09_Z14", root_col)
    w_pts = [(-24, 130, 16.0), (-26, 175, 17.5), (-32, 225, 19.0), (-44, 275, 21.0), (-54, 325, 23.0), (-58, 365, 25.0)]
    add_cliff_plankway("Z09_West180mPlank", w_pts, 4.2, mats, c3)
    for px, py, pz in w_pts[::2]:
        lib.add_ding_brazier(px + 1.4, py, pz + 0.3, mats, c3, lcol, scale=0.62, energy=2600.0, sparks=True, plinth=False)
    bm_sh = bmesh.new()
    bmesh.ops.create_cone(bm_sh, cap_ends=True, segments=24, radius1=9.5, radius2=9.0, depth=46.0)
    lib.finalize("Z11_WestSpiralShaft", bm_sh, (-62, 355, 22.0), mats["ashlar"], c3, uv=0.15, smooth=True)
    add_qin_bastion_tower("Z13_MegaHornTerrace", -115, 352, 36.0, 22.0, 20.0, 9.5, mats, c3)
    lib.add_bronze_horn(-111, 352, 48.2, 1.0, 1.55, math.radians(-18), math.radians(20), mats, c3)
    lib.add_ding_brazier(-106, 344, 46.2, mats, c3, lcol, scale=1.0, energy=5200.0, sparks=True, plinth=True)
    add_qin_bastion_tower("Z14_WestSubBeaconBase", -86, 388, 42.0, 17.0, 17.0, 6.5, mats, c3, mat_key="ashlar")
    add_qin_bastion_tower("Z14_WestSubBeaconLoess", -86, 388, 48.5, 15.2, 15.2, 7.5, mats, c3, mat_key="rammed_earth")
    add_wolf_smoke_column("Z14_WestSmoke", -86, 388, 56.8, 7.5, 28.0, 36.0, mats, c3, lcol, fire_scale=1.35, energy=42000.0)
    lib.add_qin_banner(-81, 382, 57.0, 7.8, mats, c3, dir_sign=1.0, tilt_x=0.06, mat_key="banner")

    # ==================== P04: 函谷核心雄关大瓮城与主更鼓重台 (Z15-Z18) ====================
    c4 = make_col("P04_MainPassBarbican_Z15_Z18", root_col)
    x15, y15 = wlib.canyon_axis_x(315.0), 315.0
    add_arch_gatewall("Z15_BarbicanSouthGate", x15, y15 - 32, 2.0, 74.0, 7.5, 14.5, 12.0, 5.5, mats, c4)
    for sx in (-37.0, 37.0):
        bm_sw = bmesh.new()
        bmesh.ops.create_cube(bm_sw, size=1.0, matrix=Matrix.Translation((0, 0, 7.25)) @ Matrix.Diagonal((6.0, 68.0, 14.5, 1.0)))
        add_merlons_line(bm_sw, (-2.6, -34.0), (-2.6, 34.0), 14.5)
        add_merlons_line(bm_sw, (2.6, -34.0), (2.6, 34.0), 14.5)
        lib.finalize(f"Z15_BarbicanSideWall_{int(sx)}", bm_sw, (x15 + sx, y15 + 2.0, 2.0), mats["ashlar"], c4, uv=0.16)
    for sx in (-37.0, 37.0):
        for sy in (-32.0, 26.0):
            add_qin_bastion_tower(f"Z15_CornerBastion_{int(sx)}_{int(sy)}", x15 + sx, y15 + sy, 2.0, 11.5, 11.5, 18.0, mats, c4)
            lib.add_qin_banner(x15 + sx, y15 + sy, 21.0, 8.0, mats, c4, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
    # Crossed Bronze Acoustic Guide Channels in Barbican Courtyard
    lib.add_box("Z15_CrossNS", x15 - 1.4, x15 + 1.4, y15 - 26, y15 + 32, 2.08, 2.26, mats["verdigris"], c4, 0.02)
    lib.add_box("Z15_CrossEW", x15 - 28, x15 + 28, y15 - 1.4, y15 + 1.4, 2.08, 2.26, mats["verdigris"], c4, 0.02)
    for bx in (-22.0, 22.0):
        for by in (-18.0, 4.0, 20.0):
            lib.add_ding_brazier(x15 + bx, y15 + by, 2.2, mats, c4, lcol, scale=1.05, energy=5200.0, sparks=True, plinth=True)

    # Z17 HERO CENTERPIECE: Hangu Main Pass Gatehouse + Colonnaded Qin Drum Pavilion + Colossal War Drum!
    x17, y17 = wlib.canyon_axis_x(380.0), 380.0
    add_arch_gatewall("Z17_MainFortressBase", x17, y17, 2.0, 82.0, 24.0, 22.0, 14.0, 7.5, mats, c4)
    lib.add_box("Z17_GiantIronGate", x17 - 7.0, x17 + 7.0, y17 - 1.5, y17 + 1.5, 2.2, 16.0, mats["iron"], c4, 0.05)
    add_qin_bastion_tower("Z17_GrandDrumPlinth1", x17, y17, 24.0, 42.0, 22.0, 8.5, mats, c4)
    add_qin_bastion_tower("Z17_GrandDrumPlinth2", x17, y17, 32.5, 26.0, 16.0, 6.2, mats, c4)
    # Colonnaded Qin Timber Drum Pavilion (straight lintels, ZERO curved eaves)
    for px in (-10.5, -5.5, 5.5, 10.5):
        lib.add_box(f"Z17_PavColF_{px}", x17 + px - 0.55, x17 + px + 0.55, y17 - 6.8, y17 - 5.7, 38.7, 45.2, mats["timber"], c4, 0.03)
        lib.add_box(f"Z17_PavColB_{px}", x17 + px - 0.55, x17 + px + 0.55, y17 + 5.7, y17 + 6.8, 38.7, 45.2, mats["timber"], c4, 0.03)
    lib.add_box("Z17_PavDeck", x17 - 13.5, x17 + 13.5, y17 - 8.2, y17 + 8.2, 45.2, 46.6, mats["monolith_light"], c4, 0.06)
    lib.add_parapet_ring("Z17_PavPar", x17 - 13.2, x17 + 13.2, y17 - 8.0, y17 + 8.0, 46.6, mats["monolith"], c4, merlon_step=2.0)
    # Colossal Film-AAA Qin War Drum (radius=5.2m) crowning the main pass at z=46.6m!
    lib.add_qin_war_drum(x17, y17 - 1.0, 46.6, 5.2, mats, c4, rot_z=0.0)
    add_qin_bastion_tower("Z17_FlankQueW", x17 - 32.0, y17, 16.0, 13.5, 15.5, 17.5, mats, c4)
    add_qin_bastion_tower("Z17_FlankQueE", x17 + 32.0, y17, 16.0, 13.5, 15.5, 17.5, mats, c4)
    for bx in (-10.0, 10.0):
        lib.add_ding_brazier(x17 + bx, y17 - 6.0, 46.8, mats, c4, lcol, scale=1.2, energy=6800.0, sparks=True, plinth=True)
        lib.add_qin_banner(x17 + bx * 1.25, y17 - 6.8, 47.2, 9.5, mats, c4, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
    lib.add_qin_banner(x17 - 32.0, y17, 34.5, 9.0, mats, c4, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
    lib.add_qin_banner(x17 + 32.0, y17, 34.5, 9.0, mats, c4, dir_sign=1.0, tilt_x=0.06, mat_key="banner")

    # ==================== P05: 东脊盘山秦长城、跨谷大拱桥与 +76m 最高主烽燧 (Z19-Z23) ====================
    c5 = make_col("P05_EastRidgeBeacon_Z19_Z23", root_col)
    wall_pts = [(56, 200), (66, 245), (72, 290), (82, 335), (96, 375), (120, 400), (142, 415)]
    for i in range(len(wall_pts) - 1):
        wx0, wy0 = wall_pts[i]; wx1, wy1 = wall_pts[i + 1]
        wz0, wz1 = wlib.canyon_height(wx0, wy0), wlib.canyon_height(wx1, wy1)
        seg = Vector((wx1 - wx0, wy1 - wy0, wz1 - wz0)); L = seg.length
        ang_z = math.atan2(seg.y, seg.x) - math.pi * 0.5
        mid = Vector(((wx0 + wx1) * 0.5, (wy0 + wy1) * 0.5, (wz0 + wz1) * 0.5 + 3.5))
        bm_w = bmesh.new()
        bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Diagonal((5.5, L + 2.0, 12.0, 1.0)))
        add_merlons_line(bm_w, (-2.3, -L * 0.5), (-2.3, L * 0.5), 6.0)
        add_merlons_line(bm_w, (2.3, -L * 0.5), (2.3, L * 0.5), 6.0)
        lib.finalize(f"Z20_QinGreatWallSeg_{i}", bm_w, mid, mats["ashlar"], c5, uv=0.15, rot=(0, 0, ang_z))
        add_qin_bastion_tower(f"Z20_WallBastion_{i}", wx0, wy0, wz0 - 1.5, 11.5, 11.5, 13.0, mats, c5)
        lib.add_qin_banner(wx0, wy0, wz0 + 12.6, 8.2, mats, c5, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
        lib.add_ding_brazier(wx0 - 3.5, wy0 - 3.5, wz0 + 12.2, mats, c5, lcol, scale=0.85, energy=4200.0, sparks=True, plinth=False)

    # Z21 Monumental High Single-Arch Cross-Valley Stone Bridge
    add_monumental_cross_valley_arch_bridge("Z21_MonumentalCrossValleyArchBridge", (-80.0, 388.0, 50.0), (98.0, 385.0, 52.0), 6.2, mats, c5)
    for bx in (-46, -18, 18, 46):
        lib.add_qin_banner(bx, 386.5, 54.5, 7.6, mats, c5, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
        lib.add_ding_brazier(bx, 383.8, 54.2, mats, c5, lcol, scale=0.82, energy=3600.0, sparks=True, plinth=False)

    # Z22 Fuel Terrace & Z23 Highest Summit Main Beacon Fortress (+76m) with Roaring Fire & Sweeping Dark Wolf-Smoke!
    add_qin_bastion_tower("Z22_FuelTerrace", 106, 385, 45.0, 20.0, 18.0, 9.0, mats, c5)
    add_qin_bastion_tower("Z23_MainBeaconBase", 142, 415, 53.0, 26.0, 26.0, 11.5, mats, c5, mat_key="ashlar")
    add_qin_bastion_tower("Z23_MainBeaconLoess", 142, 415, 64.5, 20.5, 20.5, 7.5, mats, c5, mat_key="rammed_earth")
    add_qin_bastion_tower("Z23_MainBeaconTop", 142, 415, 72.0, 13.5, 13.5, 5.5, mats, c5, mat_key="ashlar")
    add_wolf_smoke_column("Z23_SUMMIT_WOLFSMOKE", 142, 415, 78.2, 16.0, 56.0, 42.0, mats, c5, lcol, fire_scale=2.5, energy=120000.0)
    for fx, fy in [(136, 409), (148, 409), (136, 421), (148, 421)]:
        lib.add_qin_banner(fx, fy, 78.2, 8.8, mats, c5, dir_sign=1.0, tilt_x=0.06, mat_key="banner")

    # ==================== P06: 关北望秦大阙与黑铁封关巨闸 (Z24-Z25) ====================
    c6 = make_col("P06_NorthExit_Z24_Z25", root_col)
    x24, y24 = wlib.canyon_axis_x(438.0), 438.0
    add_arch_gatewall("Z24_NorthExitGate", x24, y24, 9.0, 62.0, 10.0, 15.0, 13.0, 5.8, mats, c6)
    add_qin_bastion_tower("Z24_NorthQueW", x24 - 16, y24, 9.0, 12.5, 12.5, 22.0, mats, c6)
    add_qin_bastion_tower("Z24_NorthQueE", x24 + 16, y24, 9.0, 12.5, 12.5, 22.0, mats, c6)
    # Spiked black-iron portcullis inside North Exit Gate!
    bm_pt = bmesh.new()
    for ix in range(-5, 6):
        bmesh.ops.create_cube(bm_pt, size=1.0, matrix=Matrix.Translation((x24 + ix * 1.15, y24, 17.5)) @ Matrix.Diagonal((0.20, 0.24, 5.2, 1.0)))
        bmesh.ops.create_cone(bm_pt, cap_ends=True, segments=6, radius1=0.22, radius2=0.02, depth=1.2,
                              matrix=Matrix.Translation((x24 + ix * 1.15, y24, 14.3)) @ Matrix.Rotation(math.pi, 4, 'X'))
    for iz in (15.2, 16.8, 18.4):
        bmesh.ops.create_cube(bm_pt, size=1.0, matrix=Matrix.Translation((x24, y24, iz)) @ Matrix.Diagonal((12.6, 0.28, 0.22, 1.0)))
    lib.finalize("Z24_SpikedIronPortcullis", bm_pt, (0, 0, 0), mats["iron"], c6, uv=1.0)
    add_vertical_qin_banner("Z24_VertFlagW", x24 - 16, y24 - 6.4, 24.0, 2.4, 6.2, 0.0, mats, c6)
    add_vertical_qin_banner("Z24_VertFlagE", x24 + 16, y24 - 6.4, 24.0, 2.4, 6.2, 0.0, mats, c6)
    lib.add_ding_brazier(x24 - 8.5, y24 - 8.0, 9.2, mats, c6, lcol, scale=1.0, energy=4400.0, sparks=True, plinth=True)
    lib.add_ding_brazier(x24 + 8.5, y24 - 8.0, 9.2, mats, c6, lcol, scale=1.0, energy=4400.0, sparks=True, plinth=True)
    # Z25 Distant Outer Northern Hill Beacons with Wolf-Smoke
    for bidx, (bx, by, bz) in enumerate([(x24 + 54, 498, 18.0), (x24 - 62, 515, 22.0)]):
        add_qin_bastion_tower(f"Z25_OuterBeacon_{bidx}", bx, by, bz, 11.5, 11.5, 13.0, mats, c6)
        add_wolf_smoke_column(f"Z25_Smoke_{bidx}", bx, by, bz + 14.2, 8.0, 32.0, 38.0, mats, c6, lcol, fire_scale=1.4, energy=36000.0)

    # ==================== P07: 东绝壁 170m 快撤悬栈与谷底青铜逃生水闸 (Z26-Z28) ====================
    c7 = make_col("P07_ExtractionShortcuts_Z26_Z28", root_col)
    e_pts = [(44, 355, 22.0), (54, 305, 20.0), (52, 250, 18.0), (46, 195, 15.5), (36, 145, 12.0)]
    add_cliff_plankway("Z27_East170mEscapePlank", e_pts, 4.2, mats, c7)
    for px, py, pz in e_pts[::2]:
        lib.add_ding_brazier(px - 1.4, py, pz + 0.3, mats, c7, lcol, scale=0.62, energy=2600.0, sparks=True, plinth=False)
    # Z28 South Gorge Vaulted Escape Water-Gate spanning stream
    x28 = wlib.canyon_axis_x(35.0) - 10.5
    add_arch_gatewall("Z28_SouthEscapeWaterGate", x28, 35.0, -3.0, 18.0, 5.0, 8.5, 8.5, 1.8, mats, c7)

    # Garrison Formations & Patrols along key camera avenues for authentic 1.8m human scale!
    g_col = make_col("03_QinGarrisonPatrols", root_col)
    for gx, gy, gz, rot in [
        (x01 - 4.0, -4.0, 9.5, 0), (x01 + 4.0, -4.0, 9.5, 0), (x01, 4.0, 8.8, 10),
        (x05 - 5.0, 182.0, 0.2, 0), (x05 + 5.0, 182.0, 0.2, 0), (x05 - 2.0, 205.0, 0.2, 5), (x05 + 3.0, 210.0, 0.2, -5),
        (x15 - 8.0, 310.0, 2.2, 0), (x15 + 8.0, 310.0, 2.2, 0), (x15 - 3.0, 330.0, 2.2, 0), (x15 + 3.0, 330.0, 2.2, 0),
        (x17 - 5.5, 376.0, 46.6, 0), (x17 + 5.5, 376.0, 46.6, 0),
        (x24 - 4.5, 426.0, 9.2, 0), (x24 + 4.5, 426.0, 9.2, 0),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, g_col, pose="halberd", rot_z=math.radians(rot))


def render_vista(scene, name, loc, target, lens, out_jpg):
    cam_d = bpy.data.cameras.new(name)
    cam_d.lens = lens
    cam_d.clip_start = 0.5
    cam_d.clip_end = 2800.0
    cam_o = bpy.data.objects.new(name, cam_d)
    cam_o.location = loc
    cam_o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    scene.render.filepath = out_jpg
    bpy.ops.render.render(write_still=True)


def main():
    scene, root_col, lcol = lib.init_cycles_scene(samples=112, exposure=0.28)
    lib.setup_outdoor_atmosphere(
        scene, style="stormy", sun_rot=(40, -18, -26), sun_energy=2.5,
        mist_center=(10.0, 240.0, 28.0), mist_size=(540.0, 720.0, 170.0),
        mist_density=0.0012, mist_y_fade=False
    )
    mats = lib.make_standard_palette()
    mats["rammed_earth"] = lib.make_qin_stone(
        "M04_v04_RammedLoess", "clay_plaster", uv_scale=0.14, val=0.52, sat=0.50,
        tint_rgb=(0.80, 0.66, 0.46), bump_str=0.95, ao_fac=0.72, streak_fac=0.45
    )

    terrain_col = make_col("00_v04_SheerCanyonTerrain", root_col)
    zones_col = make_col("01_All_7_Zones_28_Landmarks", root_col)

    build_terrain_and_water(mats, terrain_col)
    build_all_7_zones_v04(mats, zones_col, lcol)

    # Save master unified Film-AAA .blend (packed textures)
    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    blend_path = os.path.join(OUT_DIR, "M04_Master_World_FilmAAA_v04.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[M04 v04] Saved unified Film-AAA master world: {blend_path}")

    # Render 6 Epic Master-World Verification Vistas!
    x01 = wlib.canyon_axis_x(-14.0)
    x05 = wlib.canyon_axis_x(195.0)
    x24 = wlib.canyon_axis_x(438.0)
    vistas = [
        ("Cam_v04_01_BirdEye", (-58.0, -120.0, 128.0), (16.0, 275.0, 28.0), 25.0, "01_v04_Epic_BirdEye_FullPass.jpg"),
        ("Cam_v04_02_SouthCamp", (x01 - 16.0, -24.0, 24.0), (wlib.canyon_axis_x(125.0), 125.0, 8.0), 24.0, "02_v04_SouthCamp_To_OuterGate.jpg"),
        ("Cam_v04_03_TwinQue", (x05 - 1.5, 162.0, 6.2), (wlib.canyon_axis_x(380.0), 380.0, 32.0), 23.0, "03_v04_TwinQue_To_MainDrumGate.jpg"),
        ("Cam_v04_04_WestCliff", (26.0, 255.0, 44.0), (-32.0, 378.0, 38.0), 22.0, "04_v04_WestCliff_Plankway_BeaconChain.jpg"),
        ("Cam_v04_05_EastRidge", (28.0, 248.0, 88.0), (105.0, 396.0, 54.0), 24.0, "05_v04_EastRidge_GreatWall_To_SummitBeacon.jpg"),
        ("Cam_v04_06_NorthExit", (x24, 404.0, 20.5), (x24 + 8.0, 520.0, 16.0), 23.0, "06_v04_NorthGate_To_QinPlains.jpg"),
    ]
    only_arg = None
    if "--only" in sys.argv:
        only_arg = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    for cname, loc, tgt, lens, fname in vistas:
        if only_arg and fname[:2] not in only_arg:
            continue
        render_vista(scene, cname, loc, tgt, lens, os.path.join(OUT_DIR, fname))
        print(f"[M04 v04] Rendered: {fname}")
    print("[M04 v04] All 6 Master-World Film-AAA vistas complete!")


if __name__ == "__main__":
    main()
