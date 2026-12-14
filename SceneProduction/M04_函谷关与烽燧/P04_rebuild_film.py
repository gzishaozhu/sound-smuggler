import os, sys, math
import bpy, bmesh
from mathutils import Matrix, Vector

SCRIPT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import m04_film_aaa_lib as lib

PANO_OUT_DIR = os.path.join(SCRIPT_DIR, "04_FilmAAA_07_ZonePanoramas")
os.makedirs(PANO_OUT_DIR, exist_ok=True)


def add_pavise_shield_row(name, x, y1, y2, z0, face_sign, mats, col, count=5):
    """Row of tall Qin rectangular bronze-rimmed pavise war shields leaning along barbican courtyard walls."""
    bm_w = bmesh.new(); bm_b = bmesh.new()
    step = (y2 - y1) / max(1, count - 1)
    for i in range(count):
        yy = y1 + i * step
        mat = Matrix.Translation((x, yy, z0 + 1.05)) @ Matrix.Rotation(math.radians(face_sign * -10), 4, 'Y')
        bmesh.ops.create_cube(bm_w, size=1.0, matrix=mat @ Matrix.Diagonal((0.12, 0.92, 2.15, 1.0)))
        bmesh.ops.create_uvsphere(bm_b, u_segments=10, v_segments=6, radius=0.22,
                                  matrix=mat @ Matrix.Translation((face_sign * 0.08, 0.0, 0.05)) @ Matrix.Diagonal((0.45, 1.0, 1.0, 1.0)))
        for sz in (-0.98, 0.98):
            bmesh.ops.create_cube(bm_b, size=1.0, matrix=mat @ Matrix.Translation((face_sign * 0.03, 0.0, sz)) @ Matrix.Diagonal((0.15, 0.96, 0.10, 1.0)))
    lib.finalize(f"{name}_Wood", bm_w, (0, 0, 0), mats["timber"], col, uv=1.0)
    lib.finalize(f"{name}_Bronze", bm_b, (0, 0, 0), mats["bronze"], col, uv=1.0)


def add_vertical_qin_banner(name, x, y, z_top, w, h, rot_z, mats, col):
    bm = bmesh.new()
    nx, ny = 6, 14
    grid = []
    for iy in range(ny + 1):
        v = iy / ny
        z = z_top - v * h
        row = []
        for ix in range(nx + 1):
            u = ix / nx
            lx = (u - 0.5) * w
            wave = 0.08 * math.sin(v * math.pi * 2.0 + u) * v
            row.append(bm.verts.new((lx, wave, z - z_top)))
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
    obj.location = (x, y, z_top)
    obj.rotation_euler = (0.0, 0.0, rot_z)
    obj.data.materials.append(mats["gold_banner"])
    for p in mesh.polygons:
        p.use_smooth = True
    col.objects.link(obj)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=128, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(40, -18, -22), sun_energy=2.2,
                                 mist_center=(0, 68, 22), mist_size=(180, 220, 96), mist_density=0.0058, mist_y_fade=True)
    mats = lib.make_standard_palette()

    # 1. Grand Sunken Wet-Flagstone Barbican Courtyard (Z15) + Crossed Bronze Acoustic Guide Channels!
    lib.add_flagstones(-22.0, 22.0, -34.0, 32.0, 0.0, mats["road_wet"], mats["mortar"], col, tile_w=1.85, tile_h=1.55, seed=404)
    # Recessed crossed bronze acoustic slots & central resonance bronze medallion
    lib.add_box("AcousticSlotNS_L", -0.62, -0.34, -32.0, 26.0, -0.02, 0.05, mats["bronze"], col, 0.01)
    lib.add_box("AcousticSlotNS_R", 0.34, 0.62, -32.0, 26.0, -0.02, 0.05, mats["bronze"], col, 0.01)
    lib.add_box("AcousticSlotEW_S", -20.0, 20.0, -7.62, -7.34, -0.02, 0.05, mats["bronze"], col, 0.01)
    lib.add_box("AcousticSlotEW_N", -20.0, 20.0, -6.66, -6.38, -0.02, 0.05, mats["bronze"], col, 0.01)
    bm_med = bmesh.new()
    bmesh.ops.create_cone(bm_med, cap_ends=True, segments=28, radius1=2.2, radius2=2.2, depth=0.08, matrix=Matrix.Translation((0.0, -7.0, 0.03)))
    lib.finalize("P04_ResonanceMedallion", bm_med, (0, 0, 0), mats["bronze"], col, uv=1.0)

    # 2. Towering Canyon Cliffs & Misty Gorge Background
    lib.add_stratified_cliff("P04_LeftCliff", -34.0, -40.0, 190.0, -2.0, 82.0, 1.0, mats["cliff"], col, seed=101, ny=95, nz=58, slope_out=6.5, pinch_in=3.5)
    lib.add_stratified_cliff("P04_RightCliff", 34.0, -40.0, 190.0, -2.0, 82.0, -1.0, mats["cliff"], col, seed=109, ny=95, nz=58, slope_out=6.5, pinch_in=3.5)
    lib.add_mist_mountain("P04_FarGorgeL", -16.0, 185.0, 110.0, 66.0, mats["cliff_far"], col, seed=113, z_base=-6.0)
    lib.add_mist_mountain("P04_FarGorgeR", 20.0, 205.0, 125.0, 72.0, mats["cliff_far"], col, seed=127, z_base=-6.0)

    # 3. Left & Right Flanking Barbican Ramparts, Corner Watchtowers & Symmetrical Climbing Stairs!
    for side in (-1, 1):
        wx1, wx2 = (side * 19.5, side * 26.5) if side > 0 else (-26.5, -19.5)
        lib.add_box(f"BarbWall_{side}", wx1, wx2, -32.0, 26.0, -1.0, 7.6, mats["ashlar"], col, 0.06)
        lib.add_parapet_ring(f"BarbWallPar_{side}", wx1, wx2, -32.0, 26.0, 7.6, mats["monolith"], col, merlon_step=1.9)
        # Side arched barracks doorway in lower barbican wall
        dx1, dx2 = (18.8, 20.2) if side > 0 else (-20.2, -18.8)
        lib.add_box(f"BarbSideDoor_{side}", dx1, dx2, -12.5, -7.8, 0.0, 4.6, mats["dark_void"], col, 0.02)
        # Corner watchtower where side wall joins rear curtain wall
        tx = side * 23.0
        lib.add_box(f"BarbCornerTw_{side}", tx - 4.4, tx + 4.4, 21.0, 30.0, 0.0, 14.8, mats["ashlar"], col, 0.06)
        lib.add_parapet_ring(f"BarbCornerPar_{side}", tx - 4.4, tx + 4.4, 21.0, 30.0, 14.8, mats["monolith"], col, merlon_step=1.7)
        # Rear flanking curtain wall behind stairs
        rx1, rx2 = (12.0, 34.0) if side > 0 else (-34.0, -12.0)
        lib.add_box(f"RearCurtain_{side}", rx1, rx2, 24.0, 32.0, 0.0, 13.5, mats["ashlar"], col, 0.06)
        lib.add_corbelled_parapet(f"RearCurtainPar_{side}", rx1, rx2, 24.0, 32.0, 13.5, mats["monolith"], col, merlon_step=1.95)
        # Grand climbing stone staircase from side rampart (z=7.6) up to Main Pass deck (z=16.0)
        bm_st = bmesh.new()
        for s in range(18):
            t = s / 18.0
            zh = 7.6 + t * 8.4
            sx_pos = side * (19.0 - t * 6.5)
            bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Translation((sx_pos, 14.0 + t * 10.0, 0.5 * zh)) @ Matrix.Diagonal((3.6, 0.88, zh, 1.0)))
        lib.finalize(f"P04_GrandStair_{side}", bm_st, (0, 0, 0), mats["ashlar"], col, uv=0.9)
        # Vertical banners & pavise shield rows along courtyard walls
        add_pavise_shield_row(f"P04_Shields_{side}_A", side * 18.6, -24.0, -15.0, 0.0, -side, mats, col, count=5)
        add_pavise_shield_row(f"P04_Shields_{side}_B", side * 18.6, -3.5, 6.5, 0.0, -side, mats, col, count=6)
        for by in (-22.0, -15.5, -2.0, 6.0):
            add_vertical_qin_banner(f"P04_WallBanner_{side}_{by}", side * 19.1, by, 6.6, 1.25, 3.8, math.radians(-90 * side), mats, col)

    # 4. HERO CENTERPIECE: Towering Hangu Main Gatehouse & Colossal War Drum Pavilion (Z17)!
    # Massive battered main gate bastion (x = -14..14, y = 22..36, z = 0..16.2m)
    lib.add_stone_arch_wall("P04_MainGateWall", 0.0, 22.0, 13.5, 13.5, 5.2, 6.2, 16.2, mats["ashlar"], mats["monolith_light"], col, segs=28)
    # Recessed black iron-studded massive double gate leaves
    lib.add_box("P04_MainIronGate", -5.2, 5.2, 24.8, 25.8, 0.0, 11.4, mats["iron"], col, 0.03)
    bm_st2 = bmesh.new()
    for iz in range(1, 10):
        for ix in range(-4, 5):
            if ix != 0:
                bmesh.ops.create_uvsphere(bm_st2, u_segments=6, v_segments=4, radius=0.14, matrix=Matrix.Translation((ix * 1.05, 24.72, iz * 1.05)))
    lib.finalize("P04_GateStuds", bm_st2, (0, 0, 0), mats["bronze"], col, auto_uv=False)
    # Twin flanking battered gate buttresses
    for sx in (-10.2, 10.2):
        lib.add_box(f"MainButtress_{sx}", sx - 3.8, sx + 3.8, 20.4, 24.0, 0.0, 16.2, mats["ashlar"], col, 0.06)
    lib.add_parapet_ring("MainGatePar", -14.0, 14.0, 20.4, 35.5, 16.2, mats["monolith"], col, merlon_step=1.85)

    # Tier 2: Colonnaded Dark-Timber Qin Drum Pavilion (z = 16.2..23.2m, heavy straight Qin beams & stone deck!)
    lib.add_box("DrumPavBase", -10.2, 10.2, 22.2, 33.8, 16.2, 17.4, mats["monolith_light"], col, 0.04)
    lib.add_box("DrumPavCore", -7.2, 7.2, 25.0, 32.0, 17.4, 22.6, mats["timber"], col, 0.04)
    for sx in (-9.2, -5.6, -2.0, 2.0, 5.6, 9.2):
        lib.add_box(f"PavColF_{sx}", sx - 0.34, sx + 0.34, 22.8, 23.5, 17.4, 22.8, mats["timber"], col, 0.02)
        lib.add_box(f"PavColB_{sx}", sx - 0.34, sx + 0.34, 32.5, 33.2, 17.4, 22.8, mats["timber"], col, 0.02)
    lib.add_box("DrumPavLintel", -11.2, 11.2, 21.8, 34.2, 22.6, 23.6, mats["planks"], col, 0.04)
    lib.add_box("DrumPavDeck", -11.6, 11.6, 21.4, 34.6, 23.6, 24.4, mats["monolith_light"], col, 0.04)
    lib.add_parapet_ring("DrumPavPar", -11.4, 11.4, 21.6, 34.4, 24.4, mats["monolith"], col, merlon_step=1.6)

    # Tier 3: COLOSSAL 7.2m QIN WAR DRUM crowning the main gatehouse + Drummers + Braziers + Crisp Qin Banners!
    lib.add_qin_war_drum(0.0, 26.8, 24.4, 3.85, mats, col, rot_z=0.0)
    # Warm key lighting specifically sculpting the massive drum skin face!
    ld_d = bpy.data.lights.new("P04_DrumFaceKey", type='AREA')
    ld_d.energy = 1650.0; ld_d.color = (1.0, 0.72, 0.42); ld_d.size = 6.5
    lo_d = bpy.data.objects.new(ld_d.name, ld_d); lo_d.location = (-2.0, 14.5, 30.5)
    lo_d.rotation_euler = (math.radians(82), 0.0, math.radians(-8)); lo_d.visible_glossy = False
    lcol.objects.link(lo_d)
    for bx in (-7.2, 7.2):
        lib.add_ding_brazier(bx, 24.2, 24.5, mats, col, lcol, scale=1.05, energy=4200.0, sparks=True, plinth=True)
        lib.add_qin_banner(bx * 1.38, 23.2, 25.0, 8.6, mats, col, dir_sign=1.0, tilt_x=0.06, mat_key="banner")
    for gx, gy in [(-4.8, 24.6), (4.8, 24.6)]:
        lib.add_qin_guard(gx, gy, 24.4, mats, col, pose="drummer", rot_z=math.radians(180 if gx > 0 else 0))

    # 5. Courtyard Braziers, War Wagons, Banners & Garrison Troops!
    for bx, by in [
        (-15.0, -14.0), (15.0, -14.0), (-15.0, 0.0), (15.0, 0.0),
        (-15.0, 11.5), (15.0, 11.5), (-6.8, 19.5), (6.8, 19.5),
    ]:
        lib.add_ding_brazier(bx, by, 0.0, mats, col, lcol, scale=0.95, energy=3200.0, sparks=True, plinth=True)
    for fx, fy, fz in [(-22.5, -16.0, 8.6), (22.5, -16.0, 8.6), (-22.5, 6.0, 8.6), (22.5, 6.0, 8.6), (-12.5, 21.5, 17.2), (12.5, 21.5, 17.2)]:
        lib.add_qin_banner(fx, fy, fz, 6.6, mats, col, dir_sign=1.0, tilt_x=0.06, mat_key="banner")

    # Wooden supply carts in courtyard
    bm_ct = bmesh.new()
    for cx, cy, rz in [(-4.2, 6.5, 0.18), (6.5, -2.5, -0.22)]:
        mat = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(rz, 4, 'Z')
        bmesh.ops.create_cube(bm_ct, size=1.0, matrix=mat @ Matrix.Translation((0, 0, 0.95)) @ Matrix.Diagonal((1.5, 2.6, 0.78, 1.0)))
        for sx in (-0.85, 0.85):
            bmesh.ops.create_cone(bm_ct, cap_ends=True, segments=12, radius1=0.60, radius2=0.60, depth=0.14,
                                  matrix=mat @ Matrix.Translation((sx, 0, 0.60)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
    lib.finalize("P04_CourtyardCarts", bm_ct, (0, 0, 0), mats["timber"], col, uv=1.0)

    # Qin soldiers across courtyard & battlements
    for gx, gy, gz, rot in [
        (-7.5, -6.5, 0.0, -10), (-4.5, -4.5, 0.0, 5), (-2.0, 12.0, 0.0, 0), (2.2, 12.0, 0.0, 0),
        (5.0, -6.0, 0.0, 12), (9.5, -10.0, 0.0, 18), (-12.5, -11.0, 0.0, -25), (12.5, 5.0, 0.0, 20),
        (-20.8, -10.0, 7.6, -90), (-20.8, -2.0, 7.6, -90), (20.8, -10.0, 7.6, 90), (20.8, -2.0, 7.6, 90),
        (-7.5, 21.2, 16.2, 0), (7.5, 21.2, 16.2, 0),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose="halberd", rot_z=math.radians(rot))

    # 6. Grand Elevated 3/4 Barbican Courtyard Camera matching P04 Concept Art
    lib.set_camera(scene, "Cam_P04", loc=(-16.5, -31.0, 13.8), target=(2.0, 22.0, 14.5), lens=23.0)

    blend_p = os.path.join(PANO_OUT_DIR, "P04_函谷核心雄关大瓮城与主更鼓重台全景_FilmAAA.blend")
    jpg_p = os.path.join(PANO_OUT_DIR, "P04_函谷核心雄关大瓮城与主更鼓重台全景_FilmAAA.jpg")
    lib.save_and_render(scene, blend_p, jpg_p)


if __name__ == "__main__":
    main()
