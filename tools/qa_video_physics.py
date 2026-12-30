"""
Máy Kiểm Lỗi Vật Lý & Âm Thanh Tự Động (Trạm 5 QC) — Chạy 0 đồng bằng FFmpeg + Pillow.
Chức năng:
  1. Bắt lỗi đứng hình (freezedetect).
  2. Bắt cú nhảy bất thường / nghi chim bốc hơi hoặc biến hình đột ngột (frame-diff spike at 5 fps).
  3. Xuất lưới ảnh Zoom Cận Vùng Hành Động (4 fps) để soi lỗi mổ nhầm ngăn / nhả hạt trong 3 giây.
  4. Đo âm lượng (LUFS) & kiểm tiếng ù gió dải trầm (<90Hz).
  5. Tùy chọn `--fix-audio`: Tự lọc tiếng gió ù (<85Hz) và nâng âm lượng chuẩn TikTok/Reels (-14 LUFS),
     giữ nguyên 100% chất lượng hình ảnh gốc (-c:v copy).
"""
import argparse, json, math, os, pathlib, re, shutil, subprocess, sys, tempfile
from PIL import Image, ImageChops, ImageDraw, ImageStat


def find_ffmpeg(repo_root: pathlib.Path) -> str | None:
    local_ff = repo_root / ".tools" / "ffmpeg" / "bin" / "ffmpeg.exe"
    if local_ff.exists():
        return str(local_ff)
    local_ff_unix = repo_root / ".tools" / "ffmpeg" / "bin" / "ffmpeg"
    if local_ff_unix.exists():
        return str(local_ff_unix)
    return shutil.which("ffmpeg")


def detect_freezes(ffmpeg: str, video_path: pathlib.Path) -> list[dict]:
    cmd = [
        ffmpeg, "-nostdin", "-i", str(video_path),
        "-vf", "freezedetect=n=-50dB:d=0.8",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True, errors="replace")
    freezes = []
    cur_start = None
    for line in res.stderr.splitlines():
        m_start = re.search(r"freeze_start:\s*([0-9.]+)", line)
        m_dur = re.search(r"freeze_duration:\s*([0-9.]+)", line)
        if m_start:
            cur_start = float(m_start.group(1))
        if m_dur:
            freezes.append({"start_s": cur_start or 0.0, "duration_s": float(m_dur.group(1))})
            cur_start = None
    return freezes


def analyze_audio(ffmpeg: str, video_path: pathlib.Path) -> dict:
    # 1. Broadcast loudness check (EBU R128 / TikTok -14 LUFS target)
    cmd_loud = [
        ffmpeg, "-nostdin", "-i", str(video_path),
        "-af", "loudnorm=I=-14:LRA=11:TP=-1.5:print_format=json",
        "-f", "null", "-",
    ]
    res_loud = subprocess.run(cmd_loud, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True, errors="replace")
    loud_info = {}
    m_json = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", res_loud.stderr, re.S)
    if m_json:
        try:
            data = json.loads(m_json.group(0))
            loud_info["integrated_lufs"] = float(data["input_i"])
            loud_info["true_peak_dbtp"] = float(data["input_tp"])
            loud_info["lra"] = float(data["input_lra"])
        except Exception:
            pass

    # 2. Sub-bass (<90Hz) rumble energy vs full-band RMS (detects harsh mic wind hum)
    def get_rms_db(af_filter: str | None) -> float | None:
        cmd = [ffmpeg, "-nostdin", "-i", str(video_path)]
        if af_filter:
            cmd += ["-af", af_filter]
        cmd += ["-f", "null", "-"]
        r = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True, errors="replace")
        # Look for Overall RMS level dB
        rms_vals = re.findall(r"RMS level dB:\s*(-?[0-9.]+)", r.stderr)
        return float(rms_vals[-1]) if rms_vals else None

    full_rms = get_rms_db("astats=metadata=0:reset=0")
    sub_rms = get_rms_db("lowpass=f=90,astats=metadata=0:reset=0")
    loud_info["full_rms_db"] = full_rms
    loud_info["sub90hz_rms_db"] = sub_rms
    if full_rms is not None and sub_rms is not None:
        # If sub-90Hz energy is within 6 dB of full-band RMS, wind rumble is likely audible
        loud_info["sub90hz_gap_db"] = round(full_rms - sub_rms, 2)
        loud_info["wind_rumble_warning"] = (full_rms - sub_rms) < 6.0 and sub_rms > -36.0
    else:
        loud_info["wind_rumble_warning"] = False
    return loud_info


def detect_jumps_and_make_zoom_grid(
    ffmpeg: str,
    video_path: pathlib.Path,
    out_dir: pathlib.Path,
    zoom_start: float,
    zoom_end: float,
) -> tuple[list[dict], pathlib.Path | None]:
    jumps = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = pathlib.Path(tmp)
        # Extract 5 fps small frames across the whole clip for fast pixel-diff jump detection
        cmd_5fps = [
            ffmpeg, "-nostdin", "-y", "-i", str(video_path),
            "-vf", "fps=5,scale=270:-2",
            str(tmp_dir / "f_%04d.jpg"),
        ]
        subprocess.run(cmd_5fps, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
        frames = sorted(tmp_dir.glob("f_*.jpg"))
        diffs = []
        prev_im = None
        for idx, fp in enumerate(frames):
            with Image.open(fp) as raw_im:
                im = raw_im.convert("L")
            if prev_im is not None:
                diff = ImageChops.difference(im, prev_im)
                mean_diff = ImageStat.Stat(diff).mean[0]
                diffs.append((idx / 5.0, mean_diff))
            prev_im = im

        if len(diffs) >= 5:
            vals = [d[1] for d in diffs]
            avg = sum(vals) / len(vals)
            var = sum((v - avg) ** 2 for v in vals) / len(vals)
            std = math.sqrt(var)
            # Flag abrupt pixel spikes (typical of sudden teleportation, morph pop, or accidental hard cut)
            threshold = max(avg + 2.8 * std, 12.0)
            for t_sec, score in diffs:
                if score >= threshold:
                    jumps.append({"time_s": round(t_sec, 2), "delta": round(score, 2), "threshold": round(threshold, 2)})

    # Build a crisp 4-fps cropped zoom contact sheet focused on the lower-middle action/feeding zone
    out_dir.mkdir(parents=True, exist_ok=True)
    zoom_grid = out_dir / f"{video_path.stem}_zoom_qa.jpg"
    with tempfile.TemporaryDirectory() as tmp_z:
        zdir = pathlib.Path(tmp_z)
        cmd_z = [
            ffmpeg, "-nostdin", "-y",
            "-ss", str(zoom_start), "-to", str(zoom_end),
            "-i", str(video_path),
            "-vf", "fps=4,crop=iw:ih*0.52:0:ih*0.32,scale=360:-2",
            str(zdir / "z_%04d.jpg"),
        ]
        subprocess.run(cmd_z, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
        zframes = sorted(zdir.glob("z_*.jpg"))[:16]
        if zframes:
            cols = 4
            rows = math.ceil(len(zframes) / cols)
            with Image.open(zframes[0]) as sample:
                tw, th = sample.size
            canvas = Image.new("RGB", (tw * cols, th * rows), (18, 18, 18))
            draw = ImageDraw.Draw(canvas)
            for i, zf in enumerate(zframes):
                with Image.open(zf) as raw_tile:
                    tile = raw_tile.convert("RGB")
                r, c = divmod(i, cols)
                x0, y0 = c * tw, r * th
                canvas.paste(tile, (x0, y0))
                ts = zoom_start + i * 0.25
                label = f"{ts:.2f}s"
                draw.rectangle([x0 + 6, y0 + 6, x0 + 78, y0 + 28], fill=(0, 0, 0))
                draw.text((x0 + 10, y0 + 10), label, fill=(255, 230, 60))
            canvas.save(zoom_grid, quality=92)
        else:
            zoom_grid = None

    return jumps, zoom_grid


def fix_audio_master(ffmpeg: str, video_path: pathlib.Path, out_path: pathlib.Path) -> pathlib.Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg, "-nostdin", "-y", "-i", str(video_path),
        "-c:v", "copy",
        "-af", "highpass=f=85,loudnorm=I=-14:LRA=11:TP=-1.5",
        "-c:a", "aac", "-b:a", "192k",
        str(out_path),
    ]
    subprocess.run(cmd, check=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
    return out_path


def main():
    ap = argparse.ArgumentParser(description="Automated Physics, Zoom-Grid & Audio QA for Bird ASMR videos")
    ap.add_argument("video", help="Path to generated .mp4 video")
    ap.add_argument("--out-dir", default="", help="Output directory for QA zoom grid & report JSON")
    ap.add_argument("--zoom-start", type=float, default=4.5, help="Start second for close-up 4fps zoom grid (default 4.5)")
    ap.add_argument("--zoom-end", type=float, default=8.5, help="End second for close-up 4fps zoom grid (default 8.5)")
    ap.add_argument("--fix-audio", action="store_true", help="Export mastered .mp4 with <85Hz wind-cut + -14 LUFS loudness")
    args = ap.parse_args()

    video_path = pathlib.Path(args.video)
    if not video_path.exists():
        print(f"ERROR: Video not found: {video_path}")
        sys.exit(1)

    repo_root = pathlib.Path(__file__).resolve().parent.parent
    ffmpeg = find_ffmpeg(repo_root)
    if not ffmpeg:
        print("MISSING_TOOL: ffmpeg not found. Install ffmpeg or run `powershell -ExecutionPolicy Bypass -File tools/install_viral_tools.ps1` (Windows) / `brew install ffmpeg` (Mac).")
        sys.exit(2)

    out_dir = pathlib.Path(args.out_dir) if args.out_dir else video_path.parent / f"{video_path.stem}_qa"
    out_dir.mkdir(parents=True, exist_ok=True)

    freezes = detect_freezes(ffmpeg, video_path)
    audio = analyze_audio(ffmpeg, video_path)
    jumps, zoom_grid = detect_jumps_and_make_zoom_grid(ffmpeg, video_path, out_dir, args.zoom_start, args.zoom_end)

    warnings = []
    if freezes:
        warnings.append(f"FREEZE_DETECTED: {len(freezes)} frozen segment(s) -> {freezes}")
    if jumps:
        times = [j["time_s"] for j in jumps]
        warnings.append(f"JUMP_OR_TELEPORT_SPIKE: sudden visual jump(s) at {times}s (inspect carefully for morphing/vanishing!)")
    lufs = audio.get("integrated_lufs")
    if lufs is not None and lufs < -22.0:
        warnings.append(f"QUIET_AUDIO: {lufs:.1f} LUFS (TikTok/Reels sweet spot is -14 LUFS; run with `--fix-audio` to master!)")
    if audio.get("wind_rumble_warning"):
        warnings.append(f"WIND_RUMBLE_DETECTED: high sub-90Hz energy (gap {audio.get('sub90hz_gap_db')} dB); run `--fix-audio` or check Rule 11!")

    mastered_path = None
    if args.fix_audio:
        mastered_path = fix_audio_master(ffmpeg, video_path, out_dir / f"{video_path.stem}_mastered.mp4")

    report = {
        "video": str(video_path),
        "freezes": freezes,
        "visual_jump_spikes": jumps,
        "audio": audio,
        "zoom_grid": str(zoom_grid) if zoom_grid else None,
        "mastered_video": str(mastered_path) if mastered_path else None,
        "warnings": warnings,
        "status": "PASS_CLEAN" if not warnings else "REVIEW_WARNINGS",
    }
    report_path = out_dir / f"{video_path.stem}_qa_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"QA_STATUS: {report['status']}")
    print(f"  - Audio LUFS     : {lufs if lufs is not None else 'N/A'} (sub-90Hz warning: {audio.get('wind_rumble_warning')})")
    print(f"  - Freeze segments: {len(freezes)}")
    print(f"  - Jump spikes    : {[j['time_s'] for j in jumps]}")
    if zoom_grid:
        print(f"  - Zoom Grid (4fps): {zoom_grid}")
    if mastered_path:
        print(f"  - Mastered Video : {mastered_path}")
    print(f"  - JSON Report    : {report_path}")
    if warnings:
        print("WARNINGS:")
        for w in warnings:
            print(f"  * {w}")


if __name__ == "__main__":
    main()
