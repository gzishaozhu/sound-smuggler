# -*- coding: utf-8 -*-
"""
使用 ffmpeg 生成 M04 函谷关与烽燧 Muse / 抖音 电影级对比展示混剪视频 (.mp4)
- 1280x720, 30fps, H.264 (yuv420p), 兼容抖音 / 微信视频号 / Muse / GitHub 网页直播
- 前段：v04 460m×560m 连续大世界 6 组史诗全景巡礼
- 后段：精选 P01-P07 片区全景 + 核心地标 (Z17/Z05/Z15/Z23/Z21/Z25/Z28) 左右对比（左：AI概念图 | 右：Blender 5.1.2 Cycles 3D实渲）
"""
import os
import subprocess
import tempfile
import shutil

FFMPEG = r"C:\ffmpeg-7.1-essentials_build\bin\ffmpeg.exe"
SCENE_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\可用场景\时代02\章节02\M04_函谷关与烽燧_v01"
V04_DIR = os.path.join(SCENE_DIR, "05_Master_World_FilmAAA_v04")
PANO_DIR = os.path.join(SCENE_DIR, "04_FilmAAA_07_ZonePanoramas")
FILM_DIR = os.path.join(SCENE_DIR, "03_FilmAAA_28_Landmarks")
CONCEPT_DIR = r"E:\game\ZH01_Blender_Rebuild\OtherScenes\设计图\时代02\章节02\M04_函谷关与烽燧_宏大复杂版_设计包_v01\AI电影级概念参考图"
MUSE_DIR = os.path.join(SCENE_DIR, "Approved_Recordings_For_Muse")
os.makedirs(MUSE_DIR, exist_ok=True)


def run_ff(cmd):
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg failed:\n{res.stderr[-1200:]}")


def make_single_clip(img_path, out_mp4, dur=2.6):
    # Subtle smooth zoom-in (Ken Burns) 1280x720 @ 30fps
    frames = int(dur * 30)
    vf = (
        f"scale=1600:900:force_original_aspect_ratio=increase,crop=1600:900,"
        f"zoompan=z='min(zoom+0.0012,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1280x720:fps=30,"
        f"fade=t=in:st=0:d=0.35,fade=t=out:st={dur-0.35:.2f}:d=0.35"
    )
    run_ff([
        FFMPEG, "-y", "-i", img_path, "-vf", vf,
        "-t", f"{dur:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "20", out_mp4
    ])


def make_compare_clip(left_img, right_img, out_mp4, dur=2.6):
    # Side-by-side split screen (640x720 letterboxed neatly on dark slate #0d1117 -> 1280x720)
    fc = (
        f"[0:v]scale=628:354:force_original_aspect_ratio=decrease,pad=640:720:(ow-iw)/2:(oh-ih)/2:color=#0d1117[l];"
        f"[1:v]scale=628:354:force_original_aspect_ratio=decrease,pad=640:720:(ow-iw)/2:(oh-ih)/2:color=#0d1117[r];"
        f"[l][r]hstack=inputs=2,drawbox=x=638:y=160:w=4:h=400:color=#f59e0b@0.85:t=fill,"
        f"fade=t=in:st=0:d=0.30,fade=t=out:st={dur-0.30:.2f}:d=0.30[v]"
    )
    run_ff([
        FFMPEG, "-y", "-loop", "1", "-t", f"{dur:.2f}", "-i", left_img,
        "-loop", "1", "-t", f"{dur:.2f}", "-i", right_img,
        "-filter_complex", fc, "-map", "[v]", "-r", "30",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "20", out_mp4
    ])


def main():
    tmp = tempfile.mkdtemp(prefix="m04_reel_")
    clips = []
    idx = 0
    try:
        # 1. v04 Seamless 460x560m Master World Vistas (6 epic shots)
        v04_imgs = [
            "01_v04_Epic_BirdEye_FullPass.jpg",
            "02_v04_SouthCamp_To_OuterGate.jpg",
            "03_v04_TwinQue_To_MainDrumGate.jpg",
            "04_v04_WestCliff_Plankway_BeaconChain.jpg",
            "05_v04_EastRidge_GreatWall_To_SummitBeacon.jpg",
            "06_v04_NorthGate_To_QinPlains.jpg",
        ]
        for fn in v04_imgs:
            p = os.path.join(V04_DIR, fn)
            if os.path.exists(p):
                idx += 1
                cp = os.path.join(tmp, f"clip_{idx:02d}.mp4")
                make_single_clip(p, cp, dur=2.5)
                clips.append(cp)

        # 2. Side-by-side AI Concept vs Blender 3D showcase pairs (all 7 Zone Panoramas + 8 Hero Landmarks)
        pairs = [
            (os.path.join(CONCEPT_DIR, "P01_关南秦驿大营与外关峡口全景.jpeg"), os.path.join(PANO_DIR, "P01_关南秦驿大营与外关峡口全景_FilmAAA.jpg")),
            (os.path.join(CONCEPT_DIR, "P02_狭谷中段传声双阙与夹壁署区全景.jpeg"), os.path.join(PANO_DIR, "P02_狭谷中段传声双阙与夹壁署区全景_FilmAAA.jpg")),
            (os.path.join(CONCEPT_DIR, "P03_西绝壁栈道群与西脊烽燧链全景.jpeg"), os.path.join(PANO_DIR, "P03_西绝壁栈道群与西脊烽燧链全景_FilmAAA.jpg")),
            (os.path.join(CONCEPT_DIR, "P04_函谷核心雄关大瓮城与主更鼓重台全景.jpeg"), os.path.join(PANO_DIR, "P04_函谷核心雄关大瓮城与主更鼓重台全景_FilmAAA.jpg")),
            (os.path.join(CONCEPT_DIR, "P05_东山脊盘山秦垣与最高主烽燧全景.jpeg"), os.path.join(PANO_DIR, "P05_东山脊盘山秦垣与最高主烽燧全景_FilmAAA.jpg")),
            (os.path.join(CONCEPT_DIR, "P06_关北望秦大阙与关外秦川全景.jpeg"), os.path.join(PANO_DIR, "P06_关北望秦大阙与关外秦川全景_FilmAAA.jpg")),
            (os.path.join(CONCEPT_DIR, "P07_余波警戒双撤离秘道群全景.jpeg"), os.path.join(PANO_DIR, "P07_余波警戒双撤离秘道群全景_FilmAAA.jpg")),
            (os.path.join(CONCEPT_DIR, "Z17_函谷巨石雄关与主更鼓重台.jpeg"), os.path.join(FILM_DIR, "Z17_函谷巨石雄关与主更鼓重台_FilmAAA.jpg")),
            (os.path.join(CONCEPT_DIR, "Z05_驰道传声双阙与回声谷坪.jpeg"), os.path.join(FILM_DIR, "Z05_驰道传声双阙与回声谷坪_FilmAAA.jpg")),
            (os.path.join(CONCEPT_DIR, "Z15_函谷大瓮城与咸阳阵拍校场.jpeg"), os.path.join(FILM_DIR, "Z15_函谷大瓮城与咸阳阵拍校场_FilmAAA.jpg")),
            (os.path.join(CONCEPT_DIR, "Z21_跨谷高空烽燧传警双曲石桥.jpeg"), os.path.join(FILM_DIR, "Z21_跨谷高空烽燧传警双曲石桥_FilmAAA.jpg")),
            (os.path.join(CONCEPT_DIR, "Z23_东山巅最高主烽燧台.jpeg"), os.path.join(FILM_DIR, "Z23_东山巅最高主烽燧台_FilmAAA.jpg")),
            (os.path.join(CONCEPT_DIR, "Z25_关外北段秦直道哨坪与远山烽台.jpeg"), os.path.join(FILM_DIR, "Z25_关外北段秦直道哨坪与远山烽台_FilmAAA.jpg")),
            (os.path.join(CONCEPT_DIR, "Z28_南关深涧单向青铜逃生水闸.jpeg"), os.path.join(FILM_DIR, "Z28_南关深涧单向青铜逃生水闸_FilmAAA.jpg")),
        ]
        for l_p, r_p in pairs:
            if os.path.exists(l_p) and os.path.exists(r_p):
                idx += 1
                cp = os.path.join(tmp, f"clip_{idx:02d}.mp4")
                make_compare_clip(l_p, r_p, cp, dur=2.3)
                clips.append(cp)

        concat_txt = os.path.join(tmp, "list.txt")
        with open(concat_txt, "w", encoding="utf-8") as f:
            for cp in clips:
                f.write(f"file '{cp.replace(os.sep, '/')}'\n")

        out_video = os.path.join(MUSE_DIR, "01_M04_函谷关与烽燧_v04大世界与AI对照3D精雕巡礼.mp4")
        run_ff([
            FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", concat_txt,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-crf", "20", out_video
        ])
        print(f"[Muse Reel] Built showcase video ({len(clips)} clips): {out_video}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
