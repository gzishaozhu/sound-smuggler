# -*- coding: utf-8 -*-
"""
Sound Smuggler Nightly Muse Sync Helper
Safely copies ONLY approved lightweight QI-01 scripts, world skeleton JSON,
approved *_v12.jpg renders, and approved <50MB MP4 videos into
E:\game\SoundSmuggler-GitHub (never touches keys, saves, Library, or .blend).
"""
import hashlib
import os
import shutil
from pathlib import Path

REPO = Path(r"E:\game\SoundSmuggler-GitHub")
SRC_QI01 = Path(r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节01\QI-01_秦代地下巨石声学地宫_v12_精雕逐厅版")
SRC_CG   = Path(r"E:\game\ZH01_Blender_Rebuild\OtherScenes\CG_时代跳转视频")

DST_PROJ = REPO / "SceneProduction" / "QI-01_秦代地下巨石声学地宫"
DST_REND = REPO / "Muse" / "QI-01_秦代巨石地宫" / "renders"
DST_VID  = REPO / "Muse" / "QI-01_秦代巨石地宫" / "videos"

MAX_VIDEO_BYTES = 50 * 1024 * 1024  # 50 MB GitHub-safe cap


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def copy_if_changed(src: Path, dst_dir: Path) -> bool:
    if not src.is_file():
        return False
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / src.name
    if dst.exists() and dst.stat().st_size == src.stat().st_size and sha256(src) == sha256(dst):
        return False
    shutil.copy2(src, dst)
    return True


def main() -> None:
    changed_scripts = []
    changed_renders = []
    changed_videos  = []

    if SRC_QI01.is_dir():
        for name in ("qi01_v12_lib.py", "build_QI01_v12_world_skeleton.py", "QI01_v12_MasterWorldSkeleton.json"):
            p = SRC_QI01 / name
            if copy_if_changed(p, DST_PROJ):
                changed_scripts.append(p.name)
        for p in sorted(SRC_QI01.glob("*_build_and_render.py")):
            if copy_if_changed(p, DST_PROJ):
                changed_scripts.append(p.name)
        for p in sorted(SRC_QI01.glob("*_v12.jpg")):
            if copy_if_changed(p, DST_REND):
                changed_renders.append(p.name)
        ov = SRC_QI01 / "QI01_v12_WorldSkeleton_Overview.jpg"
        if copy_if_changed(ov, DST_REND):
            changed_renders.append(ov.name)

    if SRC_CG.is_dir():
        for p in sorted(SRC_CG.rglob("*.mp4")):
            if p.stat().st_size <= MAX_VIDEO_BYTES:
                if copy_if_changed(p, DST_VID):
                    changed_videos.append(p.name)

    print(f"CHANGED_SCRIPTS={len(changed_scripts)} {changed_scripts}")
    print(f"CHANGED_RENDERS={len(changed_renders)} {changed_renders}")
    print(f"CHANGED_VIDEOS={len(changed_videos)} {changed_videos}")


if __name__ == "__main__":
    main()
