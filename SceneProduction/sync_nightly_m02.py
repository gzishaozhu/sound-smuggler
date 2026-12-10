# -*- coding: utf-8 -*-
"""
Sound Smuggler M02 (周代·青铜铸坊与礼门) Nightly Muse Sync Helper
Safely copies ONLY approved lightweight M02 design docs (.md/.svg), Blender Python
modeling/material scripts (.py), approved world-skeleton overviews, approved zone
renders (+ matching AI concept references), and approved <50MB screenshots/MP4
recordings into E:\\game\\SoundSmuggler-GitHub.
Never touches .blend/.blend1, raw 2K texture packs, keys, saves, or other chapters.
"""
import hashlib
import json
import shutil
from datetime import datetime
from pathlib import Path

REPO = Path(r"E:\game\SoundSmuggler-GitHub")

SRC_DESIGN = Path(r"E:\game\ZH01_Blender_Rebuild\OtherScenes\设计图\时代01\章节02\M02_青铜铸坊与礼门_宏大复杂版_设计包_v01")
SRC_SCENE  = Path(r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代01\章节02\M02_青铜铸坊与礼门_v01")
SRC_ZONES  = SRC_SCENE / "zones"
SRC_MEDIA  = SRC_SCENE / "muse_approved_media"  # Optional dropzone: screenshots/ & videos/

DST_PROJ     = REPO / "SceneProduction" / "M02_青铜铸坊与礼门"
DST_DESIGN   = DST_PROJ / "design"
MANIFEST     = DST_PROJ / "M02_APPROVED_MANIFEST.json"

DST_MUSE     = REPO / "Muse" / "M02_青铜铸坊与礼门"
DST_RENDERS  = DST_MUSE / "renders"
DST_CONCEPTS = DST_MUSE / "concepts"
DST_VIDEOS   = DST_MUSE / "videos"

MAX_MEDIA_BYTES = 50 * 1024 * 1024  # 50 MB GitHub-safe cap


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def copy_if_changed(src: Path, dst_dir: Path) -> bool:
    if not src.is_file():
        return False
    if src.stat().st_size > MAX_MEDIA_BYTES:
        print(f"SKIP_TOO_LARGE ({src.stat().st_size} bytes): {src}")
        return False
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / src.name
    if dst.exists() and dst.stat().st_size == src.stat().st_size and sha256(src) == sha256(dst):
        return False
    shutil.copy2(src, dst)
    return True


def main() -> None:
    changed_docs = []
    changed_scripts = []
    changed_renders = []
    changed_concepts = []
    changed_videos = []
    changed_daily = []

    manifest_data = {"approved_overviews": [], "approved_zones": []}
    if MANIFEST.is_file():
        manifest_data = json.loads(MANIFEST.read_text(encoding="utf-8"))

    approved_overviews = set(manifest_data.get("approved_overviews", []))
    approved_zones = [z.upper() for z in manifest_data.get("approved_zones", [])]

    # 1. Design docs (.md, .svg)
    if SRC_DESIGN.is_dir():
        for ext in ("*.md", "*.svg"):
            for p in sorted(SRC_DESIGN.glob(ext)):
                if copy_if_changed(p, DST_DESIGN):
                    changed_docs.append(p.name)

    # 2. Lightweight Blender Python scripts (.py)
    if SRC_SCENE.is_dir():
        for p in sorted(SRC_SCENE.glob("*.py")):
            if copy_if_changed(p, DST_PROJ):
                changed_scripts.append(p.name)

        # 3. Approved world-skeleton overview renders
        for name in sorted(approved_overviews):
            p = SRC_SCENE / name
            if copy_if_changed(p, DST_RENDERS):
                changed_renders.append(p.name)

    # 4. Approved individual zone renders + matching AI concept references
    if approved_zones and SRC_ZONES.is_dir():
        concept_dir = SRC_DESIGN / "AI电影级概念参考图"
        for zcode in approved_zones:
            for p in sorted(SRC_ZONES.glob(f"{zcode}_*.jpg")):
                if copy_if_changed(p, DST_RENDERS):
                    changed_renders.append(p.name)
            if concept_dir.is_dir():
                for cp in sorted(concept_dir.glob(f"{zcode}_*.jpg")):
                    if copy_if_changed(cp, DST_CONCEPTS):
                        changed_concepts.append(cp.name)

    # 5. Approved screenshots & screen recordings dropped into muse_approved_media/
    today_str = datetime.now().strftime("%Y-%m-%d")
    daily_dir = REPO / "Muse" / "每日进展" / today_str
    if SRC_MEDIA.is_dir():
        shot_dir = SRC_MEDIA / "screenshots"
        if shot_dir.is_dir():
            for ext in ("*.png", "*.jpg", "*.jpeg"):
                for p in sorted(shot_dir.glob(ext)):
                    if copy_if_changed(p, daily_dir / "screenshots"):
                        changed_daily.append(f"screenshots/{p.name}")
        vid_dir = SRC_MEDIA / "videos"
        if vid_dir.is_dir():
            for p in sorted(vid_dir.glob("*.mp4")):
                if copy_if_changed(p, DST_VIDEOS):
                    changed_videos.append(p.name)
                if copy_if_changed(p, daily_dir / "videos"):
                    changed_daily.append(f"videos/{p.name}")

    print(f"CHANGED_DOCS={len(changed_docs)} {changed_docs}")
    print(f"CHANGED_SCRIPTS={len(changed_scripts)} {changed_scripts}")
    print(f"CHANGED_RENDERS={len(changed_renders)} {changed_renders}")
    print(f"CHANGED_CONCEPTS={len(changed_concepts)} {changed_concepts}")
    print(f"CHANGED_VIDEOS={len(changed_videos)} {changed_videos}")
    print(f"CHANGED_DAILY={len(changed_daily)} {changed_daily}")


if __name__ == "__main__":
    main()
