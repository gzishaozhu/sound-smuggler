# -*- coding: utf-8 -*-
"""
P04 工匠巷通铜矿石街 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图峡谷村巷与周代工匠茅草土屋长街：
- 湿滑泥泞带车辙水洼的峡谷村街主道（向右微微蜿蜒延伸至雾霭石灰岩峡谷深处）；
- 街道两侧依序排布 7 座古朴【风化夯土墙 + 重木柱梁 + 厚实蓬松茅草悬山顶工匠土屋】
  （屋脊交叉压茅草木剪刀杆、泥砌烟囱冒出炊烟、门窗木格栅、编织竹篱笆）；
- 左前景铁匠/石匠半敞木棚（工作台、角形铁砧、整齐堆叠柴木垛、竹席与藤筐）；
- 右前景抬高干砌块石台基与石阶的【周代重木门廊工坊】（檐下石墩列置 2 座绿锈青铜鼎、青铜盆与深褐陶罐）；
- 两侧高耸翠绿青苔石灰岩峭壁夹峙村街，远山烟雨苍松！
"""
import bpy
import bmesh
import math
import os
import sys
import random
from mathutils import Vector

BASE_DIR  = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01"
ZONES_DIR = os.path.join(BASE_DIR, "zones")
os.makedirs(ZONES_DIR, exist_ok=True)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import m02_cinema_props as cp


def build_artisan_house(name, loc, length, depth, h, rot_z_deg, mat_earth, mat_wood, mat_thatch, mat_stone,
                        mat_smoke, col, rng, has_chimney=False):
    """Authentic Zhou mud-earth & timber-frame artisan house with shaggy gable thatch & crossed wind-weight ridge poles."""
    lx, ly, lz = loc
    rz = math.radians(rot_z_deg)
    ca, sa = math.cos(rz), math.sin(rz)

    def to_w(x, y, z):
        return (lx + x * ca - y * sa, ly + x * sa + y * ca, lz + z)

    cp.add_box(f"{name}_Base", (lx, ly, lz + 0.22), (length + 0.3, depth + 0.3, 0.44), (0, 0, rot_z_deg), mat_stone, col, bevel=0.03)
    cp.add_box(f"{name}_Body", (lx, ly, lz + 0.40 + h * 0.5), (length, depth, h), (0, 0, rot_z_deg), mat_earth, col, bevel=0.04)
    # Recessed dark door & barred timber window on street-facing side (-Y local)
    mat_blk = bpy.data.materials.get("P04_DarkVoid")
    cp.add_box(f"{name}_Door", to_w(0.4, -depth * 0.49, 1.25), (0.95, 0.20, 1.75), (0, 0, rot_z_deg), mat_blk, col, bevel=0.0)
    cp.add_box(f"{name}_Win",  to_w(-1.1, -depth * 0.49, 1.55), (0.85, 0.20, 0.78), (0, 0, rot_z_deg), mat_blk, col, bevel=0.0)
    cp.build_thick_thatch_roof(f"{name}_Roof", (lx, ly, lz + 0.40), length + 0.3, depth + 0.3, h - 0.08, h - 0.08,
                               rot_z_deg, mat_thatch, mat_wood, col, gable=True, ridge_h=1.55, eave_overhang=0.58)
    # Crossed X-poles weighting down the shaggy thatch ridge (classic Zhou rural house!)
    for i in range(6):
        rx = -length * 0.40 + (length * 0.80) * (i / 5.0)
        cp.add_cyl(f"{name}_X1_{i}", to_w(rx, -0.45, h + 1.45), to_w(rx, 0.38, h + 2.25), 0.036, 0.032, mat_wood, col, 6)
        cp.add_cyl(f"{name}_X2_{i}", to_w(rx,  0.45, h + 1.45), to_w(rx, -0.38, h + 2.25), 0.036, 0.032, mat_wood, col, 6)

    if has_chimney:
        cp.add_box(f"{name}_Chim", to_w(length * 0.42, 0.0, h + 1.25), (0.72, 0.72, 3.2), (0, 0, rot_z_deg), mat_earth, col, bevel=0.04)
        bm_s = bmesh.new()
        bmesh.ops.create_icosphere(bm_s, subdivisions=2, radius=1.0)
        bmesh.ops.scale(bm_s, vec=(0.9, 0.9, 2.6), verts=bm_s.verts)
        ms = bpy.data.meshes.new(f"{name}_Smoke")
        bm_s.to_mesh(ms)
        bm_s.free()
        os_ = bpy.data.objects.new(f"{name}_Smoke", ms)
        os_.location = to_w(length * 0.42, 0.0, h + 4.4)
        os_.data.materials.append(mat_smoke)
        os_.visible_shadow = False
        os_.visible_glossy = False
        col.objects.link(os_)


def build_p04_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(10401)

    cp.setup_overcast_hdri_world(scene, strength=1.22, rot_deg=64.0, sun_elev=36.0, sun_azim=-34.0, sun_energy=1.35, preset="overcast_clouds", sky_sat=0.32, sky_contrast=0.34)
    cp.setup_cinema_render(scene, samples=128, mist_start=18.0, mist_depth=78.0,
                           mist_color=(0.64, 0.68, 0.68), mist_strength=0.46, exposure=0.04)

    c_ter = cp.make_col("P04_Street_Cliffs")
    c_vil = cp.make_col("P04_ArtisanLaneHouses")
    c_prp = cp.make_col("P04_CraftProps_Dings")
    c_nat = cp.make_col("P04_Trees_Ferns_CC0")
    c_cam = cp.make_col("P04_Camera")

    mat_blk = bpy.data.materials.new("P04_DarkVoid")
    mat_blk.use_nodes = True
    mat_blk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.014, 0.013, 0.012, 1.0)
    mat_blk.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.96

    # World-Space BOX PBR Materials
    mat_road   = cp.make_box_pbr_mat("P04_LaneDirt",    "stony_dirt_path", scale=0.42, sat=0.66, val=0.48, rough_bias=-0.02, bump_str=0.80, wet_puddle=0.42, moss_tint=0.20, ao_strength=0.70)
    mat_earth  = cp.make_hero_rammed_earth_mat("P04_HouseEarth", "clay_plaster", "sandstone_cracks", scale=0.34, sat=0.72, val=0.58, ground_z=0.4, disp_scale=0.038)
    mat_stone  = cp.make_box_pbr_mat("P04_WallStone",   "mossy_stone_wall", scale=0.46, sat=0.44, val=0.64, rough_bias=0.02, bump_str=0.84, moss_tint=0.30, ao_strength=0.72, disp_scale=0.035)
    mat_cliff  = cp.make_box_pbr_mat("P04_GorgeCliff",  "cliff_side", scale=0.16, sat=0.42, val=0.62, rough_bias=0.06, bump_str=0.88, moss_tint=0.48, ao_strength=0.72, disp_scale=0.055)
    mat_wood   = cp.make_box_pbr_mat("P04_DarkTimber",  "bark_brown_02", scale=0.56, sat=0.46, val=0.26, rough_bias=0.06, bump_str=0.80, ao_strength=0.74)
    mat_thatch = cp.make_box_pbr_mat("P04_ShaggyThatch","reed_roof_04", scale=0.52, sat=0.72, val=0.48, rough_bias=0.16, bump_str=0.95, ao_strength=0.74, disp_scale=0.055)
    mat_bronze = cp.make_sculpted_bronze_mat("P04_PatinaBronze")
    mat_iron   = cp.make_box_pbr_mat("P04_AnvilIron",   "rust_coarse_01", scale=1.00, sat=0.22, val=0.26, metallic=0.84, rough_bias=-0.15, bump_str=0.28)
    mat_jar    = cp.make_box_pbr_mat("P04_Stoneware",   "clay_plaster", scale=0.85, sat=0.64, val=0.28, hue=0.48, rough_bias=-0.20, bump_str=0.28)
    mat_mtn    = cp.make_box_pbr_mat("P04_MistHills",   "mud_forest", scale=0.14, sat=0.55, val=0.44, hue=0.55, rough_bias=0.18, bump_str=0.50, moss_tint=0.72, ao_strength=0.48)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P04")

    cc0 = cp.CC0Library()

    # 1. Winding Wet Mud-and-Gravel Artisan Village Lane (gentle uphill slope into the canyon!)
    bm_r = bmesh.new()
    bmesh.ops.create_grid(bm_r, x_segments=32, y_segments=56, size=1.0)
    for v in bm_r.verts:
        wx = v.co.x * 16.0
        wy = -10.0 + (v.co.y + 1.0) * 34.0
        wz = max(0.0, wy + 6.0) * 0.032 + 0.05 * math.sin(wx * 1.4) * math.cos(wy * 0.4)
        # Subtle twin cart wheel ruts along center lane
        if abs(wx - 0.8) < 0.45 or abs(wx + 0.8) < 0.45:
            wz -= 0.06
        v.co = Vector((wx, wy, wz))
    mr = bpy.data.meshes.new("P04_VillageLaneGround")
    bm_r.to_mesh(mr)
    bm_r.free()
    or_ = bpy.data.objects.new("P04_VillageLaneGround", mr)
    for p in or_.data.polygons:
        p.use_smooth = True
    or_.data.materials.append(mat_road)
    c_ter.objects.link(or_)

    # 2. Towering Flanking Mossy Limestone Canyon Cliffs Framing the Village Lane!
    for side, s_name in ((-1, "Left"), (1, "Right")):
        bm_c = bmesh.new()
        bmesh.ops.create_grid(bm_c, x_segments=36, y_segments=20, size=1.0)
        for v in bm_c.verts:
            u = (v.co.x + 1.0) * 0.5
            w = (v.co.y + 1.0) * 0.5
            wy = -4.0 + u * 66.0
            wz = -1.0 + w * 22.0
            wx = side * (9.5 + (1.0 - u) * 2.5 - w * 1.4 + 1.2 * math.sin(wy * 0.25 + wz * 0.3))
            v.co = Vector((wx, wy, wz))
        mc = bpy.data.meshes.new(f"P04_Cliff_{s_name}")
        bm_c.to_mesh(mc)
        bm_c.free()
        oc = bpy.data.objects.new(f"P04_Cliff_{s_name}", mc)
        for p in oc.data.polygons:
            p.use_smooth = True
        oc.data.materials.append(mat_cliff)
        cp.apply_weathering(oc, strength=0.62, subdiv=1, tex_name=f"P04_CD_{s_name}", ttype='VORONOI', scale=1.4)
        c_ter.objects.link(oc)

    # Misty forested gorge mountain backdrop closing the far street vista!
    cp.build_layered_mist_mountains(
        "P04_FarGorgeMist", (-32.0, 32.0), (42.0, 96.0), 0.0,
        lambda x, y: (y - 42.0) * 0.34 + 3.5 * math.sin(x * 0.14) + 2.4 * math.cos(x * 0.25),
        mat_mtn, cc0, c_nat, rng, n_trees=26, mist_mat=mat_smoke
    )
    for i in range(16):
        tx = rng.uniform(-14.5, -8.5) if i < 8 else rng.uniform(8.5, 14.5)
        ty = rng.uniform(2.0, 44.0)
        tz = rng.uniform(9.5, 14.5)
        cc0.spawn(rng.choice(["tree1", "tree2"]), f"P04_CliffTree_{i}", (tx, ty, tz),
                  scale=rng.uniform(0.9, 1.5), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 3. 7 Receding Rustic Zhou Mud-Earth & Thatched Artisan Houses Along Both Sides of the Lane!
    # Left row of artisan cottages
    build_artisan_house("House_L1", (-5.4,  2.2, 0.22), 6.2, 4.2, 2.55,  88.0, mat_earth, mat_wood, mat_thatch, mat_stone, mat_smoke, c_vil, rng, has_chimney=True)
    build_artisan_house("House_L2", (-5.2, 11.4, 0.50), 6.0, 4.0, 2.55,  86.0, mat_earth, mat_wood, mat_thatch, mat_stone, mat_smoke, c_vil, rng, has_chimney=False)
    build_artisan_house("House_L3", (-4.4, 19.8, 0.78), 5.6, 3.8, 2.45,  82.0, mat_earth, mat_wood, mat_thatch, mat_stone, mat_smoke, c_vil, rng, has_chimney=True)
    build_artisan_house("House_L4", (-3.2, 27.5, 1.05), 5.4, 3.8, 2.45,  78.0, mat_earth, mat_wood, mat_thatch, mat_stone, mat_smoke, c_vil, rng, has_chimney=False)
    # Right row of artisan cottages + Hero Foreground-Right Pillared Workshop Veranda!
    build_artisan_house("House_R2", ( 5.8, 12.8, 0.54), 6.0, 4.2, 2.55, -88.0, mat_earth, mat_wood, mat_thatch, mat_stone, mat_smoke, c_vil, rng, has_chimney=True)
    build_artisan_house("House_R3", ( 5.2, 21.8, 0.84), 5.8, 4.0, 2.50, -84.0, mat_earth, mat_wood, mat_thatch, mat_stone, mat_smoke, c_vil, rng, has_chimney=False)

    # Hero Foreground-Right Pillared Workshop on Raised Cyclopean Stone Terrace & Steps!
    cp.add_box("FG_RightTerr", (6.2, -1.2, 0.52), (5.8, 8.8, 1.05), (0, 0, 0), mat_stone, c_vil, bevel=0.04)
    cp.build_cyclopean_wall("FG_RightCurb", (3.25, -5.6), (3.25, 3.2), 0.0, 1.08, 0.65, mat_stone, c_vil, rng, course_h=0.28, block_w=0.62)
    for st in range(4):
        cp.add_box(f"RightVerStep_{st}", (2.35 + st * 0.32, -1.8, 0.14 + st * 0.24), (0.36, 2.8, 0.26), (0, 0, 0), mat_stone, c_vil, bevel=0.025)
    cp.build_zhou_timber_shed("FG_RightVeranda", (5.8, -1.2, 1.05), 8.2, 4.8, 3.15, 2.75, -90.0,
                              mat_wood, mat_thatch, mat_stone, c_vil, n_cols_x=3, gable=True, ridge_h=1.55)
    cp.add_box("FG_RightHouseW", (7.2, -1.2, 2.55), (2.4, 7.6, 3.0), (0, 0, 0), mat_earth, c_vil, bevel=0.04)

    # Hero Foreground-Left Open Lean-to Smithy Shelter (workbench, horned anvil, firewood stack!)
    cp.build_zhou_timber_shed("FG_LeftSmithy", (-4.8, -3.6, 0.08), 3.6, 2.6, 2.35, 1.95, 90.0,
                              mat_wood, mat_wood, mat_stone, c_vil, n_cols_x=2)
    cp.build_horned_anvil("FG_SmithyAnvil", (-4.3, -3.6, 0.35), 18.0, mat_iron, mat_wood, mat_wood, c_prp, scale=0.72)

    # 4. Rich Foreground Village Storytelling Props: Stacked Firewood Logs, Woven Baskets, Bronze Dings, Jars!
    # Stacked firewood log bundle by roadside & inside left smithy
    for idx, (lx, ly, lz, yaw) in enumerate([(1.95, 0.85, 0.22, -24.0), (-5.2, -2.2, 0.12, 85.0)]):
        rz = math.radians(yaw)
        ca, sa = math.cos(rz), math.sin(rz)
        for row in range(3):
            for col_i in range(4 - row):
                ox = (col_i - (3 - row) * 0.5) * 0.16
                oz = row * 0.13 + 0.08
                p1 = (lx + ox * ca - 0.65 * sa, ly + ox * sa + 0.65 * ca, lz + oz)
                p2 = (lx + ox * ca + 0.65 * sa, ly + ox * sa - 0.65 * ca, lz + oz)
                cp.add_cyl(f"Firewood_{idx}_{row}_{col_i}", p1, p2, 0.072, 0.068, mat_wood, c_prp, 7)

    # Bronze Dings on foreground-right veranda & stoneware jars + woven baskets!
    cp.build_hero_bronze_brazier("P04_VerDing1", (3.95,  0.45, 1.05), 0.96, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    cp.build_hero_bronze_brazier("P04_VerDing2", (4.25, -3.85, 1.05), 0.92, mat_bronze, mat_char, mat_flame, mat_smoke, c_prp, rng, lit=False, smoke=False)
    for i, bl in enumerate([(-3.2, -3.8, 0.08), (4.6, -1.6, 1.05), (3.4, 9.8, 0.48)]):
        cp.build_woven_basket(f"P04_Basket_{i}", bl, 0.34, 0.44, mat_thatch, None, c_prp, filled=False)
    for i, jl in enumerate([(-4.6, -5.2, 0.06), (3.8, 2.2, 0.22), (4.8, -4.6, 1.05), (-2.8, 8.6, 0.44)]):
        cc0.spawn("vase", f"P04_Jar_{i}", jl, scale=1.85, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat, mat_override=mat_jar)

    # Roadside ferns & weeds
    for i in range(18):
        vx = rng.uniform(-3.8, -2.0) if i < 9 else rng.uniform(2.0, 3.8)
        vy = rng.uniform(-5.5, 18.0)
        cc0.spawn(rng.choice(["fern", "grass"]), f"P04_Weed_{i}", (vx, vy, max(0.0, vy + 6.0) * 0.03),
                  scale=rng.uniform(0.65, 1.15), rot_deg=(0, 0, rng.uniform(0, 360)), col=c_nat)

    # 22.5mm Intimate Canyon Village Lane Camera
    cam_d = bpy.data.cameras.new("P04_HeroCam")
    cam_d.lens = 22.5
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 260.0
    cam_o = bpy.data.objects.new("P04_HeroCam", cam_d)
    cam_o.location = (-0.55, -8.25, 2.15)
    direction = Vector((0.45, 14.5, 2.45)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P04_工匠巷通铜矿石街.jpg")
    out_blend = os.path.join(ZONES_DIR, "P04_工匠巷通铜矿石街.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P04 v1 Cinema Artisan Village Canyon Lane rendered: {out_jpg}")


if __name__ == "__main__":
    build_p04_scene()
