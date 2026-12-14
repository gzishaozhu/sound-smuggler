import os, sys, math
import bpy, bmesh
from mathutils import Matrix, Vector

SCRIPT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import m04_film_aaa_lib as lib

PANO_OUT_DIR = os.path.join(SCRIPT_DIR, "04_FilmAAA_07_ZonePanoramas")
os.makedirs(PANO_OUT_DIR, exist_ok=True)


def add_vertical_qin_banner(name, x, y, z_top, w, h, rot_z, mats, col):
    bm = bmesh.new(); nx, ny = 6, 14; grid = []
    for iy in range(ny + 1):
        v = iy / ny; z = -v * h; row = []
        for ix in range(nx + 1):
            u = ix / nx; lx = (u - 0.5) * w
            row.append(bm.verts.new((lx, 0.10 * math.sin(v * math.pi * 2.1 + u) * v, z)))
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
    obj.location = (x, y, z_top); obj.rotation_euler = (0.0, 0.0, rot_z)
    obj.data.materials.append(mats["gold_banner"])
    for p in mesh.polygons:
        p.use_smooth = True
    col.objects.link(obj)


def add_distant_hill_beacon(name, cx, cy, cz, mats, col, lcol, scale=1.0):
    lib.add_box(f"{name}_Tower", cx - 3.6 * scale, cx + 3.6 * scale, cy - 3.6 * scale, cy + 3.6 * scale, cz - 6.0, cz + 7.5 * scale, mats["ashlar"], col, 0.05)
    lib.add_vol_fire_volume((cx, cy, cz + 8.6 * scale), 1.8 * scale, 1.8 * scale, 3.2 * scale, mats["fire"], col)
    m_sm = lib.make_volumetric_smoke_plume(f"{name}_Smoke", density=1.15, color=(0.16, 0.18, 0.20))
    bm_sm = bmesh.new(); bmesh.ops.create_cube(bm_sm, size=2.0)
    for v in bm_sm.verts:
        v.co.z = (v.co.z + 1.0) * 0.5
    mesh_sm = bpy.data.meshes.new(f"{name}_SmokeMesh"); bm_sm.to_mesh(mesh_sm); bm_sm.free()
    obj_sm = bpy.data.objects.new(mesh_sm.name, mesh_sm)
    obj_sm.location = (cx + 1.0 * scale, cy, cz + 9.2 * scale)
    obj_sm.scale = (6.5 * scale, 6.5 * scale, 22.0 * scale)
    obj_sm.rotation_euler = (0.0, math.radians(38), 0.0)
    obj_sm.data.materials.append(m_sm); col.objects.link(obj_sm)


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=128, exposure=0.28)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(44, -14, -22), sun_energy=2.3,
                                 mist_center=(0, 145, 16), mist_size=(340, 340, 110), mist_density=0.0042, mist_y_fade=True)
    mats = lib.make_standard_palette()
    # Weathered northern Qinling grassland-loess plains material for Z25 vista
    mats["plains"] = lib.make_qin_stone(
        "P06_QinPlains", "lichen_rock", uv_scale=0.05, val=0.42, sat=0.55,
        tint_rgb=(0.68, 0.66, 0.48), bump_str=0.65, ao_fac=0.55, streak_fac=0.15
    )

    # 1. Foreground Wet Flagstone Pass Road & Expansive Northern Qinling Plains + Winding Qin Zhidao Highway!
    lib.add_flagstones(-7.4, 7.4, -30.0, 24.0, 0.0, mats["road_wet"], mats["mortar"], col, tile_w=1.7, tile_h=1.45, seed=606)
    for rx in (-2.4, 2.4):
        lib.add_box(f"NorthRut_{rx}", rx - 0.16, rx + 0.16, -28.0, 22.0, -0.02, 0.04, mats["mortar"], col, 0.0)

    # Continuous sweeping northern plains terrain starting at y=-24m (ZERO white gap slivers!)
    bm_pl = bmesh.new(); nx, ny = 84, 84; pg = []
    for iy in range(ny + 1):
        ty = iy / ny; y = -24.0 + ty * 346.0; row = []
        for ix in range(nx + 1):
            tx = ix / nx; x = -190.0 + tx * 380.0
            road_cx = 8.0 * math.sin(max(0.0, y - 12.0) * 0.016)
            dr = abs(x - road_cx)
            hill_fac = min(1.0, max(0.0, (dr - 9.0) / 38.0)) ** 1.25 * min(1.0, max(0.0, (y - 4.0) / 24.0))
            h_roll = hill_fac * (10.5 + 8.5 * math.sin(x * 0.028 + y * 0.018) + 5.2 * math.cos(x * 0.055 - y * 0.032))
            h_bl = 24.0 * math.exp(-((x + 58.0) / 24.0) ** 2 - ((y - 98.0) / 24.0) ** 2)
            h_br = 22.0 * math.exp(-((x - 64.0) / 24.0) ** 2 - ((y - 108.0) / 26.0) ** 2)
            h_far = max(0.0, (y - 180.0) * 0.08)
            z = -0.25 + h_roll + h_bl + h_br + h_far
            row.append(bm_pl.verts.new((x, y, z)))
        pg.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm_pl.faces.new((pg[iy][ix], pg[iy][ix + 1], pg[iy + 1][ix + 1], pg[iy + 1][ix]))
    bmesh.ops.recalc_face_normals(bm_pl, faces=bm_pl.faces)
    lib.finalize("P06_QinPlainsTerrain", bm_pl, (0, 0, 0), mats["plains"], col, uv=0.06, smooth=True)

    # Winding stone Qin Zhidao highway ribbon continuing across the northern plains
    bm_rd = bmesh.new()
    for i in range(72):
        y0 = 20.0 + i * 3.8; y1 = y0 + 4.0
        xc0 = 8.0 * math.sin((y0 - 12.0) * 0.016); xc1 = 8.0 * math.sin((y1 - 12.0) * 0.016)
        z0 = 0.05 + max(0.0, (y0 - 180.0) * 0.08); z1 = 0.05 + max(0.0, (y1 - 180.0) * 0.08)
        w = 5.4
        v0 = bm_rd.verts.new((xc0 - w, y0, z0)); v1 = bm_rd.verts.new((xc0 + w, y0, z0))
        v2 = bm_rd.verts.new((xc1 + w, y1, z1)); v3 = bm_rd.verts.new((xc1 - w, y1, z1))
        bm_rd.faces.new((v0, v1, v2, v3))
    lib.finalize("P06_NorthernHighway", bm_rd, (0, 0, 0), mats["road_wet"], col, uv=0.22)

    # Distant northern horizon mountain ranges + 3 smoking hill beacons!
    lib.add_mist_mountain("P06_HorizonL", -85.0, 310.0, 220.0, 52.0, mats["cliff_far"], col, seed=163, z_base=-4.0)
    lib.add_mist_mountain("P06_HorizonC", 18.0, 335.0, 240.0, 48.0, mats["cliff_far"], col, seed=167, z_base=-4.0)
    lib.add_mist_mountain("P06_HorizonR", 115.0, 315.0, 220.0, 56.0, mats["cliff_far"], col, seed=173, z_base=-4.0)
    add_distant_hill_beacon("P06_HillBeaconL", -58.0, 98.0, 26.0, mats, col, lcol, scale=1.2)
    add_distant_hill_beacon("P06_HillBeaconR", 64.0, 108.0, 24.0, mats, col, lcol, scale=1.15)
    add_distant_hill_beacon("P06_HillBeaconFar", 22.0, 225.0, 14.0, mats, col, lcol, scale=0.85)

    # 2. HERO FOREGROUND: Towering Twin Battered North Gate Bastions (Z24)!
    for side in (-1, 1):
        cx = side * 12.2
        bm = bmesh.new()
        v0 = [bm.verts.new((cx - 5.6, -5.8, -1.0)), bm.verts.new((cx + 5.6, -5.8, -1.0)),
              bm.verts.new((cx + 5.6, 5.8, -1.0)), bm.verts.new((cx - 5.6, 5.8, -1.0))]
        v1 = [bm.verts.new((cx - 4.4, -4.6, 15.8)), bm.verts.new((cx + 4.4, -4.6, 15.8)),
              bm.verts.new((cx + 4.4, 4.6, 15.8)), bm.verts.new((cx - 4.4, 4.6, 15.8))]
        bm.faces.new(v0[::-1]); bm.faces.new(v1)
        for i in range(4):
            ni = (i + 1) % 4
            bm.faces.new((v0[i], v0[ni], v1[ni], v1[i]))
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.08, segments=2, affect='EDGES', clamp_overlap=True)
        lib.finalize(f"P06_NorthTower_{side}", bm, (0, 0, 0), mats["ashlar"], col, uv=0.95)
        # Recessed tower doorway on south face
        lib.add_box(f"TowerDoor_{side}", cx - 1.35, cx + 1.35, -5.8, -4.4, 3.6, 7.6, mats["dark_void"], col, 0.02)
        # Corbelled stone overhang + heavy Qin timber-and-stone upper watchhouse (straight stepped cap, NO curved eaves!)
        lib.add_box(f"TowerDeck_{side}", cx - 5.4, cx + 5.4, -5.4, 5.4, 15.6, 16.6, mats["monolith_light"], col, 0.04)
        lib.add_parapet_ring(f"TowerBal_{side}", cx - 5.3, cx + 5.3, -5.3, 5.3, 16.6, mats["planks"], col, merlon_step=1.6)
        lib.add_box(f"TowerHouse_{side}", cx - 3.6, cx + 3.6, -3.6, 3.6, 16.6, 22.8, mats["ashlar"], col, 0.04)
        lib.add_box(f"TowerGrille_{side}", cx - 1.4, cx + 1.4, -3.75, -3.45, 18.8, 21.4, mats["dark_void"], col, 0.01)
        lib.add_box(f"TowerCap1_{side}", cx - 4.8, cx + 4.8, -4.8, 4.8, 22.8, 23.8, mats["monolith"], col, 0.04)
        lib.add_box(f"TowerCap2_{side}", cx - 3.4, cx + 3.4, -3.4, 3.4, 23.8, 25.0, mats["monolith_light"], col, 0.04)

        # Flanking curtain walls & foreground elevated battlement walkways
        wx1, wx2 = (16.5, 42.0) if side > 0 else (-42.0, -16.5)
        lib.add_box(f"NorthCurtain_{side}", wx1, wx2, -3.5, 3.5, -1.0, 9.5, mats["ashlar"], col, 0.06)
        lib.add_corbelled_parapet(f"NorthCurtPar_{side}", wx1, wx2, -3.5, 3.5, 9.5, mats["monolith"], col, merlon_step=1.9)
        fx1, fx2 = (8.8, 18.5) if side > 0 else (-18.5, -8.8)
        lib.add_box(f"ForeWalk_{side}", fx1, fx2, -26.0, -4.5, -1.0, 3.6, mats["ashlar"], col, 0.05)
        lib.add_parapet_ring(f"ForeWalkPar_{side}", fx1, fx2, -26.0, -4.5, 3.6, mats["monolith"], col, merlon_step=1.8)
        # Hanging vertical Qin standards along foreground rampart & curtain
        for bx, by, bz in [(side * 15.2, -7.0, 10.6), (side * 22.0, -4.0, 14.5)]:
            lib.add_box(f"FlagPole_{bx}_{by}", bx - 0.07, bx + 0.07, by - 0.07, by + 0.07, bz - 6.8, bz + 1.2, mats["timber"], col, 0.01)
            add_vertical_qin_banner(f"P06_Banner_{bx}_{by}", bx, by - 0.15, bz, 1.55, 4.2, 0.0, mats, col)

    # 3. Overhead Timber-and-Stone Bridgeway + Massive Spiked Black-Iron Portcullis & Hoisting Chains!
    lib.add_box("BridgeBeamMain", -8.8, 8.8, -3.2, 3.2, 13.8, 15.6, mats["timber"], col, 0.04)
    lib.add_box("BridgeDeckTop", -8.6, 8.6, -3.4, 3.4, 15.6, 16.4, mats["monolith_light"], col, 0.04)
    lib.add_parapet_ring("BridgePar", -8.5, 8.5, -3.3, 3.3, 16.4, mats["monolith"], col, merlon_step=1.6)
    # Massive iron-bar portcullis grid suspended below bridgeway (z = 9.4..14.0m) with sharp iron spikes!
    bm_pt = bmesh.new()
    for ix in range(-7, 8):
        bmesh.ops.create_cube(bm_pt, size=1.0, matrix=Matrix.Translation((ix * 1.05, 0.0, 11.7)) @ Matrix.Diagonal((0.18, 0.22, 4.8, 1.0)))
        bmesh.ops.create_cone(bm_pt, cap_ends=True, segments=6, radius1=0.20, radius2=0.02, depth=1.15,
                              matrix=Matrix.Translation((ix * 1.05, 0.0, 8.8)) @ Matrix.Rotation(math.pi, 4, 'X'))
    for iz in (9.6, 10.9, 12.2, 13.5):
        bmesh.ops.create_cube(bm_pt, size=1.0, matrix=Matrix.Translation((0.0, 0.0, iz)) @ Matrix.Diagonal((15.6, 0.26, 0.20, 1.0)))
    # Overhead diagonal hoisting gantry beams & iron chains
    for side in (-1, 1):
        bmesh.ops.create_cube(bm_pt, size=1.0, matrix=Matrix.Translation((side * 5.8, 0.0, 19.6)) @ Matrix.Diagonal((4.8, 0.34, 0.34, 1.0)))
        bmesh.ops.create_cube(bm_pt, size=1.0, matrix=Matrix.Translation((side * 4.2, 0.0, 16.6)) @ Matrix.Diagonal((0.14, 0.14, 6.2, 1.0)))
    lib.finalize("P06_IronPortcullis", bm_pt, (0, 0, 0), mats["iron"], col, uv=1.0)

    # 4. Warm Braziers, Torches, Patrols & Caravan on Northern Highway
    for bx, by, bz in [(-7.2, -13.5, 0.0), (7.2, -13.5, 0.0), (-5.8, 12.0, 0.0), (5.8, 12.0, 0.0)]:
        lib.add_ding_brazier(bx, by, bz, mats, col, lcol, scale=0.92, energy=3200.0, sparks=True, plinth=True)
    for tx, ty, tz in [(-6.8, -5.2, 4.2), (6.8, -5.2, 4.2), (-6.8, 5.2, 4.2), (6.8, 5.2, 4.2)]:
        lib.add_wall_torch(tx, ty, tz, mats, col, lcol, energy=1200.0, scale=0.95)

    for gx, gy, gz, rot in [
        (-5.8, -8.5, 0.0, 90), (5.8, -8.5, 0.0, -90), (-11.2, -8.0, 3.6, 0), (11.2, -8.0, 3.6, 0),
        (-15.5, -14.0, 3.6, 85), (15.5, -14.0, 3.6, -85), (-1.4, 22.0, 0.0, 0), (1.2, 22.5, 0.0, 0),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose="halberd", rot_z=math.radians(rot))
    # Wheeled wooden supply cart grounded on northern highway
    bm_w = bmesh.new()
    bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((2.8, 34.0, 1.05)) @ Matrix.Diagonal((1.4, 2.5, 0.72, 1.0)))
    for sx in (-0.82, 0.82):
        bmesh.ops.create_cone(bm_w, cap_ends=True, segments=12, radius1=0.62, radius2=0.62, depth=0.14,
                              matrix=Matrix.Translation((2.8 + sx, 34.0, 0.62)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
    lib.finalize("P06_HighwayWagon", bm_w, (0, 0, 0), mats["timber"], col, uv=1.0)

    # 5. Monumental Symmetrical North Gate Vista Camera matching P06 Concept Art
    lib.set_camera(scene, "Cam_P06", loc=(0.0, -33.5, 12.2), target=(0.0, 42.0, 11.2), lens=21.0)
    blend_p = os.path.join(PANO_OUT_DIR, "P06_关北望秦大阙与关外秦川全景_FilmAAA.blend")
    jpg_p = os.path.join(PANO_OUT_DIR, "P06_关北望秦大阙与关外秦川全景_FilmAAA.jpg")
    lib.save_and_render(scene, blend_p, jpg_p)


if __name__ == "__main__":
    main()
