# AI Bird & Nature ASMR Flow Factory — Nhà Máy 6 Trạm Tạo Video Chim & Thiên Nhiên ASMR (Google Flow)

> **Minh bạch thực tế:** Repo này (V2.0) giúp AI tự động hóa **90% phần khó nhất**: mổ clip mẫu (`rea-video`), tự tra cứu sinh học & tập tính thật của loài chim (ăn, nuốt, uống, bay, tiếng kêu), thiết kế **Ảnh Khóa Đầu chống lỗi vật lý**, sáng tạo kịch bản, viết & kiểm tra bằng **Máy Quét Ngân Sách Vật Lý (15 luật thực chiến)**, đóng gói Caption Word, **tự động soi lỗi đứng hình/bốc hơi + tự lọc gió ù & nâng âm lượng chuẩn TikTok `-14 LUFS`**! Riêng 2 bước bấm tạo trên Google Flow và bấm đăng TikTok/Reels do người dùng tự bấm tay (30 giây) để an toàn tài khoản 100%.

---

## Chọn 1 trong 3 cách dùng phù hợp với bạn (KHÔNG bắt buộc cài Antigravity!)

- **Cách 1 — Dùng AI Agent cài trên máy (Khuyên dùng · Tự động 90%):** Mở thư mục `ai-bird-asmr-flow-factory` bằng **Cursor, Claude Code, Antigravity, Codex, hoặc Windsurf**. AI sẽ tự đọc `AGENTS.md` / `CLAUDE.md` và chạy trọn gói 6 trạm.
  - Cài thư viện nhỏ hỗ trợ xóa watermark ảnh (1 lần duy nhất): `pip install -r requirements.txt`.
  - *(Tùy chọn)* Nếu muốn tự tải & mổ link video mẫu TikTok/Reels:
    - **Windows:** chạy 1 lệnh `powershell -ExecutionPolicy Bypass -File tools/install_viral_tools.ps1` *(không cần cài Git)*.
    - **macOS / Linux:** cài `brew install yt-dlp ffmpeg` (hoặc cài qua `apt`), rồi cài `rea-video` từ GitHub `JuneYaooo/rea-video`.
- **Cách 2 — Dùng AI Agent KHÔNG có sẵn nút vẽ ảnh tích hợp (Cursor / Claude Code / Codex):**
  - **Miễn phí 0 đồng:** Bảo AI viết prompt Ảnh Khóa Đầu (`First Frame 9:16`) → bạn copy dán lên **Google Flow / Gemini Web** tạo ảnh miễn phí rồi thả vào thư mục `outputs/BIRD-XXX/01_first_frame/`.
  - **Hoặc tự động qua API:** Đổi `.env.example` thành `.env`, dán `GEMINI_API_KEY` rồi để AI chạy `tools/gen_firstframe_gemini.py`.
- **Cách 3 — Người mới tinh CHỈ DÙNG ChatGPT / Gemini / Claude bản Web (không cài phần mềm, không gõ lệnh):**
  - Tải 5 file trong thư mục `rules/` (`01`, `02`, `03`, `04`, `06`) thả thẳng vào khung chat Web rồi nhắn: *"Hãy đọc 5 file quy tắc này rồi làm cho tôi 1 kịch bản + prompt ảnh + prompt Google Flow 15s về [ý tưởng của bạn]"*. Bạn vẫn tận dụng được trọn bộ não sinh học & 15 luật chống lỗi vật lý AI!

---

## Quy trình 4 bước siêu gọn cho người mới

### Bước 1 — Giao ý tưởng (hoặc gửi link clip mẫu) bằng 1 câu tiếng Việt
> Ví dụ 1: *"Làm 1 video chim gõ kiến mổ thân cây thông trong mưa nhẹ, ASMR thuần cực rõ."*
> Ví dụ 2: *"Làm video buffet chim sân vườn có thác nước chảy & nhạc guitar acoustic nhẹ, giống link này `[link TikTok/Reels]`."*
> Ví dụ 3: *"Đề xuất 3 ý tưởng chim thiên nhiên dễ hút view rồi làm thử 1 tập."*

### Bước 2 — Duyệt Hồ sơ Sinh học, Ảnh Khóa & Kịch Bản (1 lần duy nhất)
- AI tự mổ clip mẫu (nếu có) → tự tra cứu **6 mục tập tính sinh học thật** của loài chim → chuẩn bị **1 Ảnh Khóa Đầu (`First Frame 9:16`)** khớp đúng giây `0.0s` (đã xóa dấu sao mờ `✦`) → chốt kịch bản rồi dừng cho bạn xem.
- Bạn ưng chỉ cần nhắn **"Duyệt"** → AI tự viết Prompt 15s (tiếng Anh), **tự chạy máy kiểm lỗi đạt 0 lỗi** (chọn đúng chế độ `--mode pure-asmr` hoặc `--mode acoustic-chill`), xuất file `.txt` sạch + file Word `.docx` Caption/Hashtag!

### Bước 3 — Tạo video trên Google Flow (30 giây bấm tay)
- Mở [Google Flow](https://flow.google.com) (chọn **Omni 1.2 Flash** · `15s` · `9:16`), thả **1 Ảnh Khóa Đầu + dán Prompt** → bấm tạo.

### Bước 4 — Máy Kiểm Lỗi Vật Lý + Tự Nâng Âm Thanh Chuẩn TikTok → Đăng kênh
1. Tải video thả vào `00_DROP_HERE/`, nhắn AI: *"Kiểm lỗi và nâng âm thanh giúp tôi"* → AI chạy `tools/qa_video_physics.py --fix-audio` tự động bắt đứng hình, bắt cú nhảy bốc hơi, xuất lưới zoom cận mỏ `4 fps`, **cắt sạch tiếng gió ù `<85Hz` và nâng âm lượng lên đúng chuẩn TikTok/Reels `-14 LUFS`**!
2. Nếu clip đã đẹp ≥ 80% và chỉ vướng 1 chi tiết nhỏ, AI sẽ đưa **1 câu Sửa Phẫu Thuật** (`... Keep everything else the same`) để bạn chỉnh nhanh đúng chỗ đó trên Flow mà không phải làm lại từ đầu!
3. **Khi đăng:** Dùng file `_mastered.mp4` (**giữ nguyên 100% âm thanh gốc đã chuẩn hóa**, không đè nhạc remix ồn phá chất thư giãn!). Sau 48h ghi số liệu vào `SO_THU_NGHIEM.csv`.
