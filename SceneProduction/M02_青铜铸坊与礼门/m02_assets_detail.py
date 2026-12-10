# -*- coding: utf-8 -*-
"""
M02 青铜铸坊与礼门 · v2 电影级 3A 高精周代资产构件库（细节精度拉满五档！）
新增/全面重制：
- add_aaa_thatch_roof: 真三维层叠茅草束 + 参差垂草檐口 + 密排椽木 + 顶部压风圆木杆
- add_aaa_willow_tree: 真分枝弯曲树干 + 多级树枝 + 细密垂柳/苍松叶簇（绝无球体树）
- add_reed_clumps: 河岸成片芦苇与荒草丛
- add_natural_boulders: 雕刻级天然凹凸河岸乱石堆
- add_smoke_plume: 局部有限体积飘烟柱（绝不挡天光，真实升腾黑烟与河面水雾）
- add_wooden_cart: 真实 12 辐条木大车轮 + 车厢铜锭与麻袋
- add_bronze_ding_brazier: 层次跃动真火焰舌 + 暖光
- add_xun_with_holes: 真实带吹口/音孔的多色周代红陶/灰陶埙
"""
import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix
import m02_zhou_pbr_lib as lib

def add_extra_materials(mats):
    # 粗糙干黄褐层叠茅草
    m_th = bpy.data.materials.new("M02_Zhou_Thatch")
    m_th.use_nodes = True
    nt = m_th.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.5, 14.0, 2.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 24.0
    ns.inputs["Detail"].default_value = 14.0
    ns.inputs["Roughness"].default_value = 0.88
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.22
    cr.color_ramp.elements[0].color = (0.14, 0.11, 0.06, 1.0)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = (0.36, 0.29, 0.17, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.96
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.95
    nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["thatch"] = m_th

    # 红陶与灰陶双色（陶埙/陶罐）
    for key, col_rgb in (("terracotta", (0.38, 0.19, 0.11, 1.0)), ("gray_clay", (0.20, 0.19, 0.17, 1.0))):
        mc = bpy.data.materials.new(f"M02_Zhou_{key}")
        mc.use_nodes = True
        b = mc.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = col_rgb
        b.inputs["Roughness"].default_value = 0.80
        mats[key] = mc

    # 炭黑孔洞（陶埙音孔/窑洞深处）
    m_dk = bpy.data.materials.new("M02_Zhou_DarkVoid")
    m_dk.use_nodes = True
    m_dk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.015, 0.012, 0.01, 1.0)
    m_dk.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    mats["dark_void"] = m_dk

    # 红绿锈青铜锭
    m_ing = bpy.data.materials.new("M02_Zhou_CopperIngot")
    m_ing.use_nodes = True
    nt = m_ing.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 14.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.35
    cr.color_ramp.elements[0].color = (0.16, 0.30, 0.23, 1.0)
    cr.color_ramp.elements[1].position = 0.62
    cr.color_ramp.elements[1].color = (0.48, 0.24, 0.14, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.78
    bsdf.inputs["Roughness"].default_value = 0.45
    mats["copper_ingot"] = m_ing

    # 麻绳/麻袋
    m_rp = bpy.data.materials.new("M02_Zhou_HempRope")
    m_rp.use_nodes = True
    m_rp.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.40, 0.32, 0.20, 1.0)
    m_rp.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    mats["rope"] = m_rp

    # 局部柔和体积黑烟 & 白雾（仅用于局部有限体积网格，绝不挡天光！）
    for key, col_rgb, dens in (("smoke_dark", (0.14, 0.15, 0.16), 0.14), ("mist_white", (0.72, 0.76, 0.78), 0.055)):
        ms = bpy.data.materials.new(f"M02_Zhou_{key}")
        ms.use_nodes = True
        nt = ms.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        vol = nt.nodes.new("ShaderNodeVolumePrincipled")
        vol.inputs["Color"].default_value = (*col_rgb, 1.0)
        vol.inputs["Anisotropy"].default_value = 0.4
        tc = nt.nodes.new("ShaderNodeTexCoord")
        grad = nt.nodes.new("ShaderNodeTexGradient")
        grad.gradient_type = 'SPHERICAL'
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
        mp.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 3.2
        ns.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        mul1 = nt.nodes.new("ShaderNodeMath"); mul1.operation = 'MULTIPLY'
        nt.links.new(grad.outputs["Fac"], mul1.inputs[0])
        nt.links.new(ns.outputs["Fac"], mul1.inputs[1])
        mul2 = nt.nodes.new("ShaderNodeMath"); mul2.operation = 'MULTIPLY'
        mul2.inputs[1].default_value = dens
        nt.links.new(mul1.outputs["Value"], mul2.inputs[0])
        nt.links.new(mul2.outputs["Value"], vol.inputs["Density"])
        nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
        mats[key] = ms

    return mats

def add_point_light(name, loc, energy, color, radius, col):
    ld = bpy.data.lights.new(name, type='POINT')
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    col.objects.link(lo)
    return lo

def add_smoke_plume(name, x, y, z_start, h, r_base, drift_x, mats, col, mat_key="smoke_dark"):
    """局部有限体积飘烟柱（由 5 团柔和渐散体积云组成，绝不阻挡天光）"""
    for i in range(5):
        t = i / 4.0
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r_base * (1.0 + t * 1.45))
        lib.finalize(f"{name}_Puff_{i}", bm, (x + drift_x * t, y + t * 1.5, z_start + h * t), mats[mat_key], col, smooth=True)

def add_stone_masonry_wall(name, x1, x2, y1, y2, z1, z2, mat, col, seed=1, block_w=0.90, block_h=0.48):
    rng = random.Random(seed)
    bm = bmesh.new()
    dx, dy, dz = abs(x2 - x1), abs(y2 - y1), abs(z2 - z1)
    along_x = dx >= dy
    length = dx if along_x else dy
    thick = dy if along_x else dx
    rows = max(1, int(round(dz / block_h)))
    rh = dz / rows
    for r in range(rows):
        rz1 = z1 + r * rh
        rz2 = rz1 + rh - 0.025
        offset = (block_w * 0.5) if (r % 2 == 1) else 0.0
        pos = -offset
        while pos < length:
            bw = block_w * rng.uniform(0.75, 1.25)
            p1 = max(0.0, pos)
            p2 = min(length, pos + bw - 0.025)
            pos += bw
            if p2 - p1 < 0.16:
                continue
            jit = rng.uniform(-0.045, 0.055)
            if along_x:
                cx, cy, cz = x1 + (p1 + p2) * 0.5, (y1 + y2) * 0.5 + jit, (rz1 + rz2) * 0.5
                sx, sy, sz = p2 - p1, thick + rng.uniform(-0.03, 0.07), rz2 - rz1
            else:
                cx, cy, cz = (x1 + x2) * 0.5 + jit, y1 + (p1 + p2) * 0.5, (rz1 + rz2) * 0.5
                sx, sy, sz = thick + rng.uniform(-0.03, 0.07), p2 - p1, rz2 - rz1
            m_mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
            bmesh.ops.create_cube(bm, size=1.0, matrix=m_mat)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.038, segments=1, affect='EDGES', clamp_overlap=True)
    return lib.finalize(name, bm, (0, 0, 0), mat, col, uv=0.38)

def add_natural_boulders(name, points, mats, col, seed=1):
    """雕刻级天然河岸乱石堆（不规则多面凹凹凸凸）"""
    rng = random.Random(seed)
    bm = bmesh.new()
    for (bx, by, bz, r) in points:
        res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
        sx, sy, sz = rng.uniform(0.9, 1.4), rng.uniform(0.8, 1.3), rng.uniform(0.45, 0.85)
        for v in res['verts']:
            v.co.x *= sx
            v.co.y *= sy
            v.co.z *= sz
            v.co += Vector((rng.uniform(-0.18, 0.18), rng.uniform(-0.18, 0.18), rng.uniform(-0.12, 0.12))) * r
            v.co += Vector((bx, by, bz))
    return lib.finalize(name, bm, (0, 0, 0), mats["limestone"], col, uv=0.45, smooth=False)

def add_reed_clumps(name, points, mats, col, seed=1):
    """河岸成片芦苇与荒草丛（密集细长草叶，极大增强写实自然边缘！）"""
    rng = random.Random(seed)
    bm = bmesh.new()
    for (cx, cy, cz, cnt, h_avg) in points:
        for _ in range(cnt):
            ox = cx + rng.uniform(-0.75, 0.75)
            oy = cy + rng.uniform(-0.75, 0.75)
            h = h_avg * rng.uniform(0.65, 1.35)
            ang = rng.uniform(0, math.tau)
            lean = rng.uniform(0.08, 0.35)
            w = 0.045
            dx, dy = math.cos(ang) * w, math.sin(ang) * w
            lx, ly = math.cos(ang + 1.2) * lean, math.sin(ang + 1.2) * lean
            v0 = bm.verts.new((ox - dx, oy - dy, cz))
            v1 = bm.verts.new((ox + dx, oy + dy, cz))
            v2 = bm.verts.new((ox + lx, oy + ly, cz + h))
            bm.faces.new((v0, v1, v2))
    return lib.finalize(name, bm, (0, 0, 0), mats["foliage"], col, uv=0.5)

def add_aaa_willow_tree(name, x, y, z, scale, mats, col, seed=1):
    """电影级真分枝垂柳/古松：弯曲主干 + 6根主枝 + 数十条细垂枝与零散叶簇（零球体塑料感！）"""
    rng = random.Random(seed)
    # 1. 弯曲主干 + 主枝
    bm_t = bmesh.new()
    h_trunk = 4.2 * scale
    segs = 6
    prev = Vector((0, 0, 0))
    for i in range(segs):
        t0, t1 = i / segs, (i + 1) / segs
        nxt = Vector((math.sin(t1 * 1.4) * 0.45 * scale, math.cos(t1 * 1.1) * 0.25 * scale, h_trunk * t1))
        mid = (prev + nxt) * 0.5
        dvec = nxt - prev
        r0 = (0.32 - 0.16 * t0) * scale
        r1 = (0.32 - 0.16 * t1) * scale
        rot_q = Vector((0, 0, 1)).rotation_difference(dvec.normalized())
        m = Matrix.Translation(mid) @ rot_q.to_matrix().to_4x4()
        bmesh.ops.create_cone(bm_t, cap_ends=True, segments=7, radius1=r0, radius2=r1, depth=dvec.length * 1.05, matrix=m)
        prev = nxt
    top = prev
    branch_tips = []
    for b in range(7):
        ang = b * math.tau / 7.0 + rng.uniform(-0.25, 0.25)
        blen = rng.uniform(2.2, 3.6) * scale
        tip = top + Vector((math.cos(ang) * blen, math.sin(ang) * blen, rng.uniform(0.9, 2.4) * scale))
        dvec = tip - top
        rot_q = Vector((0, 0, 1)).rotation_difference(dvec.normalized())
        m = Matrix.Translation((top + tip) * 0.5) @ rot_q.to_matrix().to_4x4()
        bmesh.ops.create_cone(bm_t, cap_ends=True, segments=6, radius1=0.14*scale, radius2=0.05*scale, depth=dvec.length, matrix=m)
        branch_tips.append(tip)
    lib.finalize(f"{name}_Branches", bm_t, (x, y, z), mats["timber"], col, uv=0.4)

    # 2. 数百片细碎下垂柳叶/松针小簇（轻盈通透，完全模拟真实树冠！）
    bm_l = bmesh.new()
    for tip in branch_tips:
        for _ in range(18):
            p = tip + Vector((rng.uniform(-1.3, 1.3), rng.uniform(-1.3, 1.3), rng.uniform(-1.9, 0.7))) * scale
            sz_w = rng.uniform(0.18, 0.36) * scale
            sz_h = rng.uniform(0.55, 1.15) * scale
            ang = rng.uniform(0, math.tau)
            dx, dy = math.cos(ang) * sz_w, math.sin(ang) * sz_w
            v0 = bm_l.verts.new((p.x - dx, p.y - dy, p.z))
            v1 = bm_l.verts.new((p.x + dx, p.y + dy, p.z))
            v2 = bm_l.verts.new((p.x + dx*0.5, p.y + dy*0.5, p.z - sz_h))
            v3 = bm_l.verts.new((p.x - dx*0.5, p.y - dy*0.5, p.z - sz_h))
            bm_l.faces.new((v0, v1, v2, v3))
    lib.finalize(f"{name}_Leaves", bm_l, (x, y, z), mats["foliage"], col, uv=0.6)

def add_flame_tongues(name, x, y, z, scale, mats, col):
    """多片扭曲跃动的真实 3D 火焰舌（取代死白球！）"""
    rng = random.Random(int((x * 13 + y * 7) * 100))
    bm = bmesh.new()
    for i in range(6):
        ang = i * math.tau / 6.0
        ox = math.cos(ang) * 0.14 * scale
        oy = math.sin(ang) * 0.14 * scale
        h = rng.uniform(0.38, 0.68) * scale
        w = rng.uniform(0.12, 0.22) * scale
        v0 = bm.verts.new((ox - w, oy, 0.0))
        v1 = bm.verts.new((ox + w, oy, 0.0))
        v2 = bm.verts.new((ox + rng.uniform(-0.08, 0.08)*scale, oy + rng.uniform(-0.08, 0.08)*scale, h))
        bm.faces.new((v0, v1, v2))
    return lib.finalize(name, bm, (x, y, z), mats["molten"], col, smooth=True)

def add_bronze_ding_brazier(name, x, y, z, scale, mats, col, col_l, lit=True):
    for k in range(3):
        ang = k * math.tau / 3.0
        lx = x + math.cos(ang) * 0.34 * scale
        ly = y + math.sin(ang) * 0.34 * scale
        lib.add_cyl(f"{name}_Leg{k}", lx, ly, z, z + 0.52 * scale, 0.075 * scale, 0.11 * scale, 8, mats["bronze"], col)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.52 * scale)
    for v in bm.verts:
        v.co.z *= 0.72
        if v.co.z > 0.28 * scale:
            v.co.z = 0.28 * scale
    lib.finalize(f"{name}_Bowl", bm, (x, y, z + 0.68 * scale), mats["bronze"], col, uv=0.6, smooth=True)
    lib.add_cyl(f"{name}_Rim", x, y, z + 0.90 * scale, z + 0.99 * scale, 0.54 * scale, 0.56 * scale, 16, mats["bronze"], col)
    for sx in (-0.48 * scale, 0.48 * scale):
        lib.add_box(f"{name}_Ear_{sx:.2f}", x + sx - 0.05*scale, x + sx + 0.05*scale, y - 0.08*scale, y + 0.08*scale, z + 0.96*scale, z + 1.24*scale, mats["bronze"], col, bevel=0.015)
    if lit:
        # 炭黑柴炭底 + 跃动真火焰舌
        lib.add_cyl(f"{name}_Coal", x, y, z + 0.92*scale, z + 1.04*scale, 0.42*scale, 0.36*scale, 10, mats["dark_void"], col)
        add_flame_tongues(f"{name}_Flames", x, y, z + 1.0*scale, scale * 0.95, mats, col)
        add_point_light(f"L_{name}", (x, y, z + 1.50 * scale), 1500 * (scale**1.4), (1.0, 0.42, 0.10), 0.35 * scale, col_l)

def add_aaa_thatch_roof(name, cx, cy, z_eave, sx, sy, ridge_h, mats, col, roof_type='gable'):
    """电影级真三维层叠茅草屋顶：密排椽木 + 4层阶梯毛边草束 + 顶部防风压木杆（彻底告别光滑灰板！）"""
    rng = random.Random(int((cx * 17 + cy * 31) * 10))
    hx, hy = sx * 0.5, sy * 0.5
    # 1. 底部密排原木椽条
    n_raf = max(6, int(sx / 0.55))
    for i in range(n_raf):
        rx = cx - hx + i * (sx / max(1, n_raf - 1))
        if roof_type == 'shed':
            bm_r = bmesh.new()
            ang = math.atan2(ridge_h, sy)
            bmesh.ops.create_cone(bm_r, cap_ends=True, segments=6, radius1=0.065, radius2=0.065, depth=math.hypot(sy, ridge_h) + 0.6)
            lib.finalize(f"{name}_Raf_{i}", bm_r, (rx, cy, z_eave + ridge_h*0.5 - 0.08), mats["timber"], col, rot=(math.pi*0.5 - ang, 0, 0))
        else:
            lib.add_box(f"{name}_Raf_{i}", rx - 0.05, rx + 0.05, cy - hy - 0.25, cy + hy + 0.25, z_eave - 0.12, z_eave - 0.02, mats["timber"], col)

    # 2. 多层参差三维茅草束覆盖屋面
    bm = bmesh.new()
    if roof_type == 'shed':
        layers = 5
        for l in range(layers):
            t0, t1 = l / layers, (l + 1) / layers
            y0, y1 = -hy - 0.35 + t0 * (sy + 0.5), -hy + t1 * (sy + 0.45)
            z0, z1 = t0 * ridge_h, t1 * ridge_h
            # 沿 X 切成参差小草束条
            strips = max(12, int(sx / 0.42))
            sw = (sx + 0.6) / strips
            for s in range(strips):
                x0 = -hx - 0.3 + s * sw
                x1 = x0 + sw + 0.02
                drop = rng.uniform(-0.08, 0.04)
                thk = rng.uniform(0.14, 0.22)
                v0 = bm.verts.new((x0, y0 + drop, z0))
                v1 = bm.verts.new((x1, y0 + drop, z0))
                v2 = bm.verts.new((x1, y1, z1))
                v3 = bm.verts.new((x0, y1, z1))
                v4 = bm.verts.new((x0, y0 + drop, z0 + thk))
                v5 = bm.verts.new((x1, y0 + drop, z0 + thk))
                v6 = bm.verts.new((x1, y1, z1 + thk))
                v7 = bm.verts.new((x0, y1, z1 + thk))
                for f in ((v0,v3,v2,v1),(v4,v5,v6,v7),(v0,v1,v5,v4),(v1,v2,v6,v5),(v2,v3,v7,v6),(v3,v0,v4,v7)):
                    bm.faces.new(f)
        # 顶部横压防风木杆
        for py in (-hy*0.55, 0.0, hy*0.55):
            pz = z_eave + (py + hy) / sy * ridge_h + 0.22
            lib.add_box(f"{name}_WindPole_{py:.1f}", cx - hx - 0.2, cx + hx + 0.2, cy + py - 0.06, cy + py + 0.06, pz, pz + 0.11, mats["timber"], col)
    else:
        # 双坡/四坡层叠毛边茅草顶
        layers = 4
        for l in range(layers):
            frac = l / layers
            f_next = (l + 1) / layers
            sx0, sy0 = (sx + 0.6) * (1.0 - frac * 0.72), (sy + 0.6) * (1.0 - frac * 0.72)
            sx1, sy1 = (sx + 0.6) * (1.0 - f_next * 0.78), (sy + 0.6) * (1.0 - f_next * 0.78)
            z0 = frac * ridge_h
            z1 = f_next * ridge_h + 0.12
            hx0, hy0, hx1, hy1 = sx0*0.5, sy0*0.5, max(0.15, sx1*0.5), max(0.15, sy1*0.5)
            v0 = bm.verts.new((-hx0, -hy0, z0))
            v1 = bm.verts.new((hx0, -hy0, z0))
            v2 = bm.verts.new((hx0, hy0, z0))
            v3 = bm.verts.new((-hx0, hy0, z0))
            v4 = bm.verts.new((-hx1, -hy1, z1))
            v5 = bm.verts.new((hx1, -hy1, z1))
            v6 = bm.verts.new((hx1, hy1, z1))
            v7 = bm.verts.new((-hx1, hy1, z1))
            for f in ((v0,v3,v2,v1),(v4,v5,v6,v7),(v0,v1,v5,v4),(v1,v2,v6,v5),(v2,v3,v7,v6),(v3,v0,v4,v7)):
                bm.faces.new(f)
        # 屋脊粗原木正脊杆
        lib.add_box(f"{name}_RidgePole", cx - hx*0.42, cx + hx*0.42, cy - 0.10, cy + 0.10, z_eave + ridge_h + 0.06, z_eave + ridge_h + 0.26, mats["timber"], col)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return lib.finalize(f"{name}_ThatchLayers", bm, (cx, cy, z_eave), mats["thatch"], col, uv=0.55)

def add_thatch_shed(name, cx, cy, z_base, sx, sy, post_h, mats, col, roof_type='gable'):
    hx, hy = sx * 0.5, sy * 0.5
    pxs = [-hx + 0.4, hx - 0.4] if sx < 6.5 else [-hx + 0.4, 0.0, hx - 0.4]
    pys = [-hy + 0.4, hy - 0.4]
    for px in pxs:
        for py in pys:
            lib.add_cyl(f"{name}_Base_{px:.1f}_{py:.1f}", cx + px, cy + py, z_base, z_base + 0.32, 0.28, 0.22, 8, mats["limestone"], col)
            lib.add_cyl(f"{name}_Post_{px:.1f}_{py:.1f}", cx + px, cy + py, z_base + 0.30, z_base + post_h, 0.16, 0.14, 8, mats["timber"], col)
    for py in pys:
        lib.add_box(f"{name}_BeamX_{py:.1f}", cx - hx - 0.2, cx + hx + 0.2, cy + py - 0.14, cy + py + 0.14, z_base + post_h - 0.24, z_base + post_h + 0.04, mats["timber"], col)
    for px in pxs:
        lib.add_box(f"{name}_BeamY_{px:.1f}", cx + px - 0.13, cx + px + 0.13, cy - hy - 0.2, cy + hy + 0.2, z_base + post_h - 0.32, z_base + post_h - 0.06, mats["timber"], col)
    ridge_h = 0.95 if roof_type == 'shed' else max(1.35, sy * 0.30)
    add_aaa_thatch_roof(name, cx, cy, z_base + post_h - 0.08, sx + 0.8, sy + 0.8, ridge_h, mats, col, roof_type=roof_type)

def add_copper_ingot_pallet(name, cx, cy, z_base, mats, col, rows=3, cols=4, layers=3):
    grp = bpy.data.objects.new(f"{name}_Grp", None)
    grp.location = (cx, cy, z_base)
    col.objects.link(grp)
    pal = lib.add_box(f"{name}_Pallet", -0.72, 0.72, -0.56, 0.56, 0.0, 0.14, mats["timber"], col, bevel=0.01)
    pal.parent = grp
    bm = bmesh.new()
    for l in range(layers):
        for r in range(rows):
            for c in range(cols):
                ix = -0.50 + c * 0.33
                iy = -0.34 + r * 0.34
                iz = 0.14 + l * 0.13 + 0.06
                m_mat = Matrix.Translation((ix, iy, iz)) @ Matrix.Diagonal((0.28, 0.24, 0.11, 1.0))
                bmesh.ops.create_cube(bm, size=1.0, matrix=m_mat)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.015, segments=1, affect='EDGES', clamp_overlap=True)
    ing = lib.finalize(f"{name}_Ingots", bm, (0, 0, 0), mats["copper_ingot"], col, uv=0.9)
    ing.parent = grp
    return grp

def add_spoked_wheel(name, cx, cy, cz, radius, thick, spokes, mats, col):
    """真实 12 辐条周代木大车轮（轮辋 + 车毂 + 12 根辐条，告别实心饼！）"""
    bm = bmesh.new()
    segs = 24
    r_out, r_in = radius, radius - 0.09
    # 轮辋
    for i in range(segs):
        a0, a1 = i * math.tau / segs, (i + 1) * math.tau / segs
        am = (a0 + a1) * 0.5
        rm = (r_out + r_in) * 0.5
        arc = (a1 - a0) * rm * 1.08
        m = Matrix.Translation((math.cos(am)*rm, 0, math.sin(am)*rm)) @ Matrix.Rotation(-am, 4, 'Y') @ Matrix.Diagonal((0.09, thick, arc, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    # 车毂
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.14, radius2=0.14, depth=thick*1.8, matrix=Matrix.Rotation(math.pi*0.5, 4, 'X'))
    # 12 根辐条
    for k in range(spokes):
        ak = k * math.tau / spokes
        m = Matrix.Rotation(-ak, 4, 'Y') @ Matrix.Translation((radius*0.5, 0, 0)) @ Matrix.Diagonal((radius*0.88, 0.045, 0.045, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    return lib.finalize(name, bm, (cx, cy, cz), mats["timber"], col, uv=0.6)

def add_wooden_cart(name, cx, cy, z_base, yaw, mats, col):
    parent = bpy.data.objects.new(name, None)
    parent.location = (cx, cy, z_base)
    parent.rotation_euler = (0, 0, yaw)
    col.objects.link(parent)
    objs = []
    objs.append(lib.add_box(f"{name}_Bed", -1.1, 1.1, -0.68, 0.68, 0.65, 0.78, mats["timber"], col, bevel=0.015))
    objs.append(lib.add_box(f"{name}_SideL", -1.1, 1.1, -0.72, -0.64, 0.78, 1.24, mats["timber"], col, bevel=0.01))
    objs.append(lib.add_box(f"{name}_SideR", -1.1, 1.1, 0.64, 0.72, 0.78, 1.24, mats["timber"], col, bevel=0.01))
    objs.append(lib.add_box(f"{name}_Back", -1.14, -1.04, -0.72, 0.72, 0.78, 1.24, mats["timber"], col, bevel=0.01))
    for sy in (-0.42, 0.42):
        objs.append(lib.add_box(f"{name}_Shaft_{sy:.1f}", 1.0, 2.55, sy - 0.05, sy + 0.05, 0.68, 0.78, mats["timber"], col, bevel=0.01))
    # 真实 12 辐条大车轮
    for sy in (-0.80, 0.80):
        objs.append(add_spoked_wheel(f"{name}_Wheel_{sy:.1f}", 0, sy, 0.68, 0.68, 0.08, 12, mats, col))
    objs.append(add_copper_ingot_pallet(f"{name}_Load", 0, 0, 0.78, mats, col, rows=2, cols=3, layers=2))
    for o in objs:
        if o:
            o.parent = parent
    return parent

def add_zhou_barge(name, cx, cy, z_water, yaw, mats, col):
    parent = bpy.data.objects.new(name, None)
    parent.location = (cx, cy, z_water)
    parent.rotation_euler = (0, 0, yaw)
    col.objects.link(parent)
    bm = bmesh.new()
    pts_bot = [(-4.2, -0.7), (-2.6, -1.1), (2.6, -1.1), (4.2, -0.6), (4.2, 0.6), (2.6, 1.1), (-2.6, 1.1), (-4.2, 0.7)]
    pts_top = [(-4.9, -0.85), (-2.9, -1.38), (2.9, -1.38), (4.9, -0.75), (4.9, 0.75), (2.9, 1.38), (-2.9, 1.38), (-4.9, 0.85)]
    vb = [bm.verts.new((px, py, -0.25)) for px, py in pts_bot]
    vt = [bm.verts.new((px, py, 0.68)) for px, py in pts_top]
    bm.faces.new(vb)
    n = len(vb)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    hull = lib.finalize(f"{name}_Hull", bm, (0, 0, 0), mats["timber"], col, uv=0.35)
    hull.parent = parent
    deck = lib.add_box(f"{name}_Deck", -3.4, 3.4, -1.05, 1.05, -0.1, 0.14, mats["timber"], col)
    deck.parent = parent
    # 船舷压木与横肋
    for rx in (-2.4, -0.8, 0.8, 2.4):
        rib = lib.add_box(f"{name}_Rib_{rx:.1f}", rx-0.08, rx+0.08, -1.32, 1.32, 0.55, 0.72, mats["timber"], col)
        rib.parent = parent
    p1 = add_copper_ingot_pallet(f"{name}_Ingots1", -0.8, 0.0, 0.14, mats, col, rows=3, cols=4, layers=3)
    p1.parent = parent
    for sx, sy in ((1.4, -0.44), (1.4, 0.44), (2.3, 0.0)):
        st = lib.add_box(f"{name}_Stone_{sx:.1f}_{sy:.1f}", sx-0.38, sx+0.38, sy-0.35, sy+0.35, 0.14, 0.85, mats["limestone"], col, bevel=0.05)
        st.parent = parent
    return parent
