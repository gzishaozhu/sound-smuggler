# -*- coding: utf-8 -*-
"""
M04 函谷关与烽燧 — 每日 22:45 审批交接与 Muse 素材自动同步脚本 (sync_m04_approved.py)
严格遵守仓库策略 A：
- 仅同步 approved_m04_manifest.json 中明确登记为“已通过验收”的源码脚本、设计书/SVG、渲染截图与 <50MB 录屏；
- 绝不上传 .blend、2K 贴图包、未过审草稿或密钥凭证。
"""
import hashlib
import json
import shutil
from pathlib import Path

REPO = Path(r"E:\game\SoundSmuggler-GitHub")
MANIFEST = REPO / "SceneProduction" / "M04_函谷关与烽燧" / "approved_m04_manifest.json"

DST_SCRIPTS = REPO / "SceneProduction" / "M04_函谷关与烽燧"
DST_DESIGN  = REPO / "Muse" / "M04_函谷关与烽燧" / "design"
DST_RENDERS = REPO / "Muse" / "M04_函谷关与烽燧" / "renders"
DST_VIDEOS  = REPO / "Muse" / "M04_函谷关与烽燧" / "videos"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def copy_if_changed(src: Path, dst_dir: Path, dst_name: str | None = None) -> bool:
    if not src.is_file():
        return False
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / (dst_name or src.name)
    if dst.exists() and dst.stat().st_size == src.stat().st_size and sha256(src) == sha256(dst):
        return False
    shutil.copy2(src, dst)
    return True


def main() -> None:
    cfg = json.loads(MANIFEST.read_text(encoding="utf-8"))
    max_vid_bytes = int(cfg.get("max_video_mb", 50)) * 1024 * 1024

    ch_scripts, ch_design, ch_renders, ch_videos, skipped_large = [], [], [], [], []

    for s in cfg.get("approved_scripts", []):
        p = Path(s)
        if copy_if_changed(p, DST_SCRIPTS):
            ch_scripts.append(p.name)

    for s in cfg.get("approved_design", []):
        p = Path(s)
        if copy_if_changed(p, DST_DESIGN):
            ch_design.append(p.name)

    for item in cfg.get("approved_renders", []):
        p = Path(item["src"])
        dst_name = item.get("dst_name") or p.name
        if copy_if_changed(p, DST_RENDERS, dst_name):
            ch_renders.append(dst_name)

    inbox = Path(cfg.get("approved_recordings_inbox", ""))
    inbox.mkdir(parents=True, exist_ok=True)
    DST_VIDEOS.mkdir(parents=True, exist_ok=True)
    for ext in ("*.mp4", "*.mov", "*.webm", "*.png", "*.jpg", "*.jpeg"):
        for p in sorted(inbox.glob(ext)):
            if p.suffix.lower() in (".mp4", ".mov", ".webm"):
                if p.stat().st_size > max_vid_bytes:
                    skipped_large.append(f"{p.name} ({p.stat().st_size / 1048576:.1f}MB)")
                    continue
                if copy_if_changed(p, DST_VIDEOS):
                    ch_videos.append(p.name)
            else:
                if copy_if_changed(p, DST_RENDERS):
                    ch_renders.append(p.name)

    print(f"M04_CHANGED_SCRIPTS={len(ch_scripts)} {ch_scripts}")
    print(f"M04_CHANGED_DESIGN={len(ch_design)} {ch_design}")
    print(f"M04_CHANGED_RENDERS={len(ch_renders)} {ch_renders}")
    print(f"M04_CHANGED_VIDEOS={len(ch_videos)} {ch_videos}")
    if skipped_large:
        print(f"M04_SKIPPED_OVER_50MB={skipped_large}")


if __name__ == "__main__":
    main()
