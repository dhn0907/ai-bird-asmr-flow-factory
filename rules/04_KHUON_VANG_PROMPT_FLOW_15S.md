# Khuôn Vàng Prompt Google Flow (Omni 1.2 Flash) — Thiên Nhiên & Chim ASMR 15 Giây

> **QUY TẮC KHỚP KHUNG HÌNH ĐẦU (SỐNG CÒN):**
> - **Trường hợp A (Ảnh Khóa Đầu đã có chim đậu sẵn):** Đoạn `0.0–5.0s` BẮT BUỘC mở đầu bằng trạng thái **chim đang đậu sẵn tại đúng vị trí đó** (`already perched firmly...`), rũ lông/nghiêng đầu — **CẤM viết `lands onto the perch`** ở giây `0.0s` kẻo AI vẽ thành 2 con chim!
> - **Trường hợp B (Muốn cảnh chim bay từ ngoài vào đậu):** Ảnh Khóa Đầu phải là **cảnh trống chưa có chim** (chỉ có máng ăn/cành cây/khay nước + thời tiết), lúc đó `0.0–5.0s` mới viết chim bay vào đáp xuống!
>
> Sau khi viết xong, **BẮT BUỘC** chạy `python tools/lint_bird_asmr_prompt.py <file> --mode <pure-asmr|acoustic-chill>` đạt `PASS (0 errors)`.

```text
[MA_CLIP] — 9:16 vertical, 15-second ONE continuous unbroken single-take raw 30fps static wildlife close-up video recorded from a fixed eye-level camera [VI_TRI_QUAY: VD right outside a cozy cabin window / beside a mossy garden birdbath / looking at a pine tree trunk] during [THOI_TIET_VA_ANH_SANG], crisp deep focus on every feather and [CHI_TIET_THOI_TIET], authentic natural documentary wildlife texture.

0.0-5.0s (Instant 1.7s Hook — Matching First Frame): [MO_TA_THOI_TIET_ROI_1_CHIEU] against [NEN_THIEN_NHIEN]. Already perched firmly with both feet gripping [VI_TRI_DAU: weathered wooden feeder perch / mossy stone rim / pine branch] in the sharp foreground, a vivid [LOAI_CHIM_VA_MAU_TUONG_PHAN] fluffs its feathers once to shake off tiny [snow flecks / glistening raindrops] and tilts its head curiously left and right.

5.0-11.0s (Core ASMR Action — 1 Main Action in Place): Staying on the exact same steady close-up frame, the [LOAI_CHIM] [HANH_DONG_CHINH_ASMR: VD bends directly downward beneath its feet to pluck one pale ivory-cream peeled nut, using rapid bill-chomping and two brisk backward head-jerking tosses to swallow it completely with a visible throat gulp / drums its sharp beak rhythmically against the damp pine bark / dips into the shallow stone water fluttering its wings in crisp splashes / taps its beak gently twice against the glass window] while pausing briefly to let out two clear sweet natural chirps.

11.0-15.0s (Peaceful Peak-End Land): [DIEM_KET_TU_NHIEN: VD A tiny brown chickadee flutters onto the opposite end of the perch for a quick bite / the bird shakes its damp wings once in a fine mist of droplets / it puffs its feathers cozily looking toward the falling snow] as gentle [THOI_TIET] continues steadily through 15.0s.

[CHON 1 TRONG 2 DONG AUDIO DESIGN DUOI DAY — TUYET DOI KHONG VIET 'wind/breeze' CANH 'microphone'!]

--- Chế độ A (`--mode pure-asmr`): ---
Audio Design (Crystal-Clean Still Air + Pure Natural ASMR Only): Recorded in crystal-clean still outdoor air — strictly pure raw natural wildlife and weather ASMR, sharp foreground [AM_THANH_TIEN_CANH_80%: rapid beak-clicking nut crunch / wood pecking / crisp waterfall splashing / beak tapping glass] at 6.0s and 8.5s, soft feather rustle at 1.2s, two crystal-clear gentle bird chirps at 9.8s, layered smoothly over soothing steady [AM_THANH_THOI_TIET_NEN_20%: gentle falling snow stillness / rain tapping wooden roof / cascading stone waterfall].

--- Chế độ B (`--mode acoustic-chill`): ---
Audio Design (Crystal-Clean Still Air + Clear Balanced Acoustic Guitar & Nature ASMR): Recorded in crystal-clean still outdoor air — clear, warm, comfortably audible fingerpicked acoustic guitar melody playing smoothly at a balanced medium volume from 0.0s through 15.0s, layered cleanly with crisp [AM_THANH_TIEN_CANH: cascading waterfall splashing / rapid beak-clicking crunch / delicate wing-flutters / bright clear bird chirps].
```
