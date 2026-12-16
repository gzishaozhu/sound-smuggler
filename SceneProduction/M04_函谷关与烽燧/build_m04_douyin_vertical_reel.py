# -*- coding: utf-8 -*-
"""
使用 ffmpeg 生成抖音 / Muse 专属 9:16 竖屏高清宣传成片 (1080x1920, 30fps, H.264, <15MB)：
- 上半屏 (1080x608)：AI 电影级概念参考图（或 v04 峡谷俯瞰）
- 下半屏 (1080x608)：Blender 5.1.2 Cycles OptiX 3D 实渲成片
- 顶部 / 底部暗金秦代美学边框与清晰中文字幕（Microsoft YaHei Bold），完美适配抖音移动端全屏展示！
输出：Approved_Recordings_For_Muse/03_M04_函谷关与烽燧_9x16抖音竖屏电影级精雕展示.mp4
"""
import os
import subprocess
import tempfile
import shutil

FFMPEG = r"C:\ffmpeg-7.1-essentials_build\bin\ffmpeg.exe"
FONT = "C\\:/Windows/Fonts/msyhbd.ttc"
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


def make_vertical_pair_clip(top_img, bot_img, headline, sub_top, sub_bot, out_mp4, dur=2.6):
    # 1080x1920 dark slate canvas (#0b0f14)
    # Top video frame: y=260..868 (1080x608) | Bottom video frame: y=1032..1640 (1080x608)
    # Crisp gold divider & Chinese titles rendered with Microsoft YaHei Bold!
    fc = (
        f"color=c=#0b0f14:s=1080x1920:r=30:d={dur:.2f}[bg];"
        f"[0:v]scale=1040:585:force_original_aspect_ratio=increase,crop=1040:585[t];"
        f"[1:v]scale=1040:585:force_original_aspect_ratio=increase,crop=1040:585[b];"
        f"[bg][t]overlay=20:285[v1];"
        f"[v1][b]overlay=20:1035,"
        f"drawbox=x=20:y=282:w=1040:h=3:color=#f59e0b@0.9:t=fill,"
        f"drawbox=x=20:y=870:w=1040:h=3:color=#334155@0.9:t=fill,"
        f"drawbox=x=20:y=1032:w=1040:h=3:color=#2dd4bf@0.9:t=fill,"
        f"drawbox=x=20:y=1620:w=1040:h=3:color=#2dd4bf@0.9:t=fill,"
        f"drawtext=fontfile='{FONT}':text='《声音走私者》独立3D场景开发日志':fontcolor=#fde68a:fontsize=46:x=(w-text_w)/2:y=92,"
        f"drawtext=fontfile='{FONT}':text='{headline}':fontcolor=#e2e8f0:fontsize=34:x=(w-text_w)/2:y=168,"
        f"drawtext=fontfile='{FONT}':text='{sub_top}':fontcolor=#fbbf24:fontsize=28:x=32:y=240,"
        f"drawtext=fontfile='{FONT}':text='{sub_bot}':fontcolor=#5eead4:fontsize=28:x=32:y=986,"
        f"drawtext=fontfile='{FONT}':text='Blender 5.1.2 Cycles OptiX · 460m×560m 秦代函谷雄关':fontcolor=#94a3b8:fontsize=26:x=(w-text_w)/2:y=1695,"
        f"fade=t=in:st=0:d=0.28,fade=t=out:st={dur-0.28:.2f}:d=0.28[out]"
    )
    run_ff([
        FFMPEG, "-y",
        "-loop", "1", "-t", f"{dur:.2f}", "-i", top_img,
        "-loop", "1", "-t", f"{dur:.2f}", "-i", bot_img,
        "-filter_complex", fc, "-map", "[out]", "-r", "30",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "21", out_mp4
    ])


def main():
    tmp = tempfile.mkdtemp(prefix="m04_dy916_")
    clips = []
    try:
        items = [
            (
                os.path.join(V04_DIR, "01_v04_Epic_BirdEye_FullPass.jpg"),
                os.path.join(V04_DIR, "04_v04_WestCliff_Plankway_BeaconChain.jpg"),
                "M04 函谷关与烽燧 · v04 连续大世界合龙",
                "▲ 460m×560m 绝壁深切峡谷全关鸟瞰",
                "▼ 大瓮城、西崖悬栈、主更鼓重台与跨谷大拱桥",
                3.0,
            ),
            (
                os.path.join(CONCEPT_DIR, "P02_狭谷中段传声双阙与夹壁署区全景.jpeg"),
                os.path.join(PANO_DIR, "P02_狭谷中段传声双阙与夹壁署区全景_FilmAAA.jpg"),
                "P02 狭谷中段传声双阙与夹壁署区",
                "▲ AI 电影级概念设计参考图",
                "▼ Blender 5.1.2 Cycles 3D 实景精雕",
                2.6,
            ),
            (
                os.path.join(CONCEPT_DIR, "P04_函谷核心雄关大瓮城与主更鼓重台全景.jpeg"),
                os.path.join(PANO_DIR, "P04_函谷核心雄关大瓮城与主更鼓重台全景_FilmAAA.jpg"),
                "P04 函谷核心雄关大瓮城与主更鼓重台",
                "▲ AI 电影级概念设计参考图",
                "▼ Blender 5.1.2 Cycles 3D 实景精雕",
                2.6,
            ),
            (
                os.path.join(CONCEPT_DIR, "P05_东山脊盘山秦垣与最高主烽燧全景.jpeg"),
                os.path.join(PANO_DIR, "P05_东山脊盘山秦垣与最高主烽燧全景_FilmAAA.jpg"),
                "P05 东山脊盘山秦垣与最高主烽燧",
                "▲ AI 电影级概念设计参考图",
                "▼ Blender 5.1.2 Cycles 3D 实景精雕",
                2.6,
            ),
            (
                os.path.join(CONCEPT_DIR, "P06_关北望秦大阙与关外秦川全景.jpeg"),
                os.path.join(PANO_DIR, "P06_关北望秦大阙与关外秦川全景_FilmAAA.jpg"),
                "P06 关北望秦大阙与黑铁封关巨闸",
                "▲ AI 电影级概念设计参考图",
                "▼ Blender 5.1.2 Cycles 3D 实景精雕",
                2.6,
            ),
            (
                os.path.join(CONCEPT_DIR, "P07_余波警戒双撤离秘道群全景.jpeg"),
                os.path.join(PANO_DIR, "P07_余波警戒双撤离秘道群全景_FilmAAA.jpg"),
                "P07 余波警戒双撤离秘道群",
                "▲ AI 电影级概念设计参考图",
                "▼ Blender 5.1.2 Cycles 3D 实景精雕",
                2.6,
            ),
            (
                os.path.join(CONCEPT_DIR, "Z17_函谷巨石雄关与主更鼓重台.jpeg"),
                os.path.join(FILM_DIR, "Z17_函谷巨石雄关与主更鼓重台_FilmAAA.jpg"),
                "Z17 核心地标 · 函谷巨石雄关与主更鼓重台",
                "▲ AI 电影级概念设计参考图",
                "▼ Blender 5.1.2 Cycles 3D 验收终版",
                2.6,
            ),
            (
                os.path.join(CONCEPT_DIR, "Z23_东山巅最高主烽燧台.jpeg"),
                os.path.join(FILM_DIR, "Z23_东山巅最高主烽燧台_FilmAAA.jpg"),
                "Z23 最高烽台 · +76m 东山巅狼烟主烽燧",
                "▲ AI 电影级概念设计参考图",
                "▼ Blender 5.1.2 Cycles 3D 实景精雕",
                2.6,
            ),
            (
                os.path.join(CONCEPT_DIR, "Z25_关外北段秦直道哨坪与远山烽台.jpeg"),
                os.path.join(FILM_DIR, "Z25_关外北段秦直道哨坪与远山烽台_FilmAAA.jpg"),
                "Z25 关外秦直道驰道与五山连烽",
                "▲ AI 电影级概念设计参考图",
                "▼ Blender 5.1.2 Cycles 3D 实景精雕",
                2.6,
            ),
            (
                os.path.join(V04_DIR, "03_v04_TwinQue_To_MainDrumGate.jpg"),
                os.path.join(V04_DIR, "05_v04_EastRidge_GreatWall_To_SummitBeacon.jpg"),
                "全 35 景 + 8 分块 GLB 资产包现已合龙",
                "▲ v04 大世界实景 · 传声双阙人视视角",
                "▼ v04 大世界实景 · 东脊长城望 +76m 狼烟",
                3.0,
            ),
        ]
        for idx, (t_p, b_p, h, st, sb, d) in enumerate(items, 1):
            if os.path.exists(t_p) and os.path.exists(b_p):
                cp = os.path.join(tmp, f"vclip_{idx:02d}.mp4")
                make_vertical_pair_clip(t_p, b_p, h, st, sb, cp, dur=d)
                clips.append(cp)

        concat_txt = os.path.join(tmp, "vlist.txt")
        with open(concat_txt, "w", encoding="utf-8") as f:
            for cp in clips:
                f.write(f"file '{cp.replace(os.sep, '/')}'\n")

        out_mp4 = os.path.join(MUSE_DIR, "03_M04_函谷关与烽燧_9x16抖音竖屏电影级精雕展示.mp4")
        run_ff([
            FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", concat_txt,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-crf", "21", out_mp4
        ])
        mb = os.path.getsize(out_mp4) / (1024 * 1024)
        print(f"[Douyin 9:16 Reel] Built vertical showcase ({len(clips)} clips, {mb:.2f} MB): {out_mp4}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
