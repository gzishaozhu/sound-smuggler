import os, sys, math
import bpy, bmesh
from mathutils import Matrix, Vector

SCRIPT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import m04_film_aaa_lib as lib

PANO_OUT_DIR = os.path.join(SCRIPT_DIR, "04_FilmAAA_07_ZonePanoramas")
os.makedirs(PANO_OUT_DIR, exist_ok=True)


def make_cliff_waterfall_mat():
    m = bpy.data.materials.new("P07_CliffStream")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.76, 0.86, 0.94, 1.0)
    bs.inputs["Roughness"].default_value = 0.22
    bs.inputs["Emission Color"].default_value = (0.50, 0.68, 0.80, 1.0)
    bs.inputs["Emission Strength"].default_value = 0.30
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (12.0, 2.0, 1.5)
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 7.0; ns.inputs["Detail"].default_value = 8.0
    rm = nt.nodes.new("ShaderNodeValToRGB")
    rm.color_ramp.elements[0].position = 0.32; rm.color_ramp.elements[0].color = (0.06, 0.06, 0.06, 1.0)
    rm.color_ramp.elements[1].position = 0.78; rm.color_ramp.elements[1].color = (0.78, 0.78, 0.78, 1.0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], rm.inputs["Fac"])
    nt.links.new(rm.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bs.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def add_gear_winch(name, cx, cy, z0, mats, col):
    bm = bmesh.new()
    # Base plinth & side cheeks
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, cy, z0 + 0.18)) @ Matrix.Diagonal((1.4, 1.2, 0.36, 1.0)))
    for sy in (-0.42, 0.42):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, cy + sy, z0 + 0.88)) @ Matrix.Diagonal((0.9, 0.16, 1.15, 1.0)))
    # Drum cylinder & gear wheel
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.38, radius2=0.38, depth=0.95,
                          matrix=Matrix.Translation((cx, cy, z0 + 0.92)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=18, radius1=0.62, radius2=0.62, depth=0.14,
                          matrix=Matrix.Translation((cx, cy - 0.52, z0 + 0.92)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
    lib.finalize(name, bm, (0, 0, 0), mats["verdigris"], col, uv=1.0)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=128, exposure=0.52)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(42, -16, -24), sun_energy=2.8,
                                 mist_center=(2, 58, 12), mist_size=(120, 190, 88), mist_density=0.0072, mist_y_fade=True)
    mats = lib.make_standard_palette()

    # 1. Continuous Wet Gorge Rock Floor (SEALS 100% of bottom chasm — ZERO white sky hole!) + Sheer Cliffs
    lib.add_box("P07_SolidGorgeFloor", -28.0, 28.0, -42.0, 210.0, -6.0, -0.55, mats["cliff"], col, 0.0)
    lib.add_stratified_cliff("P07_LeftCliff", -13.5, -36.0, 180.0, -4.0, 58.0, 1.0, mats["cliff"], col, seed=181, ny=95, nz=58, slope_out=2.2, pinch_in=2.4)
    lib.add_stratified_cliff("P07_RightCliff", 15.5, -36.0, 180.0, -4.0, 62.0, -1.0, mats["cliff"], col, seed=191, ny=95, nz=58, slope_out=2.4, pinch_in=2.6)
    lib.add_mist_mountain("P07_DeepGorgeMist1", -2.0, 185.0, 90.0, 56.0, mats["cliff_far"], col, seed=197, z_base=-8.0)
    lib.add_mist_mountain("P07_DeepGorgeMist2", 14.0, 210.0, 110.0, 64.0, mats["cliff_far"], col, seed=199, z_base=-8.0)

    # Keep cliff wall clean & natural wet rock without sharp flat white trickle planes intersecting the walkway!

    # 2. UPPER ESCAPE ROUTE: Cliff-Bolted High-Speed Timber Plankway (Z27) + Recessed Secret Iron-Studded Door (Z26)!
    bm_pl = bmesh.new()
    n_pl = 115
    for i in range(n_pl):
        t = i / n_pl
        y = -24.0 + t * 112.0
        # Gentle cliffside curve ascending slightly then sweeping along the gorge wall
        x_c = -8.2 + 2.4 * math.sin(t * math.pi * 1.15)
        z_d = 9.5 + 4.8 * math.sin(t * math.pi * 0.72) + t * 2.2
        bmesh.ops.create_cube(bm_pl, size=1.0, matrix=Matrix.Translation((x_c, y, z_d)) @ Matrix.Diagonal((3.8, 0.96, 0.22, 1.0)))
        # Heavy timber railing along outer drop edge (1.0m height)
        bmesh.ops.create_cube(bm_pl, size=1.0, matrix=Matrix.Translation((x_c + 1.82, y, z_d + 0.96)) @ Matrix.Diagonal((0.16, 1.05, 0.14, 1.0)))
        bmesh.ops.create_cube(bm_pl, size=1.0, matrix=Matrix.Translation((x_c + 1.82, y, z_d + 0.50)) @ Matrix.Diagonal((0.12, 1.05, 0.10, 1.0)))
        if i % 3 == 0:
            bmesh.ops.create_cube(bm_pl, size=1.0, matrix=Matrix.Translation((x_c + 1.82, y, z_d + 0.52)) @ Matrix.Diagonal((0.18, 0.18, 1.08, 1.0)))
            bmesh.ops.create_cube(bm_pl, size=1.0, matrix=Matrix.Translation((x_c - 0.5, y, z_d - 0.36)) @ Matrix.Diagonal((4.6, 0.28, 0.28, 1.0)))
            bmesh.ops.create_cube(bm_pl, size=1.0,
                                  matrix=Matrix.Translation((x_c - 0.6, y, z_d - 2.2)) @ Matrix.Rotation(math.radians(36), 4, 'Y') @ Matrix.Diagonal((0.30, 0.30, 5.4, 1.0)))
    lib.finalize("P07_EscapePlankway", bm_pl, (0, 0, 0), mats["timber"], col, uv=1.0)

    # Recessed Megalithic Secret Escape Doorway (Z26) carved into the left cliff face at y = -11m!
    lib.add_box("SecretDoorFrameL", -12.6, -9.8, -14.2, -12.6, 10.6, 15.8, mats["ashlar"], col, 0.05)
    lib.add_box("SecretDoorFrameR", -12.6, -9.8, -8.8, -7.2, 10.6, 15.8, mats["ashlar"], col, 0.05)
    lib.add_box("SecretDoorLintel", -12.8, -9.6, -14.6, -6.8, 15.6, 17.0, mats["monolith_light"], col, 0.05)
    lib.add_box("SecretDoorRecess", -14.2, -11.4, -12.8, -8.6, 10.6, 15.8, mats["dark_void"], col, 0.02)
    # Heavy iron-studded dark timber escape door leaf inside recess
    lib.add_box("SecretTimberDoor", -12.5, -11.9, -12.4, -9.0, 10.8, 15.4, mats["planks"], col, 0.03)
    lib.add_box("SecretDoorBar", -11.9, -11.6, -12.2, -9.2, 12.7, 13.0, mats["iron"], col, 0.01)
    lib.add_wall_torch(-11.4, -12.0, 13.4, mats, col, lcol, energy=2200.0, scale=0.85)
    lib.add_wall_torch(-11.4, -9.2, 13.4, mats, col, lcol, energy=1800.0, scale=0.85)

    # 3. LOWER ESCAPE ROUTE: Stone-Vaulted Canal Escape Tunnel & Spiked Bronze Water-Gate (Z28)!
    cx_can = 4.2
    # Shallow wet canal floor & mirror water surface + flanked wet stone embankments
    lib.add_flagstones(-5.5, 13.5, -28.0, 72.0, -0.35, mats["road_wet"], mats["mortar"], col, tile_w=1.5, tile_h=1.35, seed=707)
    lib.add_box("P07_CanalWater", cx_can - 4.4, cx_can + 4.4, -28.0, 96.0, -0.30, 0.12, mats["water"], col, 0.0)
    lib.add_box("P07_EmbLeft", -4.5, cx_can - 4.3, -28.0, 62.0, -0.4, 0.85, mats["monolith"], col, 0.05)
    lib.add_box("P07_EmbRight", cx_can + 4.3, 13.5, -28.0, 62.0, -0.4, 0.85, mats["monolith"], col, 0.05)

    # Massive Arched Portal Wall + Long Exterior Barrel-Vaulted Stone Canal Tunnel curving into the misty gorge!
    lib.add_stone_arch_wall("P07_CanalPortal", cx_can, 4.0, 4.2, 9.2, 4.6, 1.4, 8.2, mats["ashlar"], mats["monolith_light"], col, segs=28)
    lib.add_corbelled_parapet("P07_CanalPar", cx_can - 9.2, cx_can + 9.2, 4.0, 8.2, 8.2, mats["monolith"], col, merlon_step=1.6)
    # Barrel-vaulted stone roof ribs running down the gorge behind the portal (y = 8..92m)
    bm_vt = bmesh.new()
    n_arc = 22; n_len = 36
    r_in = 4.6; r_out = 5.65; z_sp = 1.4
    for iy in range(n_len):
        y0 = 8.0 + iy * 2.4; y1 = y0 + 2.45
        xc0 = cx_can + 4.2 * math.sin(iy * 0.08)
        xc1 = cx_can + 4.2 * math.sin((iy + 1) * 0.08)
        rib_boost = 0.22 if iy % 4 == 0 else 0.0
        for ia in range(n_arc):
            a0 = (ia / n_arc) * math.pi; a1 = ((ia + 1) / n_arc) * math.pi
            r0 = r_out + rib_boost
            p00 = bm_vt.verts.new((xc0 + math.cos(a0) * r0, y0, z_sp + math.sin(a0) * r0))
            p01 = bm_vt.verts.new((xc0 + math.cos(a1) * r0, y0, z_sp + math.sin(a1) * r0))
            p11 = bm_vt.verts.new((xc1 + math.cos(a1) * r0, y1, z_sp + math.sin(a1) * r0))
            p10 = bm_vt.verts.new((xc1 + math.cos(a0) * r0, y1, z_sp + math.sin(a0) * r0))
            bm_vt.faces.new((p00, p01, p11, p10))
    bmesh.ops.recalc_face_normals(bm_vt, faces=bm_vt.faces)
    lib.finalize("P07_BarrelVaultTunnel", bm_vt, (0, 0, 0), mats["ashlar"], col, uv=0.75, smooth=True)

    # Heavy Verdigris Bronze Spiked Lattice Escape Sluice Gate inside portal arch!
    bm_sl = bmesh.new()
    for ix in range(-4, 5):
        gx = cx_can + ix * 0.95
        max_z = z_sp + math.sqrt(max(0.1, 4.55 ** 2 - (ix * 0.95) ** 2))
        if max_z > 3.2:
            bmesh.ops.create_cube(bm_sl, size=1.0, matrix=Matrix.Translation((gx, 5.2, 0.5 * (3.0 + max_z))) @ Matrix.Diagonal((0.16, 0.20, max_z - 3.0, 1.0)))
            bmesh.ops.create_cone(bm_sl, cap_ends=True, segments=6, radius1=0.18, radius2=0.02, depth=0.75,
                                  matrix=Matrix.Translation((gx, 5.2, 2.65)) @ Matrix.Rotation(math.pi, 4, 'X'))
    for iz in (3.1, 4.1, 5.1):
        hw = math.sqrt(max(0.1, 4.55 ** 2 - (iz - z_sp) ** 2))
        bmesh.ops.create_cube(bm_sl, size=1.0, matrix=Matrix.Translation((cx_can, 5.2, iz)) @ Matrix.Diagonal((hw * 1.95, 0.24, 0.16, 1.0)))
    lib.finalize("P07_BronzeWaterGate", bm_sl, (0, 0, 0), mats["verdigris"], col, uv=1.0)

    # Twin Bronze Gear Winches & Chains flanking the canal portal
    add_gear_winch("P07_WinchL", cx_can - 6.2, 1.2, 0.85, mats, col)
    add_gear_winch("P07_WinchR", cx_can + 6.2, 1.2, 0.85, mats, col)
    for sx in (-1, 1):
        lib.add_box(f"WinchChain_{sx}", cx_can + sx * 6.0 - 0.06, cx_can + sx * 6.0 + 0.06, 2.2, 2.35, 1.8, 7.6, mats["iron"], col, 0.01)

    # Warm torches inside tunnel mouth reflecting in water + patrolling escape scouts on both routes!
    lib.add_wall_torch(cx_can - 4.2, 6.2, 3.0, mats, col, lcol, energy=4800.0, scale=0.95)
    lib.add_wall_torch(cx_can + 4.2, 6.2, 3.0, mats, col, lcol, energy=4800.0, scale=0.95)
    lib.add_wall_torch(cx_can - 3.8, 16.0, 3.2, mats, col, lcol, energy=4200.0, scale=0.95)
    lib.add_wall_torch(-7.2, 6.0, 14.5, mats, col, lcol, energy=2600.0, scale=0.85)
    lib.add_wall_torch(-6.5, 22.0, 15.8, mats, col, lcol, energy=2600.0, scale=0.85)
    # Soft canyon skylight fill revealing the curved stone barrel-vault canal roof & timber walkway structure
    ld_sky = bpy.data.lights.new("P07_GorgeSkyFill", type='AREA')
    ld_sky.energy = 8500.0; ld_sky.color = (0.64, 0.80, 0.96); ld_sky.size = 18.0
    lo_sky = bpy.data.objects.new(ld_sky.name, ld_sky); lo_sky.location = (2.0, 4.0, 26.0); lo_sky.visible_glossy = False
    lcol.objects.link(lo_sky)

    for gx, gy, gz, rot in [
        (-6.8, 2.0, 13.0, 10), (-6.2, 6.5, 13.6, 5), (-5.8, 16.0, 14.7, 0), (-5.8, 22.0, 15.2, -5),
        (cx_can - 3.5, -2.5, 0.85, -10), (cx_can + 3.5, -3.2, 0.85, 15), (cx_can + 1.4, -1.0, -0.05, 5),
        (cx_can + 2.2, 12.0, -0.05, 0),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose="halberd", rot_z=math.radians(rot))

    # 4. Dramatic Dual-Level Chasm Panorama Camera matching P07 Concept Art (revealing barrel-vault roof + escape walkway!)
    lib.set_camera(scene, "Cam_P07", loc=(-2.2, -26.5, 13.8), target=(1.8, 18.0, 6.4), lens=21.5)
    blend_p = os.path.join(PANO_OUT_DIR, "P07_余波警戒双撤离秘道群全景_FilmAAA.blend")
    jpg_p = os.path.join(PANO_OUT_DIR, "P07_余波警戒双撤离秘道群全景_FilmAAA.jpg")
    lib.save_and_render(scene, blend_p, jpg_p)


if __name__ == "__main__":
    main()
