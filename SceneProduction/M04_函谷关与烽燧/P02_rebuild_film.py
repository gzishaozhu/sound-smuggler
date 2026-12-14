import os, sys, math
import bpy, bmesh
from mathutils import Matrix, Vector

SCRIPT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import m04_film_aaa_lib as lib

PANO_OUT_DIR = os.path.join(SCRIPT_DIR, "04_FilmAAA_07_ZonePanoramas")
os.makedirs(PANO_OUT_DIR, exist_ok=True)


def add_vertical_qin_banner(name, cx, cy, z_top, w, h, mats, col):
    bm = bmesh.new(); nx, ny = 8, 18; grid = []
    for iy in range(ny + 1):
        v = iy / ny; z = z_top - v * h; row = []
        for ix in range(nx + 1):
            u = ix / nx; x = cx + (u - 0.5) * w
            row.append(bm.verts.new((x, cy - 0.14 * math.sin(v * math.pi * 2.2 + u * 1.4) * v, z)))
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
            uv_layer.data[li].uv = ((co.x - cx) / w + 0.5, 1.0 - (z_top - co.z) / h)
    obj = bpy.data.objects.new(mesh.name, mesh)
    obj.data.materials.append(mats["gold_banner"])
    for p in mesh.polygons:
        p.use_smooth = True
    col.objects.link(obj)


def add_twin_que_tower(name, side, y_c, mats, col, lcol):
    cx = side * 13.5
    bm = bmesh.new()
    v0 = [bm.verts.new((cx - 5.2, y_c - 5.2, -1.0)), bm.verts.new((cx + 5.2, y_c - 5.2, -1.0)),
          bm.verts.new((cx + 5.2, y_c + 5.2, -1.0)), bm.verts.new((cx - 5.2, y_c + 5.2, -1.0))]
    v1 = [bm.verts.new((cx - 4.3, y_c - 4.3, 15.5)), bm.verts.new((cx + 4.3, y_c - 4.3, 15.5)),
          bm.verts.new((cx + 4.3, y_c + 4.3, 15.5)), bm.verts.new((cx - 4.3, y_c + 4.3, 15.5))]
    bm.faces.new(v0[::-1]); bm.faces.new(v1)
    for i in range(4):
        ni = (i + 1) % 4
        bm.faces.new((v0[i], v0[ni], v1[ni], v1[i]))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.08, segments=2, affect='EDGES', clamp_overlap=True)
    lib.finalize(f"{name}_Base", bm, (0, 0, 0), mats["ashlar"], col, uv=0.95)
    lib.add_box(f"{name}_Cornice", cx - 4.9, cx + 4.9, y_c - 4.9, y_c + 4.9, 15.3, 16.4, mats["monolith_light"], col, 0.05)
    lib.add_box(f"{name}_Turret", cx - 3.6, cx + 3.6, y_c - 3.6, y_c + 3.6, 16.4, 22.8, mats["ashlar"], col, 0.05)
    lib.add_box(f"{name}_Cap1", cx - 4.6, cx + 4.6, y_c - 4.6, y_c + 4.6, 22.8, 23.8, mats["monolith"], col, 0.04)
    lib.add_box(f"{name}_Cap2", cx - 3.4, cx + 3.4, y_c - 3.4, y_c + 3.4, 23.8, 25.0, mats["monolith_light"], col, 0.04)
    lib.add_parapet_ring(f"{name}_Par", cx - 4.3, cx + 4.3, y_c - 4.3, y_c + 4.3, 16.4, mats["monolith"], col, merlon_step=1.6)

    inward = -side
    lib.add_box(f"{name}_Trunnion", cx - 1.2, cx + 1.2, y_c - 1.4, y_c + 1.4, 16.4, 19.6, mats["bronze"], col, 0.04)
    lib.add_bronze_horn(cx + inward * 2.2, y_c, 19.6, inward, 0.92, 0.0, math.radians(5.0), mats, col)
    lib.add_bronze_horn(cx - inward * 3.0, y_c, 19.2, -inward, 0.48, 0.0, math.radians(-3.0), mats, col)
    add_vertical_qin_banner(f"{name}_VertBanner", cx, y_c - 4.85, 13.8, 2.3, 6.2, mats, col)
    lib.add_qin_banner(cx, y_c, 24.8, 7.6, mats, col, dir_sign=1.0, tilt_x=0.05, mat_key="banner")
    ld = bpy.data.lights.new(f"{name}_HornRim", type='POINT')
    ld.energy = 2400.0; ld.color = (0.72, 0.88, 1.0); ld.shadow_soft_size = 2.0
    lo = bpy.data.objects.new(ld.name, ld); lo.location = (cx + inward * 5.5, y_c - 4.5, 20.5); lo.visible_glossy = False
    lcol.objects.link(lo)


def add_triple_arch_viaduct(y_front, depth, top_z, mats, col):
    for cx, hw, ar, sp_z in [(0.0, 6.8, 4.8, 7.2), (-12.5, 5.7, 3.6, 7.2), (12.5, 5.7, 3.6, 7.2)]:
        lib.add_stone_arch_wall(f"ViaductArch_{cx}", cx, y_front, depth, hw, ar, sp_z, top_z, mats["ashlar"], mats["monolith_light"], col, segs=24)
    lib.add_corbelled_parapet("ViaductPar", -20.0, 20.0, y_front, y_front + depth, top_z, mats["monolith"], col, merlon_step=1.9)
    for bx in (-11.5, 11.5):
        lib.add_box(f"ViaTower_{bx}", bx - 2.4, bx + 2.4, y_front - 0.5, y_front + depth + 0.5, top_z, top_z + 4.8, mats["ashlar"], col, 0.05)
        lib.add_parapet_ring(f"ViaTowerPar_{bx}", bx - 2.4, bx + 2.4, y_front - 0.5, y_front + depth + 0.5, top_z + 4.8, mats["monolith"], col, merlon_step=1.4)
        lib.add_qin_banner(bx, y_front + 1.5, top_z + 5.2, 5.5, mats, col, dir_sign=1.0, tilt_x=0.05, mat_key="banner")
    for fx in (-4.5, 4.5):
        lib.add_qin_banner(fx, y_front + 1.0, top_z + 1.1, 4.8, mats, col, dir_sign=1.0, tilt_x=0.04, mat_key="banner")


def main():
    scene, col, lcol = lib.init_cycles_scene(samples=128, exposure=0.25)
    lib.setup_outdoor_atmosphere(scene, style="stormy", sun_rot=(46, -12, -16), sun_energy=2.1,
                                 mist_center=(0, 88, 22), mist_size=(160, 240, 95), mist_density=0.0068, mist_y_fade=True)
    mats = lib.make_standard_palette()

    lib.add_box("P02_GorgeBaseGround", -42.0, 42.0, -48.0, 240.0, -2.5, -0.15, mats["cliff"], col, 0.0)
    lib.add_flagstones(-10.5, 10.5, -42.0, 145.0, 0.0, mats["road_wet"], mats["mortar"], col, tile_w=1.65, tile_h=1.40, seed=202)
    for rx in (-3.2, 3.2):
        lib.add_box(f"DrainSlot_{rx}", rx - 0.16, rx + 0.16, -42.0, 110.0, -0.05, 0.04, mats["bronze"], col, 0.0)
    lib.add_box("LeftApron", -28.0, -10.2, -40.0, 48.0, -1.0, 1.2, mats["monolith"], col, 0.05)
    lib.add_box("RightApron", 10.2, 28.0, -40.0, 48.0, -1.0, 1.2, mats["monolith"], col, 0.05)

    lib.add_stratified_cliff("P02_LeftCliff", -22.0, -45.0, 210.0, -2.0, 78.0, 1.0, mats["cliff"], col, seed=41, ny=100, nz=64, slope_out=3.8, pinch_in=4.2)
    lib.add_stratified_cliff("P02_RightCliff", 22.0, -45.0, 210.0, -2.0, 78.0, -1.0, mats["cliff"], col, seed=47, ny=100, nz=64, slope_out=3.8, pinch_in=4.2)
    lib.add_mist_mountain("P02_DeepVista1", -4.0, 215.0, 96.0, 62.0, mats["cliff_far"], col, seed=53, z_base=-6.0)
    lib.add_mist_mountain("P02_DeepVista2", 14.0, 245.0, 115.0, 72.0, mats["cliff_far"], col, seed=59, z_base=-6.0)

    add_twin_que_tower("P02_QueLeft", -1.0, 3.0, mats, col, lcol)
    add_twin_que_tower("P02_QueRight", 1.0, 3.0, mats, col, lcol)
    add_triple_arch_viaduct(36.0, 6.2, 14.8, mats, col)

    lib.add_box("LeftOfficeWall", -24.0, -15.5, -24.0, -5.0, 1.2, 9.2, mats["ashlar"], col, 0.06)
    lib.add_box("LeftOfficeDoor", -16.0, -14.8, -16.8, -13.2, 1.2, 5.2, mats["dark_void"], col, 0.02)
    lib.add_corbelled_parapet("LeftOfficePar", -22.0, -15.5, -24.0, -5.0, 9.2, mats["monolith"], col, merlon_step=1.6)
    for gz in (10.5, 16.5):
        lib.add_box(f"LeftGalFloor_{gz}", -25.0, -16.8, -26.0, -4.0, gz - 0.6, gz, mats["monolith"], col, 0.04)
        lib.add_box(f"LeftGalBack_{gz}", -25.5, -22.0, -26.0, -4.0, gz, gz + 4.8, mats["dark_void"], col, 0.02)
        for gy in range(-24, -4, 3):
            lib.add_box(f"LeftGalCol_{gz}_{gy}", -17.6, -17.1, gy - 0.25, gy + 0.25, gz, gz + 4.6, mats["timber"], col, 0.02)
        lib.add_box(f"LeftGalBeam_{gz}", -24.5, -16.4, -26.2, -3.8, gz + 4.5, gz + 5.1, mats["planks"], col, 0.03)
    bm_ls = bmesh.new()
    for s in range(14):
        t = s / 14.0; zh = 1.2 + t * 8.0
        bmesh.ops.create_cube(bm_ls, size=1.0, matrix=Matrix.Translation((-13.2, -16.0 + t * 9.5, 0.5 * (1.2 + zh))) @ Matrix.Diagonal((2.8, 0.72, zh - 1.2, 1.0)))
    lib.finalize("P02_LeftOfficeStair", bm_ls, (0, 0, 0), mats["monolith_light"], col, uv=1.0)

    lib.add_box("ForgeCavernFrameTop", 13.5, 25.0, -22.0, -6.0, 8.6, 13.5, mats["cliff"], col, 0.12)
    lib.add_box("ForgeCavernBack", 21.5, 25.0, -22.0, -6.0, 1.2, 9.0, mats["dark_void"], col, 0.02)
    lib.add_box("ForgeBeam", 13.5, 14.4, -21.0, -7.0, 7.6, 8.3, mats["timber"], col, 0.03)
    for fy in (-20.5, -14.0, -7.5):
        lib.add_box(f"ForgePost_{fy}", 13.6, 14.3, fy - 0.35, fy + 0.35, 1.2, 7.8, mats["timber"], col, 0.03)
    lib.add_box("ForgeFurnace", 16.5, 20.5, -17.5, -13.5, 1.2, 3.6, mats["ashlar"], col, 0.06)
    lib.add_vol_fire_volume((18.2, -15.5, 3.5), 1.65, 1.65, 2.8, mats["fire"], col)
    ld_f = bpy.data.lights.new("P02_ForgeGlow", type='POINT')
    ld_f.energy = 14000.0; ld_f.color = (1.0, 0.38, 0.04); ld_f.shadow_soft_size = 1.6
    lo_f = bpy.data.objects.new(ld_f.name, ld_f); lo_f.location = (16.2, -15.5, 4.4); lo_f.visible_glossy = False
    lcol.objects.link(lo_f)
    m_sm = lib.make_volumetric_smoke_plume("P02_ForgeSmoke", density=0.85, color=(0.30, 0.32, 0.34))
    bm_sm = bmesh.new(); bmesh.ops.create_cube(bm_sm, size=2.0)
    for v in bm_sm.verts:
        v.co.z = (v.co.z + 1.0) * 0.5
    mesh_sm = bpy.data.meshes.new("P02_ForgeSmokeMesh"); bm_sm.to_mesh(mesh_sm); bm_sm.free()
    obj_sm = bpy.data.objects.new(mesh_sm.name, mesh_sm)
    obj_sm.location = (16.5, -14.5, 5.2); obj_sm.scale = (3.4, 3.4, 11.0)
    obj_sm.rotation_euler = (0.0, math.radians(-12), 0.0)
    obj_sm.data.materials.append(m_sm); col.objects.link(obj_sm)

    for bx, by in [(-8.2, -6.5), (8.2, -6.5), (-8.2, 10.5), (8.2, 10.5), (-4.2, 32.0), (4.2, 32.0)]:
        lib.add_ding_brazier(bx, by, 0.0, mats, col, lcol, scale=0.92, energy=3200.0, sparks=True, plinth=True)
    for tx, ty, tz in [(-15.2, -18.0, 3.8), (-15.2, -12.0, 3.8), (-16.2, -12.0, 12.2), (16.0, -6.0, 13.0)]:
        lib.add_wall_torch(tx, ty, tz, mats, col, lcol, energy=1100.0, scale=1.0)

    bm_ct = bmesh.new()
    for cx, cy, cz, rz in [(-1.2, 8.0, 0.0, 0.05), (3.4, -12.0, 0.0, -0.06), (-2.0, 38.5, 14.8, 1.57)]:
        mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(rz, 4, 'Z')
        bmesh.ops.create_cube(bm_ct, size=1.0, matrix=mat @ Matrix.Translation((0, 0, 0.9)) @ Matrix.Diagonal((1.4, 2.4, 0.7, 1.0)))
        for sx in (-0.8, 0.8):
            bmesh.ops.create_cone(bm_ct, cap_ends=True, segments=10, radius1=0.58, radius2=0.58, depth=0.14,
                                  matrix=mat @ Matrix.Translation((sx, 0, 0.58)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y'))
    lib.finalize("P02_Carts", bm_ct, (0, 0, 0), mats["timber"], col, uv=1.0)

    for gx, gy, gz, rot in [
        (-9.0, -21.0, 1.2, 15), (-7.8, -21.0, 1.2, 15), (-6.6, -21.0, 1.2, 15),
        (-3.2, -11.0, 0.0, 0), (-2.0, -10.5, 0.0, -8), (2.2, -12.5, 0.0, 5),
        (-9.4, -1.5, 1.2, 10), (9.4, -1.5, 1.2, -10), (14.5, -14.0, 1.2, -80),
        (-5.5, 22.0, 0.0, 0), (5.5, 22.0, 0.0, 0),
    ]:
        lib.add_qin_guard(gx, gy, gz, mats, col, pose="halberd", rot_z=math.radians(rot))

    lib.set_camera(scene, "Cam_P02", loc=(0.0, -39.5, 8.8), target=(0.0, 32.0, 13.8), lens=20.5)
    blend_p = os.path.join(PANO_OUT_DIR, "P02_狭谷中段传声双阙与夹壁署区全景_FilmAAA.blend")
    jpg_p = os.path.join(PANO_OUT_DIR, "P02_狭谷中段传声双阙与夹壁署区全景_FilmAAA.jpg")
    lib.save_and_render(scene, blend_p, jpg_p)


if __name__ == "__main__":
    main()
