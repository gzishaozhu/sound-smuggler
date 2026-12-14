# -*- coding: utf-8 -*-
"""
Download rich Photogrammetry 2K PBR texture sets (diff + nor_gl + arm + disp),
dramatic 4K HDRI skies, and scanned CC0 3D models from Poly Haven API (CC0).
Strictly writes only to:
- E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa\<name>\
- E:\game\ZH01_Blender_Rebuild\assets\hdri_4k\
- E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01\cc0_models\<name>\
"""
import json
import os
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed

PBR_ROOT  = r"E:\game\ZH01_Blender_Rebuild\assets\pbr_aaa"
HDRI_ROOT = r"E:\game\ZH01_Blender_Rebuild\assets\hdri_4k"
CC0_ROOT  = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01\cc0_models"

os.makedirs(PBR_ROOT, exist_ok=True)
os.makedirs(HDRI_ROOT, exist_ok=True)
os.makedirs(CC0_ROOT, exist_ok=True)

HEADERS = {"User-Agent": "SoundSmuggler-M02-AssetFetcher/2.0"}


def fetch_json(url, timeout=25):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def download_file(url, dest, timeout=60):
    if os.path.isfile(dest) and os.path.getsize(dest) > 1024:
        return "cached"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".part"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r, open(tmp, "wb") as fp:
        while True:
            chunk = r.read(131072)
            if not chunk:
                break
            fp.write(chunk)
    os.replace(tmp, dest)
    return "downloaded"


def pick_best_textures(catalog, existing_dirs, want_count=28):
    """Pick diverse photogrammetry textures tailored for Zhou Dynasty architecture & nature."""
    priority_exact = [
        # Eroded rammed-earth, cracked loess, rock faces, mud cliffs
        "mud_cracked_dry_03", "rock_face", "layered_rock", "red_mud_stones", "aerial_rocks_04",
        "cliff_side", "rock_wall_04", "rock_wall_02", "rock_wall_10", "rock_wall_11",
        "dry_riverbed_rock", "stony_dirt_path", "dirt_floor", "mud_forest", "gravel_mud",
        # Ancient mossy stone walls, cobblestones, flagstones, medieval stone
        "stone_wall", "stone_wall_02", "cobblestone_floor_08", "cobblestone_large_01",
        "cobblestone_05", "grey_stone_path", "castle_wall_var", "medieval_wall_02",
        "mossy_rock", "rock_pitted_mossy", "stone_tile_wall", "concrete_wall_008",
        # Aged weathered timber, split planks, tree bark, charred wood, thatch/straw
        "weathered_planks", "wood_planks_dirt", "bark_brown_02", "bark_willow",
        "dark_wood", "burnt_wood", "thatch_roof_angled", "straw_01", "dry_grass",
        "brown_planks_03", "old_wood_floor", "rough_plaster_03",
        # Patinated bronze, corroded iron, dark slate/clay tiles, wet mud
        "corroded_iron", "rusty_metal_02", "rusty_metal_04", "metal_grate_rusty",
        "roof_slates_02", "roof_tiles_14", "clay_roof_tiles", "gravel_ground_01",
        "wet_cobblestone", "forest_leaves_02", "river_pebbles",
    ]
    chosen = []
    for k in priority_exact:
        if k in catalog and k not in existing_dirs and k not in chosen:
            chosen.append(k)
        if len(chosen) >= want_count:
            break
    # Supplement from catalog by matching relevant keywords if needed
    if len(chosen) < want_count:
        kws = ("stone", "rock", "mud", "earth", "cliff", "cobble", "plank", "bark",
               "thatch", "straw", "roof", "tile", "rust", "metal", "moss", "gravel", "plaster", "dirt")
        for k, meta in catalog.items():
            if k in existing_dirs or k in chosen:
                continue
            low = (k + " " + " ".join(meta.get("tags", []))).lower()
            if any(w in low for w in kws):
                chosen.append(k)
            if len(chosen) >= want_count:
                break
    return chosen


def pick_best_hdris(catalog):
    """Pick 6 cinematic 4K sky HDRIs covering moody overcast, misty dawn, golden sun, dusk & moonlit night."""
    candidates = [
        "kloofendal_48d_partly_cloudy_puresky",  # Dramatic volumetric clouds (overcast/day)
        "overcast_soil_puresky",                 # 4K upgrade of moody overcast clouds
        "misty_pines",                           # Soft misty valley overcast
        "qwantani_dusk_2_puresky",               # Blue-gold twilight dusk (P17/Z25/P11)
        "belfast_sunset_puresky",                # Warm golden-hour sunset (P18/P19)
        "dikhololo_night",                       # Deep moonlit night clouds (Z24/Z26)
        "kloofendal_43d_clear_puresky",          # Crisp bright morning sky
        "symmetrical_garden_02",                 # Rich overcast forest lighting
    ]
    out = []
    for c in candidates:
        if c in catalog:
            out.append(c)
        if len(out) >= 6:
            break
    return out


def pick_best_models(catalog, existing_dirs):
    """Pick scanned CC0 3D models useful for Zhou Dynasty scenes (trees, rocks, carts, vessels, vegetation)."""
    candidates = [
        "wooden_bucket_01", "wooden_crate_01", "wooden_table_02", "wooden_stool_02",
        "tree_stump_01", "dead_tree_trunk_01", "dead_tree_trunk_02",
        "stone_wall_01", "rock_01", "rock_04", "rock_05", "mossy_rock_01",
        "namaqualand_boulder_02", "namaqualand_boulder_03", "namaqualand_cliff_02",
        "jug_01", "clay_pot_01", "terracotta_pot_01", "potted_plant_01",
        "reed_01", "grass_bermuda_01", "nettle_plant", "wild_root",
        "jacaranda_tree", "quiver_tree_02", "fir_sapling", "dry_branches_medium_01",
        "wooden_wheelbarrow", "lantern_01", "brass_vase_01", "metal_bucket_01",
    ]
    out = []
    for c in candidates:
        if c in catalog and c not in existing_dirs:
            out.append(c)
        if len(out) >= 12:
            break
    if len(out) < 10:
        kws = ("boulder", "rock", "cliff", "tree", "stump", "trunk", "grass", "bush", "shrub", "bucket", "crate", "pot", "vase", "barrel", "branch")
        for k, meta in catalog.items():
            if k in existing_dirs or k in out:
                continue
            low = (k + " " + " ".join(meta.get("tags", []))).lower()
            if any(w in low for w in kws):
                out.append(k)
            if len(out) >= 12:
                break
    return out


def download_pbr_asset(asset_id):
    files = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    folder = os.path.join(PBR_ROOT, asset_id)
    os.makedirs(folder, exist_ok=True)
    got = []
    # Download Diffuse, Normal (GL), ARM (AO+Rough+Metal), Roughness, Displacement at 2k!
    wanted_maps = [
        ("Diffuse", ("jpg", "png")),
        ("nor_gl",  ("jpg", "png", "exr")),
        ("arm",     ("jpg", "png")),
        ("Rough",   ("jpg", "png")),
        ("Displacement", ("png", "jpg", "exr")),
    ]
    for mkey, fmts in wanted_maps:
        if mkey not in files:
            continue
        res_dict = files[mkey].get("2k") or files[mkey].get("1k")
        if not res_dict:
            continue
        picked = None
        for fmt in fmts:
            if fmt in res_dict and "url" in res_dict[fmt]:
                picked = (fmt, res_dict[fmt]["url"])
                break
        if picked:
            fmt, url = picked
            fn = os.path.basename(url.split("?")[0])
            dest = os.path.join(folder, fn)
            st = download_file(url, dest)
            got.append(f"{mkey}:{st}")
    return asset_id, got


def download_hdri_asset(asset_id):
    files = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    hdri = files.get("hdri", {})
    res = hdri.get("4k") or hdri.get("2k")
    if not res:
        return asset_id, "no_res"
    fmt = "exr" if "exr" in res else ("hdr" if "hdr" in res else None)
    if not fmt:
        return asset_id, "no_fmt"
    url = res[fmt]["url"]
    dest = os.path.join(HDRI_ROOT, os.path.basename(url.split("?")[0]))
    st = download_file(url, dest, timeout=90)
    return asset_id, f"{os.path.basename(dest)}:{st}"


def download_gltf_asset(asset_id):
    files = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    gltf = files.get("gltf", {})
    res = gltf.get("1k") or gltf.get("2k")
    if not res or "gltf" not in res:
        return asset_id, "no_gltf"
    entry = res["gltf"]
    folder = os.path.join(CC0_ROOT, asset_id)
    os.makedirs(folder, exist_ok=True)
    main_url = entry["url"]
    download_file(main_url, os.path.join(folder, os.path.basename(main_url.split("?")[0])))
    inc = entry.get("include", {})
    for rel_p, info in inc.items():
        dest = os.path.join(folder, rel_p.replace("/", os.sep))
        download_file(info["url"], dest)
    return asset_id, f"ok({1 + len(inc)} files)"


def main():
    print("[1/4] Fetching Poly Haven CC0 catalogs...")
    tex_cat  = fetch_json("https://api.polyhaven.com/assets?t=textures")
    hdri_cat = fetch_json("https://api.polyhaven.com/assets?t=hdris")
    mod_cat  = fetch_json("https://api.polyhaven.com/assets?t=models")

    existing_pbr = set(os.listdir(PBR_ROOT))
    existing_cc0 = set(os.listdir(CC0_ROOT))

    pbr_list  = pick_best_textures(tex_cat, existing_pbr, want_count=28)
    hdri_list = pick_best_hdris(hdri_cat)
    mod_list  = pick_best_models(mod_cat, existing_cc0)

    print(f"Selected {len(pbr_list)} NEW 2K PBR packs: {pbr_list}")
    print(f"Selected {len(hdri_list)} 4K HDRI skies: {hdri_list}")
    print(f"Selected {len(mod_list)} NEW CC0 3D models: {mod_list}")

    print("[2/4] Downloading 2K PBR texture packs (parallel)...")
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(download_pbr_asset, a) for a in pbr_list]
        for f in as_completed(futs):
            try:
                aid, got = f.result()
                print(f"  [PBR] {aid}: {', '.join(got)}")
            except Exception as e:
                print(f"  [PBR ERR] {e}")

    print("[3/4] Downloading 4K HDRI skies...")
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = [ex.submit(download_hdri_asset, a) for a in hdri_list]
        for f in as_completed(futs):
            try:
                aid, info = f.result()
                print(f"  [HDRI] {aid}: {info}")
            except Exception as e:
                print(f"  [HDRI ERR] {e}")

    print("[4/4] Downloading CC0 3D models...")
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(download_gltf_asset, a) for a in mod_list]
        for f in as_completed(futs):
            try:
                aid, info = f.result()
                print(f"  [CC0] {aid}: {info}")
            except Exception as e:
                print(f"  [CC0 ERR] {e}")

    print(f"[DONE] Total PBR folders now: {len(os.listdir(PBR_ROOT))}, HDRI 4K: {len(os.listdir(HDRI_ROOT))}, CC0 models: {len(os.listdir(CC0_ROOT))}")


if __name__ == "__main__":
    main()
