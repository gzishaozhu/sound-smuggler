# -*- coding: utf-8 -*-
"""
P16 西城垣马道与跨坊运铜木栈桥 · v1 电影级 3A 写实 1:1 精雕版
基于 m02_cinema_props 电影级资产库，1:1 复刻概念图立体多层工业奇观——跨熔铜深坑木桁架栈桥：
- 高机位俯瞰立体结构：四周高筑【收分夯土深坑巨壁】（上层三面环绕灰瓦重木城垣马道回廊与木护栏）；
- 视觉核心焦点：凌空横跨深坑之上的宏伟【重木 X 形斜撑桁架运铜木栈桥】
  （粗大木桥墩、绳扎桁架腹杆、宽厚木板桥面、双侧护栏、桥面 2 辆木轮运铜手推车与绞盘吊滑轮！）；
- 下沉深坑铸铜工场（Z = -5.5m）：3 座熊熊烈焰【黏土鼓风熔铜炉】正将炽热金橙铜水注入下沉石阶浇铸范坑，
  坑底陈设陶坩埚、青铜锭、木桶与吊炉木架，烟火蒸腾向上映亮木桥腹底！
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


def build_trestle_bridge(name, p_start, p_end, width, z_pit, mat_wood, col):
    """Monumental elevated Zhou heavy-timber X-braced truss trestle bridge spanning over the sunken smelting pit!"""
    v1, v2 = Vector(p_start), Vector(p_end)
    dv = v2 - v1
    L = dv.length
    yaw = math.degrees(math.atan2(dv.y, dv.x))
    ux, uy = dv.x / L, dv.y / L
    nx, ny = -uy, ux

    # Heavy longitudinal stringer girders & dense timber plank decking
    for sgn in (-1, 1):
        ox, oy = nx * sgn * (width * 0.44), ny * sgn * (width * 0.44)
        cp.add_box(f"{name}_Girder_{sgn}", ((v1.x + v2.x) * 0.5 + ox, (v1.y + v2.y) * 0.5 + oy, v1.z - 0.18),
                   (L + 0.6, 0.26, 0.34), (0, 0, yaw), mat_wood, col, bevel=0.02)
        cp.add_box(f"{name}_SubGird_{sgn}",((v1.x + v2.x) * 0.5 + ox, (v1.y + v2.y) * 0.5 + oy, v1.z - 1.35),
                   (L + 0.4, 0.22, 0.24), (0, 0, yaw), mat_wood, col, bevel=0.015)

    n_pl = 34
    for i in range(n_pl):
        t = (i + 0.5) / n_pl
        cp.add_box(f"{name}_Deck_{i}", (v1.x + dv.x * t, v1.y + dv.y * t, v1.z + 0.04),
                   (L / n_pl * 0.90, width, 0.10), (0, 0, yaw), mat_wood, col, bevel=0.01)

    # Tall X-braced timber trestle bents reaching down to sunken pit floor + side handrails!
    n_bents = 7
    for k in range(n_bents):
        t = k / (n_bents - 1)
        px, py = v1.x + dv.x * t, v1.y + dv.y * t
        for sgn in (-1, 1):
            ox, oy = nx * sgn * (width * 0.44), ny * sgn * (width * 0.44)
            # Handrail post
            cp.add_box(f"{name}_RPost_{k}_{sgn}", (px + ox, py + oy, v1.z + 0.55), (0.16, 0.16, 1.15), (0, 0, yaw), mat_wood, col, bevel=0.01)
            # Full-height trestle leg at key bents (1, 3, 5)
            if k in (1, 3, 5):
                cp.add_box(f"{name}_Leg_{k}_{sgn}", (px + ox, py + oy, (v1.z + z_pit) * 0.5),
                           (0.26, 0.26, v1.z - z_pit), (0, 0, yaw), mat_wood, col, bevel=0.02)
        # Truss diagonal web struts along both sides between consecutive bents!
        if k > 0:
            tp = (k - 1) / (n_bents - 1)
            qx, qy = v1.x + dv.x * tp, v1.y + dv.y * tp
            for sgn in (-1, 1):
                ox, oy = nx * sgn * (width * 0.44), ny * sgn * (width * 0.44)
                # Double rails
                for rh in (0.48, 0.98):
                    cp.add_cyl(f"{name}_Rail_{k}_{sgn}_{rh:.1f}", (qx + ox, qy + oy, v1.z + rh), (px + ox, py + oy, v1.z + rh), 0.055, 0.055, mat_wood, col, 6)
                # X-truss diagonal braces below deck
                cp.add_cyl(f"{name}_Diag1_{k}_{sgn}", (qx + ox, qy + oy, v1.z - 0.22), (px + ox, py + oy, v1.z - 1.32), 0.075, 0.075, mat_wood, col, 6)
                cp.add_cyl(f"{name}_Diag2_{k}_{sgn}", (qx + ox, qy + oy, v1.z - 1.32), (px + ox, py + oy, v1.z - 0.22), 0.075, 0.075, mat_wood, col, 6)


def build_p16_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = random.Random(11601)

    cp.setup_overcast_hdri_world(scene, strength=1.42, rot_deg=124.0, sun_elev=36.0, sun_azim=132.0, sun_energy=1.55)
    cp.setup_cinema_render(scene, samples=128, mist_start=22.0, mist_depth=90.0,
                           mist_color=(0.70, 0.72, 0.70), mist_strength=0.25, exposure=0.08)

    c_pit = cp.make_col("P16_SunkenPit_Cloisters")
    c_brg = cp.make_col("P16_ElevatedTrestleBridge")
    c_fnd = cp.make_col("P16_PitFurnaces_Molten")
    c_cam = cp.make_col("P16_Camera")

    # World-Space BOX PBR Materials
    mat_dirt   = cp.make_box_pbr_mat("P16_PitFloorDirt",  "brown_mud_rocks_01", scale=0.40, sat=0.62, val=0.52, rough_bias=0.04, bump_str=0.52, wet_puddle=0.25)
    mat_earth  = cp.make_box_pbr_mat("P16_PitEarthWall",  "sandstone_cracks", scale=0.26, sat=0.76, val=0.66, rough_bias=0.12, bump_str=0.62)
    mat_stone  = cp.make_box_pbr_mat("P16_PitSteps",      "mossy_stone_wall", scale=0.44, sat=0.44, val=0.76, rough_bias=0.02, bump_str=0.58, moss_tint=0.25)
    mat_wood   = cp.make_box_pbr_mat("P16_BridgeTimber",  "rough_wood", scale=0.52, sat=0.46, val=0.34, rough_bias=0.06, bump_str=0.50)
    mat_tile   = cp.make_box_pbr_mat("P16_CloisterTile",  "clay_roof_tiles_02", scale=0.44, sat=0.18, val=0.42, rough_bias=0.04, bump_str=0.46)
    mat_bronze = cp.make_box_pbr_mat("P16_PatinaBronze",  "green_metal_rust", scale=0.78, sat=0.70, val=0.44, metallic=0.76, rough_bias=-0.16, bump_str=0.36)
    mat_char, mat_flame, mat_smoke = cp.make_fire_and_charcoal_mats("P16")

    mat_molt = bpy.data.materials.new("P16_MoltenBronze")
    mat_molt.use_nodes = True
    ntm = mat_molt.node_tree
    ntm.nodes.clear()
    om = ntm.nodes.new("ShaderNodeOutputMaterial")
    bs_m = ntm.nodes.new("ShaderNodeBsdfPrincipled")
    bs_m.inputs["Base Color"].default_value = (0.04, 0.02, 0.015, 1.0)
    bs_m.inputs["Roughness"].default_value = 0.55
    tex_m = ntm.nodes.new("ShaderNodeTexCoord")
    ns_m = ntm.nodes.new("ShaderNodeTexNoise")
    ns_m.inputs["Scale"].default_value = 4.8
    ns_m.inputs["Detail"].default_value = 6.0
    ramp_m = ntm.nodes.new("ShaderNodeValToRGB")
    ramp_m.color_ramp.elements[0].position = 0.36
    ramp_m.color_ramp.elements[0].color = (0.04, 0.01, 0.002, 1.0)
    ramp_m.color_ramp.elements[1].position = 0.78
    ramp_m.color_ramp.elements[1].color = (1.0, 0.36, 0.02, 1.0)
    ntm.links.new(tex_m.outputs["Object"], ns_m.inputs["Vector"])
    ntm.links.new(ns_m.outputs["Fac"], ramp_m.inputs["Fac"])
    ntm.links.new(ramp_m.outputs["Color"], bs_m.inputs["Emission Color"])
    bs_m.inputs["Emission Strength"].default_value = 5.5
    ntm.links.new(bs_m.outputs["BSDF"], om.inputs["Surface"])

    cc0 = cp.CC0Library()
    c_env = cp.make_col("P16_EnclosingFoundry_Env")

    # 1. Deep Sunken Smelting Pit (Floor Z=-5.4m, Upper Rampart Walkways Z=0.0m!)
    z_pit = -5.4
    cp.add_box("SunkenPitFloor", (0.0, 6.0, z_pit - 0.30), (26.0, 26.0, 0.60), (0, 0, 0), mat_dirt, c_pit, bevel=0.0)
    # Four Massive Battered Rammed-Earth Pit Retaining Walls + Upper Covered Rampart Cloisters!
    cp.add_box("UpperDeck_North", (  0.0, 15.8, -2.7), (32.0, 6.4, 5.4), (0, 0, 0), mat_earth, c_pit, bevel=0.04)
    cp.add_box("UpperDeck_East",  ( 11.2,  5.5, -2.7), ( 6.4, 24.0, 5.4), (0, 0, 0), mat_earth, c_pit, bevel=0.04)
    cp.add_box("UpperDeck_West",  (-11.2,  5.5, -2.7), ( 6.4, 24.0, 5.4), (0, 0, 0), mat_earth, c_pit, bevel=0.04)
    cp.add_box("UpperDeck_South", (  0.0, -5.8, -2.7), (32.0, 6.4, 5.4), (0, 0, 0), mat_earth, c_pit, bevel=0.04)
    # Solid enclosing rammed-earth cloister back-walls + distant foundry fortress roofs & trees (NO white sky gap!)
    cp.add_box("CloisterBackWall_N", (  0.0, 18.8, 2.2), (32.0, 0.9, 4.5), (0, 0, 0), mat_earth, c_env, bevel=0.04)
    cp.add_box("CloisterBackWall_E", ( 14.2,  6.0, 2.2), ( 0.9, 26.0, 4.5), (0, 0, 0), mat_earth, c_env, bevel=0.04)
    cp.add_box("CloisterBackWall_W", (-14.2,  6.0, 2.2), ( 0.9, 26.0, 4.5), (0, 0, 0), mat_earth, c_env, bevel=0.04)
    cp.build_zhou_timber_shed("DistFoundryHall_N", (-4.5, 25.5, 2.2), 18.0, 7.5, 4.8, 4.8, 0.0, mat_wood, mat_tile, mat_stone, c_env, n_cols_x=5, gable=True, ridge_h=2.4)
    cp.build_zhou_timber_shed("DistFoundryHall_E", (20.5, 16.5, 1.8), 14.0, 6.8, 4.5, 4.5, -25.0, mat_wood, mat_tile, mat_stone, c_env, n_cols_x=4, gable=True, ridge_h=2.2)
    for i, (k, loc, sc) in enumerate([
        ("tree1", ( 9.5, 24.5, 0.0), 2.4), ("tree2", (-14.5, 24.0, 0.0), 2.3),
        ("tree1", (21.5,  5.5, 0.0), 2.2),
    ]):
        cc0.spawn(k, f"P16_Tree_{i}", loc, scale=sc, rot_deg=(0, 0, rng.uniform(0, 360)), col=c_env)
    # Upper 3-wing grey-tile covered rampart galleries framing the pit top (Z=0.0m)!
    cp.build_zhou_timber_shed("UpperCloister_N", (  0.0, 16.5, 0.0), 26.0, 4.4, 3.6, 4.2, 0.0,   mat_wood, mat_tile, mat_stone, c_pit, n_cols_x=8)
    cp.build_zhou_timber_shed("UpperCloister_W", (-11.8,  6.0, 0.0), 22.0, 4.4, 3.6, 4.2, 90.0,  mat_wood, mat_tile, mat_stone, c_pit, n_cols_x=6)
    cp.build_zhou_timber_shed("UpperCloister_E", ( 11.8,  6.0, 0.0), 22.0, 4.4, 3.6, 4.2, -90.0, mat_wood, mat_tile, mat_stone, c_pit, n_cols_x=6)
    # Protruding square timber beam-ends in the right rammed-earth pit wall!
    for by in range(-1, 12, 3):
        cp.add_box(f"PitWallBeam_{by}", (7.75, by, -0.85), (0.85, 0.24, 0.24), (0, 0, 0), mat_wood, c_pit, bevel=0.015)

    # 2. HERO CENTERPIECE: Elevated Heavy-Timber X-Braced Ore Transport Trestle Bridge Spanning the Pit!
    build_trestle_bridge("P16_HeroOreBridge", (-8.5, 0.2, 0.05), (8.5, 11.2, 0.05), 3.15, z_pit, mat_wood, c_brg)
    # Two authentic open-bed wooden ore carts filled with green bronze ore chunks on the bridge deck!
    yaw_b = math.radians(33.0)
    ca_b, sa_b = math.cos(yaw_b), math.sin(yaw_b)
    for idx, (cx, cy) in enumerate([(-2.8, 3.8), (3.4, 7.8)]):
        cp.add_box(f"CartBed_{idx}", (cx, cy, 0.42), (1.38, 0.88, 0.08), (0, 0, 33), mat_wood, c_brg, bevel=0.01)
        for sgn in (-0.42, 0.42):
            cp.add_box(f"CartSide_{idx}_{sgn:+.1f}", (cx - sa_b * sgn, cy + ca_b * sgn, 0.64), (1.38, 0.07, 0.42), (0, 0, 33), mat_wood, c_brg, bevel=0.01)
        for sgn in (-0.66, 0.66):
            cp.add_box(f"CartEnd_{idx}_{sgn:+.1f}", (cx + ca_b * sgn, cy + sa_b * sgn, 0.64), (0.07, 0.88, 0.42), (0, 0, 33), mat_wood, c_brg, bevel=0.01)
        # Bronze ore chunks heaped inside cart
        for oi in range(5):
            cp.add_box(f"OreChunk_{idx}_{oi}", (cx + rng.uniform(-0.35, 0.35), cy + rng.uniform(-0.22, 0.22), 0.62 + rng.uniform(0.0, 0.14)),
                       (0.28, 0.24, 0.22), (rng.uniform(0, 45), rng.uniform(0, 45), rng.uniform(0, 90)), mat_bronze, c_brg, bevel=0.04)
        for sgn in (-0.52, 0.52):
            wx, wy = cx - sa_b * sgn, cy + ca_b * sgn
            cp.add_cyl(f"BCWheel_{idx}_{sgn:+.1f}", (wx - sa_b * 0.04, wy + ca_b * 0.04, 0.38),
                       (wx + sa_b * 0.04, wy - ca_b * 0.04, 0.38), 0.36, 0.36, mat_wood, c_brg, 14)

    # 3. Sunken Pit Floor: 3 Realistic Charcoal-Ember Clay Blast Furnaces (NO Clipped White Boxes!)
    furn_specs = [
        ("PitFurn_FG",  (0.4,  2.8, z_pit), 1.35),
        ("PitFurn_R1",  (3.6,  8.6, z_pit), 1.25),
        ("PitFurn_R2",  (5.8,  6.2, z_pit), 1.30),
    ]
    for fn, fl, fsc in furn_specs:
        fx, fy, fz = fl
        cp.add_cyl(f"{fn}_Base", (fx, fy, fz), (fx, fy, fz + 0.45 * fsc), 1.18 * fsc, 1.12 * fsc, mat_stone, c_fnd, 14)
        cp.add_cyl(f"{fn}_Body", (fx, fy, fz + 0.40 * fsc), (fx, fy, fz + 2.45 * fsc), 1.04 * fsc, 0.56 * fsc, mat_earth, c_fnd, 16)
        # Recessed dark charcoal + glowing ember rim top & stone-framed hearth mouth with curled flames!
        cp.add_cyl(f"{fn}_TopChar", (fx, fy, fz + 2.38 * fsc), (fx, fy, fz + 2.46 * fsc), 0.44 * fsc, 0.44 * fsc, mat_char, c_fnd, 12)
        cp.add_box(f"{fn}_HearthFrame", (fx - 0.52 * fsc, fy - 0.68 * fsc, fz + 0.68 * fsc), (0.76 * fsc, 0.44 * fsc, 0.92 * fsc), (0, 0, -24), mat_stone, c_fnd, bevel=0.03)
        cp.add_box(f"{fn}_HearthCoal",  (fx - 0.58 * fsc, fy - 0.74 * fsc, fz + 0.62 * fsc), (0.48 * fsc, 0.28 * fsc, 0.62 * fsc), (0, 0, -24), mat_molt, c_fnd, bevel=0.02)
        # Curled translucent flame tongues licking out of furnace crown & mouth!
        for fl_i in range(3):
            cp.add_cyl(f"{fn}_Flame_{fl_i}",
                       (fx + rng.uniform(-0.18, 0.18), fy + rng.uniform(-0.18, 0.18), fz + 2.42 * fsc),
                       (fx + rng.uniform(-0.24, 0.24), fy + rng.uniform(-0.24, 0.24), fz + 2.95 * fsc),
                       0.22 * fsc, 0.03, mat_flame, c_fnd, 7)
        cp.add_safe_point_light(f"{fn}_FireLight", (fx - 0.85, fy - 1.15, fz + 1.25), 420.0, (1.0, 0.40, 0.05), 0.55, c_fnd)
        # Rising smoke wisp up toward bridge underside
        bm_s = bmesh.new()
        bmesh.ops.create_icosphere(bm_s, subdivisions=2, radius=0.9)
        bmesh.ops.scale(bm_s, vec=(0.85, 0.85, 2.5), verts=bm_s.verts)
        ms = bpy.data.meshes.new(f"{fn}_Smoke")
        bm_s.to_mesh(ms)
        bm_s.free()
        os_ = bpy.data.objects.new(f"{fn}_Smoke", ms)
        os_.location = (fx, fy, fz + 4.8)
        os_.data.materials.append(mat_smoke)
        os_.visible_shadow = False
        os_.visible_glossy = False
        c_fnd.objects.link(os_)

    # Glowing molten bronze sunken casting pit & stone stair steps in center pit floor!
    cp.add_box("CenterCastPit_Curb", (-0.8, 0.2, z_pit + 0.35), (3.6, 3.2, 0.70), (0, 0, 24), mat_stone, c_fnd, bevel=0.04)
    cp.add_box("CenterCastPit_Glow", (-0.8, 0.2, z_pit + 0.66), (2.2, 1.9, 0.14), (0, 0, 24), mat_molt, c_fnd, bevel=0.02)
    cp.add_safe_point_light("CastPit_Bounce", (-0.8, 0.2, z_pit + 1.6), 460.0, (1.0, 0.40, 0.06), 0.75, c_fnd)
    # Stone pit stairs descending on left & right of furnaces
    for st in range(5):
        cp.add_box(f"PitStepL_{st}", (-3.4 + st * 0.35, 2.8, z_pit + 0.85 - st * 0.18), (0.40, 2.2, 0.20), (0, 0, 22), mat_stone, c_fnd, bevel=0.02)
        cp.add_box(f"PitStepR_{st}", ( 2.6 + st * 0.35, 1.8, z_pit + 0.85 - st * 0.18), (0.40, 2.2, 0.20), (0, 0, -22), mat_stone, c_fnd, bevel=0.02)

    # 20mm Dramatic High-Angle Industrial Bridge-Over-Foundry-Pit Camera!
    cam_d = bpy.data.cameras.new("P16_HeroCam")
    cam_d.lens = 20.0
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 220.0
    cam_o = bpy.data.objects.new("P16_HeroCam", cam_d)
    cam_o.location = (-3.8, -5.2, 2.85)
    direction = Vector((1.8, 6.2, -1.85)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c_cam.objects.link(cam_o)
    scene.camera = cam_o

    out_jpg = os.path.join(ZONES_DIR, "P16_西城垣马道与跨坊运铜木栈桥.jpg")
    out_blend = os.path.join(ZONES_DIR, "P16_西城垣马道与跨坊运铜木栈桥.blend")
    scene.render.filepath = out_jpg
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] P16 v1 Cinema Elevated Ore Trestle Bridge Over Smelting Pit rendered: {out_jpg}")


if __name__ == "__main__":
    build_p16_scene()
