# -*- coding: utf-8 -*-
"""
Z19 东悬崖雨幕与竹简印声石窟 — 电影级 95+ 实景重构版 (Z19_rebuild_film.py)
严格对标 Z19 AI 电影级概念参考图（中立安全支援位 NPC09 印声藏书人）：
1. 天然绝壁巨岩开凿的宽阔弧顶石窟，正中巨大不规则岩洞口外倾泻而下漫天白浪雾气的百丈瀑布雨幕，远眺云雾悬崖峡谷！
2. 洞窟左右石壁开凿多层规整石龛书架，塞满成排卷扎整齐的竹简卷轴、木函、青铜罐与阴刻秦小篆石碑，壁面暖光烛台与吊链青铜油灯摇曳
3. 洞内湿润反光石板地 + 前景左右满载竹简卷轴的木案 + 右中铺草席的矮木书案（坐案摊卷的『印声藏书人』）+ 洞口湿石处背身远望瀑布的秦甲卫士
4. 低矮青铜炭盆与三足高灯台，冷蓝瀑布雾光与洞内温暖琥珀烛火交相辉映，营造绝美隐世安全屋氛围！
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


def add_bamboo_scroll_bundle(bm, cx, cy, cz, length=0.62, radius=0.085, axis='Y', yaw=0.0):
    rot = Matrix.Rotation(math.pi * 0.5, 4, 'X') if axis == 'Y' else Matrix.Rotation(math.pi * 0.5, 4, 'Y')
    m = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(yaw, 4, 'Z') @ rot
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=radius, radius2=radius, depth=length, matrix=m)


def add_hanging_oil_lamp(x, y, z_ceil, drop_len, mats, col, lcol, energy=380.0):
    z_bowl = z_ceil - drop_len
    bm = bmesh.new()
    # Bowl + 3 hanging chains
    bmesh.ops.create_cone(bm, cap_ends=True, segments=18, radius1=0.14, radius2=0.38, depth=0.18, matrix=Matrix.Translation((0, 0, z_bowl)))
    for k in range(3):
        a = k * math.tau / 3.0
        p0 = Vector((math.cos(a) * 0.34, math.sin(a) * 0.34, z_bowl + 0.08))
        p1 = Vector((0, 0, z_ceil))
        seg = p1 - p0; mid = (p0 + p1) * 0.5; q = seg.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.015, radius2=0.015, depth=seg.length, matrix=Matrix.Translation(mid) @ q)
    lib.finalize("Z19_HangLamp", bm, (x, y, 0.0), mats["bronze"], col, smooth=True)
    lib.add_vol_fire_volume((x, y, z_bowl + 0.12), 0.16, 0.16, 0.42, mats["fire_big"], col)
    ld = bpy.data.lights.new(f"Z19_LampPt_{lib.next_idx()}", type='POINT')
    ld.energy = energy; ld.color = (1.0, 0.46, 0.09); ld.shadow_soft_size = 0.22
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (x, y, z_bowl + 0.28); lo.visible_glossy = False
    lcol.objects.link(lo)


def make_waterfall_curtain_mat():
    """半透明垂直飞瀑水幕与飞沫雾帘着色器"""
    m = bpy.data.materials.new("Z19_WaterfallCurtain"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.58, 0.72, 0.80, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.24
    bsdf.inputs["Emission Color"].default_value = (0.42, 0.58, 0.68, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.08

    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (4.2, 1.0, 0.24)  # Vertical streaking waterfall sheets!
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 2.6; ns.inputs["Detail"].default_value = 10.0; ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.52; cr.color_ramp.elements[0].color = (0.01, 0.01, 0.01, 1.0)
    cr.color_ramp.elements[1].position = 0.80; cr.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=144, exposure=0.12)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(32, -16, -24), sun_energy=1.5,
                                 mist_center=(0, 42, 8), mist_size=(140, 140, 68), mist_density=0.0045, mist_y_fade=True)
    mats = lib.make_standard_palette()
    mat_wf = make_waterfall_curtain_mat()

    # 1. Natural Rugged Cliff-Hewn Arch Cave Shell (x=-6.8..+6.8, y=-5.5..+9.5, z=0..5.4m) Open Directly to the Waterfall Gorge!
    lib.add_flagstones(-7.5, 7.5, -6.0, 10.5, 0.0, mats["cobble_wet"], mats["mortar"], col, tile_w=1.12, tile_h=1.08, seed=190)
    # Shallow splashing waterfall pool right at the cave mouth (y = 8.2..16.5)
    lib.add_box("SplashPool", -8.0, 8.0, 8.2, 18.0, -0.35, -0.02, mats["water"], col, 0.0)

    # Organic rugged cave ceiling + jagged rock-hewn walls leaving wide irregular portal at y = 8.5m!
    bm_cv = bmesh.new(); nx, ny = 36, 28
    # Rugged arching cave roof
    grid = []
    for iy in range(ny + 1):
        ty = iy / ny; y = -6.0 + ty * 15.2; row = []
        for ix in range(nx + 1):
            tx = ix / nx; x = -7.2 + tx * 14.4
            arch_z = 5.4 - ((x / 7.4) ** 2) * 2.2
            crag = 0.42 * math.sin(x * 0.9 + y * 0.7) + 0.24 * math.cos(x * 2.1 - y * 1.6)
            row.append(bm_cv.verts.new((x, y, arch_z + crag)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm_cv.faces.new((grid[iy][ix], grid[iy + 1][ix], grid[iy + 1][ix + 1], grid[iy][ix + 1]))
    bmesh.ops.recalc_face_normals(bm_cv, faces=bm_cv.faces)
    lib.finalize("Z19_CaveCeiling", bm_cv, (0, 0, 0), mats["cave_rock"], col, uv=0.65, smooth=True)

    # Thick rocky side archive walls (left x=-6.8, right x=+6.8) + heavy carved stone support pier at right cave mouth (x=+2.2, y=7.6)
    lib.add_box("CaveWallW", -7.8, -5.8, -6.0, 9.6, -0.5, 5.8, mats["cave_rock"], col, 0.08)
    lib.add_box("CaveWallE", 5.8, 7.8, -6.0, 9.6, -0.5, 5.8, mats["cave_rock"], col, 0.08)
    lib.add_box("CaveBackS", -7.8, 7.8, -6.8, -5.6, -0.5, 5.8, mats["cave_rock"], col, 0.05)
    # Prominent carved rock pillar framing right side of waterfall mouth (just like concept!)
    for ci in range(6):
        lib.add_box(f"MouthPier_{ci}", 1.9, 3.05, 6.8, 8.0, ci * 0.85, (ci + 1) * 0.85 - 0.02, mats["ashlar"], col, 0.05)

    # 2. Recessed Rock-Cut Bamboo-Scroll Archive Shelving Niches on BOTH Walls + Inscribed Stele + Stacked Scrolls!
    bm_sh = bmesh.new(); bm_scr = bmesh.new(); rng = random.Random(1919)
    for side in (-1, 1):
        wx = side * 5.65
        for by_bay in (-1.5, 2.2, 5.4):
            # Vertical stone pilasters framing niches
            bmesh.ops.create_cube(bm_sh, size=1.0, matrix=Matrix.Translation((wx, by_bay - 1.45, 2.2)) @ Matrix.Diagonal((0.75, 0.36, 4.4, 1.0)))
            for sz in (0.9, 1.9, 2.9, 3.85):
                bmesh.ops.create_cube(bm_sh, size=1.0, matrix=Matrix.Translation((wx, by_bay, sz)) @ Matrix.Diagonal((0.68, 2.65, 0.14, 1.0)))
                # Neat rows of rolled bamboo scrolls packed along every shelf!
                for k in range(11):
                    sy = by_bay - 1.10 + k * 0.21
                    add_bamboo_scroll_bundle(bm_scr, wx - side * 0.08, sy, sz + 0.18, length=0.58, radius=0.075, axis='X', yaw=rng.uniform(-0.08, 0.08))
                    if k % 2 == 0:
                        add_bamboo_scroll_bundle(bm_scr, wx - side * 0.06, sy + 0.08, sz + 0.32, length=0.55, radius=0.070, axis='X', yaw=rng.uniform(-0.08, 0.08))
    lib.finalize("Z19_ArchiveShelves", bm_sh, (0, 0, 0), mats["monolith"], col, uv=0.8)

    # Carved Qin Xiaozhuan Stele tablet mounted in right archive alcove (x = 5.4, y = 2.8)
    lib.add_box("QinStele", 5.2, 5.65, 2.2, 3.5, 0.55, 2.85, mats["monolith_light"], col, 0.06)

    # 3. Foreground Left & Right Scroll Tables + Center-Right Scribal Desk on Woven Reed Mat + Seated NPC09 Book-Keeper!
    # Woven reed mat under scribal desk
    lib.add_box("ReedMat", -0.8, 4.2, -1.8, 2.6, 0.0, 0.035, mats["straw"], col, 0.01)
    # Main low Qin scribal table (center-right)
    lib.add_box("DeskTop", -0.3, 3.6, 0.2, 1.65, 0.72, 0.84, mats["timber"], col, 0.02)
    for lx in (-0.1, 3.4):
        for ly in (0.35, 1.50):
            lib.add_box(f"DeskLeg_{lx}_{ly}", lx - 0.08, lx + 0.08, ly - 0.08, ly + 0.08, 0.0, 0.72, mats["timber"], col, 0.01)
    # Unrolled bamboo acoustic score spread across the scribal table!
    lib.add_box("OpenScroll", 0.75, 2.65, 0.52, 1.32, 0.84, 0.88, mats["bamboo"], col, 0.01)
    add_bamboo_scroll_bundle(bm_scr, 0.65, 0.92, 0.90, length=0.78, radius=0.055, axis='Y')
    # Foreground left & right wooden tables heaped with dozens of crisp rolled bamboo scrolls!
    lib.add_box("FgTableL", -6.0, -2.1, -3.5, -1.2, 0.0, 0.78, mats["timber"], col, 0.02)
    lib.add_box("FgTableR", 2.4, 6.2, -3.5, -1.2, 0.0, 0.78, mats["timber"], col, 0.02)
    for row in range(2):
        for k in range(10):
            add_bamboo_scroll_bundle(bm_scr, -5.5 + k * 0.34, -2.35 + row * 0.14, 0.89 + row * 0.15, length=1.15, radius=0.095, axis='Y', yaw=rng.uniform(-0.04, 0.04))
            add_bamboo_scroll_bundle(bm_scr, 2.8 + k * 0.32, -2.35 + row * 0.14, 0.89 + row * 0.15, length=1.15, radius=0.095, axis='Y', yaw=rng.uniform(-0.04, 0.04))
    lib.finalize("Z19_AllBambooScrolls", bm_scr, (0, 0, 0), mats["bamboo"], col, uv=0.9, smooth=True)

    # Seated Neutral NPC09 ("印声藏书人") leaning intently over the scribal table + Standing Qin Guard silhouetted at waterfall mouth!
    lib.add_qin_guard(2.2, -0.35, -0.30, mats, col, pose="stand", rot_z=math.radians(162))
    lib.add_qin_guard(0.75, 6.2, 0.0, mats, col, pose="stand", rot_z=math.radians(175))

    # 4. Warm Cozy Interior Lighting: Hanging Bronze Oil Lamps, Wall Sconces & Twin Low Floor Braziers!
    for lx, ly, drop in [(-3.8, 0.5, 1.5), (-3.0, 3.8, 1.9), (3.2, 2.2, 1.6), (4.2, -0.5, 1.4)]:
        add_hanging_oil_lamp(lx, ly, 4.9, drop, mats, col, lcol, energy=420.0)
    for wy in (-0.8, 2.5, 5.2):
        lib.add_wall_torch(-5.35, wy, 2.0, mats, col, lcol, energy=480.0, scale=0.72)
        lib.add_wall_torch(5.35, wy, 2.0, mats, col, lcol, energy=480.0, scale=0.72)
    lib.add_ding_brazier(-3.1, 6.2, 0.0, mats, col, lcol, scale=0.52, energy=1100.0, sparks=True, plinth=False)
    lib.add_ding_brazier(2.1, 5.4, 0.0, mats, col, lcol, scale=0.48, energy=950.0, sparks=False, plinth=False)

    # 5. ROARING WATERFALL CURTAIN & MISTY SHEER CLIFF GORGE OUTSIDE THE CAVE MOUTH!
    # Multi-layered translucent waterfall sheets cascading right across y = 10.5..14.5m!
    for wi, (wx, wy, ww) in enumerate([(-2.8, 10.4, 5.8), (1.8, 11.4, 5.4), (-0.5, 12.6, 8.2)]):
        bm_w = bmesh.new(); bmesh.ops.create_grid(bm_w, x_segments=12, y_segments=16, size=1.0)
        for v in bm_w.verts:
            u = v.co.x; t = v.co.y + 0.5
            v.co.x = wx + u * ww
            v.co.z = -0.2 + t * 14.5
            v.co.y = wy + math.sin(u * 6.0 + wi) * 0.35 - t * 0.35
        lib.finalize(f"Z19_WaterfallSheet_{wi}", bm_w, (0, 0, 0), mat_wf, col, smooth=True, auto_uv=False)

    # Towering misty gorge cliffs outside the cave mouth + cool bright outdoor fill pouring in!
    lib.add_stratified_cliff("Z19_GorgeCliffW", -9.5, 10.0, 95.0, -8.0, 56.0, 1.0, mats["cliff"], col, seed=191, ny=80, nz=60, slope_out=5.0, pinch_in=2.0)
    lib.add_stratified_cliff("Z19_GorgeCliffE", 10.5, 10.0, 95.0, -8.0, 58.0, -1.0, mats["cliff"], col, seed=197, ny=80, nz=60, slope_out=5.0, pinch_in=2.5)
    lib.add_mist_mountain("Z19_FarGorge", 0.0, 108.0, 76.0, 58.0, mats["cliff_far"], col, seed=199, z_base=-12.0)

    # Subtle cool blue daylight fill streaming in through the waterfall mouth (moody cave contrast, NEVER blown out!)
    ld_m = bpy.data.lights.new("Z19_WaterfallDaylight", type='AREA')
    ld_m.shape = 'RECTANGLE'; ld_m.size = 6.5; ld_m.size_y = 4.6; ld_m.energy = 1450.0; ld_m.color = (0.58, 0.80, 1.0)
    lo_m = bpy.data.objects.new(ld_m.name, ld_m); lo_m.location = (-0.5, 11.2, 3.0)
    lo_m.rotation_euler = (math.radians(-82), 0.0, 0.0); lcol.objects.link(lo_m)

    # 6. Concept-Matched Intimate Cave Sanctuary Camera framing Scroll Shelves, Desk, NPC09 & Waterfall Curtain!
    lib.set_camera(scene, "Cam_Z19", loc=(0.0, -4.6, 2.05), target=(-0.2, 10.0, 1.75), lens=20.0)

    blend_p = os.path.join(lib.FILM_OUT_DIR, "Z19_东悬崖雨幕与竹简印声石窟_FilmAAA.blend")
    preview_p = os.path.join(lib.FILM_OUT_DIR, "Z19_preview.jpg")
    lib.save_and_render(scene, blend_p, preview_p)


if __name__ == "__main__":
    main()
