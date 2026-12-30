"""
Tiện ích tùy chọn: Gọi Gemini Image API để vẽ 1 Ảnh Khóa Đầu (First Frame 9:16) cho cảnh chim & thiên nhiên,
dành cho người dùng chạy Repo trên Cursor / Claude Code / Codex / Windsurf không có sẵn nút vẽ ảnh tích hợp.
Hỗ trợ cả 2 trường hợp:
  - Trường hợp A (mặc định): Ảnh có chim đậu sẵn ngay giây 0.0s (truyền `--bird`).
  - Trường hợp B (`--empty`): Ảnh cảnh trống chưa có chim ở giây 0.0s (để chim bay từ ngoài vào).
Cài đặt: pip install google-genai pillow python-dotenv
"""
import argparse, os, pathlib, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bird", default="", help="Species & color, e.g. vivid crimson male Northern Cardinal (omit if using --empty)")
    ap.add_argument("--empty", action="store_true", help="Generate an empty 0.0s scene waiting for birds to fly into frame")
    ap.add_argument("--weather", required=True, help="Weather & lighting, e.g. gentle winter snowfall overcast daylight")
    ap.add_argument("--setting", required=True, help="Feeder/perch/waterfall setting, e.g. rustic wooden bird feeder filled with peeled nuts")
    ap.add_argument("--out", required=True, help="Output image path (.jpg)")
    ap.add_argument("--model", default="gemini-2.5-flash-image")
    args = ap.parse_args()

    if not args.empty and not args.bird.strip():
        print("ERROR: Provide `--bird` for a perched bird scene, OR pass `--empty` for an empty 0.0s scene.")
        sys.exit(1)

    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("ERROR: Missing GEMINI_API_KEY in .env or environment variables.")
        sys.exit(1)

    try:
        from google import genai
        from google.genai import types
    except ImportError:
        print("ERROR: Run `pip install google-genai pillow` first.")
        sys.exit(1)

    client = genai.Client(api_key=api_key)
    if args.empty:
        prompt = (
            f"Ultra-realistic raw 9:16 vertical wildlife photograph shot from a fixed eye-level close-up camera: "
            f"an untouched, calm {args.setting} during {args.weather}, peaceful empty stage ready for wild birds to arrive. "
            f"If multiple food types are present, keep them cleanly separated by clear physical wooden dividers with distinct contrasting colors and unobstructed sightlines. "
            f"Sharp deep focus on every nut, seed, wood grain, and water surface, authentic documentary wildlife photography, "
            f"clean natural daylight composition."
        )
    else:
        prompt = (
            f"Ultra-realistic raw 9:16 vertical wildlife photograph shot from a fixed eye-level close-up camera: "
            f"a {args.bird} perched firmly with both natural feet gripping a {args.setting}, during {args.weather}. "
            f"Sharp deep focus on individual feather texture, natural single beak, authentic documentary wildlife photography, "
            f"high natural color contrast between the bird and weather background, clean composition."
        )
    resp = client.models.generate_content(
        model=args.model,
        contents=[prompt],
        config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
    )
    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    for part in resp.candidates[0].content.parts:
        if part.inline_data:
            out_path.write_bytes(part.inline_data.data)
            break
    print(f"GENERATED FIRST FRAME: {out_path}")

if __name__ == "__main__":
    main()
