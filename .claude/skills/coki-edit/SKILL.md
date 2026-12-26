---
name: coki-edit
description: COKI EDIT – bộ kỹ năng edit video ngắn (Reels/TikTok/Shorts dọc 9:16) cho Kính mắt COKI, từ A đến Z. Gồm lấy source video từ link Google Drive hoặc file tải lên, xem và chọn cảnh, viết kịch bản lời đọc "có tính người", lồng giọng nữ miền Bắc, phụ đề, chữ tiêu đề, nút CTA, nhạc nền sôi động, hiệu ứng âm thanh và xuất file. Dùng skill này mỗi khi người dùng nhắc "COKI EDIT", hoặc muốn edit, dựng, cắt ghép, lồng tiếng, làm phụ đề, làm Reels/TikTok cho video về kính mắt, gọng kính, tròng kính (đa tròng, đổi màu, lọc ánh sáng xanh, chống UV…) của COKI. Kể cả khi họ chỉ gửi link Drive chứa video và nói "edit giúp", hoặc nhờ viết lại kịch bản, đổi giọng đọc, đổi nhạc cho một video COKI đã làm.
---

# COKI EDIT

Bộ kỹ năng dựng video ngắn bán hàng cho **Kính mắt COKI**.
Phong cách được rút ra từ các video mẫu ngành tròng kính: thử nghiệm trực quan, chữ to và ngắn, nhịp nhanh, nhạc năng lượng. Phong cách đó đã được điều chỉnh theo những gì người dùng COKI yêu cầu.

**Nhận diện thương hiệu** (chi tiết ở mục 4 của style guide):
- **Chữ lớn (hook):** chỉ 1 câu ở cảnh mở đầu. Phần dẫn dắt dùng **chữ trắng viền đen, nhỏ hơn** (đặt `~` ở đầu dòng). Phần cần nhấn mạnh dùng **chữ xanh `#4c9efd` viền trắng, to hơn**. Ví dụ `"~ĐEO TRÒNG\n~KIỂM SOÁT CẬN THỊ:\n100% KHÔNG TĂNG ĐỘ?"`. Phần chữ xanh xuống dòng theo nhịp (ví dụ "CẬN NẶNG\nTRÒNG DÀY CỘM?"). Hồng `#fa25b2` chỉ để nhấn 1–2 từ khóa.
- **Chữ thông tin các cảnh sau:** `title_style: "caps"`, in hoa, **trắng viền đen**, nhỏ hơn chữ hook. Tự xuống dòng bằng `\n` theo nhịp đọc, mỗi dòng một ý.
- **Tên sản phẩm (tên tròng)** ghi đầy đủ, ví dụ "TRÒNG CHIẾT SUẤT 1.70", và dùng **chữ xanh viền trắng**: đặt `^` ở đầu dòng đó. Ví dụ `"^TRÒNG CHIẾT SUẤT 1.70\nCẬN 6–8 ĐỘ\nMỎNG NHẸ HƠN 40–45%"`.
- **Phụ đề chạy theo lời đọc:** chữ trắng viền đen.
- **Chữ 2 dòng:** mỗi dòng đặt riêng, cách nhau 1,32 lần cỡ chữ, để không đè lên nhau. Tiêu đề dài tự thu nhỏ để gọn trong 2 dòng.
- Logo: `assets/logo_coki.png`. Mặc định đặt ở **mép trên** suốt phần nội dung (không đặt trên outro): rộng 20% khung (216px), căn giữa ngang, tâm logo ở Y = 150 trên khung 1080×1920, độ đậm 100%. Chữ tiêu đề bắt đầu từ Y = 330, ngay dưới logo.
- Outro: `assets/outro_coki_2026.mp4` (7,3 giây, có 4 địa chỉ tại Hải Phòng), mặc định nối vào cuối mọi video.
- Slogan: "Kính hiệu giá mềm".

Trước khi lên kịch bản, đọc `references/style-guide.md`. File đó giải thích công thức nội dung, thư viện cảnh "bằng chứng" cho từng tính năng tròng, quy chuẩn chữ, màu, nhạc và giọng văn. Mục 8 của file là các yêu cầu riêng của người dùng, được ưu tiên hơn video mẫu.

## Nguyên tắc làm việc với người dùng

- **Hỏi trước khi quyết định.** Người dùng muốn được hỏi ý kiến trước mọi quyết định quan trọng.
  - Luôn gửi kịch bản để duyệt rồi mới dựng.
  - Những lựa chọn có chi phí (credit) hoặc cần mở quyền truy cập mạng phải nói rõ trước khi làm.
- Người dùng không rành kỹ thuật. Trả lời bằng tiếng Việt, ngắn gọn, không dùng thuật ngữ khó.
- Dùng công cụ hỏi lựa chọn (AskUserQuestion) khi có sẵn: mỗi câu kèm 2–4 phương án và đánh dấu phương án khuyên dùng. Cách này nhanh hơn bắt người dùng gõ.

## Quy trình A → Z

### Bước 1 – Nhận source video
- **Link Google Drive** (thư mục hoặc file): `python scripts/fetch_drive.py "<link>" <thư_mục_src>`
  - Nếu bị chặn mạng (lỗi 403 tới drive.google.com / drive.usercontent.google.com): báo người dùng và xin mở quyền truy cập 2 máy chủ này, nếu môi trường có công cụ đó.
  - Nếu không mở được: đề nghị người dùng tải file trực tiếp vào chat, hoặc nén nhỏ lại.
- **File tải lên:** dùng luôn.
- Video quay bằng iPhone (.MOV, HEVC, có thông tin xoay hình) vẫn dùng bình thường, vì ffmpeg tự xoay đúng chiều.

### Bước 2 – Xem và hiểu footage
- Chạy `bash scripts/contact_sheet.sh <src> <sheets>` rồi xem từng ảnh. Mỗi ảnh có 12 khung hình kèm mốc thời gian.
- Ghi lại cho từng clip: nội dung, các mốc thời gian đẹp, cảnh nào là "bằng chứng" cho tính năng nào (xem bảng ở mục 2 của style guide). Nếu cần chi tiết hơn, xuất thêm khung hình tại một mốc cụ thể.
- Nhận ra sản phẩm từ phong bì tròng hoặc tem (hãng, dòng, độ, Add…). **Không đoán tính năng.** Tính năng phải lấy từ người dùng hoặc in trên bao bì. Nếu chưa rõ thì hỏi.

### Bước 3 – Hỏi định hướng (nếu người dùng chưa nói)
Hỏi gọn trong 1 lượt, mỗi câu có phương án khuyên dùng:
1. **Content angle:** sản phẩm chính và tệp khách (ví dụ đa tròng cho người lão thị, tròng đổi màu cho dân văn phòng, tròng chống bám nước cho hội đi xe máy).
2. **Thời lượng:** mặc định phần nội dung dưới 35 giây, **chưa tính outro 7,3 giây**. Khi báo thời lượng, nói rõ cả hai con số.
3. **Chữ tiêu đề lớn kiểu mẫu** (tên sản phẩm, từ khóa): bật hay tắt. Lần đầu người dùng đã chọn tắt, nên hỏi lại cho từng video.
4. **Thông tin CTA:** địa chỉ đã có sẵn trong outro. Chỉ hỏi thêm nếu có khuyến mãi, hotline hoặc fanpage muốn đưa vào lời đọc.

### Bước 4 – Viết kịch bản và gửi duyệt
- Gửi kèm **storyboard minh họa**: mỗi cảnh một khung dọc lấy từ footage thật, vẽ logo, chữ và phụ đề mô phỏng. Đoạn có 2 cảnh thì chia **2 khung ngang xếp trên/dưới**, đánh số ① và ②, không chia cột dọc.
- Lồng thử giọng đọc để đo thời lượng thật trước khi gửi, rồi báo con số đó cho người dùng.
- Lời đọc: không mô tả những thứ đang hiện trên hình; nói như người thật tư vấn cho khách.
- Theo khung: **Nỗi đau (hook) → Sản phẩm → Lợi ích + cảnh chứng minh → Dành cho ai → CTA**.
- Trình bày thành bảng: `Thời gian | Cảnh (clip + mốc) | Lời đọc (= phụ đề) | Chữ lớn (nếu bật)`.
- **Giọng văn:**
  - Như nhân viên COKI nói chuyện với khách: câu ngắn, tình huống đời thật, xưng "anh chị" (khách trung niên) hoặc "bạn" (khách trẻ).
  - Tránh văn AI sáo rỗng ("giải pháp toàn diện", "ưu việt", "tối ưu"…).
  - Không hứa quá công dụng.
- **Độ dài lời:** khoảng 4,5 âm tiết mỗi giây với tốc độ đọc +25%. Video dưới 35 giây thì tổng lời khoảng 120–140 âm tiết.
- Chờ người dùng duyệt hoặc sửa. Người dùng sửa câu nào thì giữ **nguyên văn** câu đó, kể cả khi làm video dài hơn 35 giây. Chỉ báo thời lượng, không tự rút gọn hay viết lại lời người dùng.
- Từ tiếng Anh trong lời đọc: viết phiên âm trong `say` ("team" thành "tim", "COKI" thành "Cô Ki") và giữ chữ gốc trong `caption`.

### Bước 5 – Lập file kế hoạch `plan.json`
Theo mẫu `references/plan-example.json`:
- Mỗi đoạn kịch bản là một phần tử trong `segments`.
- `say` là lời đọc. **Số viết bằng chữ** ("bốn mươi", "hai cặp") để giọng đọc phát âm đúng.
- `caption` là phụ đề hiển thị. Dùng dấu `|` để tự chia cụm phụ đề đúng nhịp đọc, không để cụm bị cắt giữa ý (ví dụ "Với team cận cao | từ 6 đến 8 độ | có thể tham khảo"). **Số viết bằng chữ số** ("40", "2 cặp kính", "1 kính", "3 tầm nhìn"). Bỏ trống nếu không có số.
- `clips`: mỗi clip gồm file, mốc bắt đầu, và `share` là tỷ lệ thời lượng trong đoạn. Thời lượng đoạn tự tính theo độ dài lời đọc. Nên có 1–2 clip mỗi đoạn để giữ nhịp 2–3 giây đổi cảnh.
- `titles` (true/false) theo lựa chọn ở Bước 3.
- **Nói đến đâu, hiện chữ đến đó (mặc định cho đoạn có nhiều ý):** `reveal: "replace"` giữ dòng tiêu đề (tên sản phẩm) cố định, mỗi ý "•" mới **thay chỗ** ý trước, để chữ không che sản phẩm (người dùng chốt). `reveal_at` là danh sách số thứ tự cụm phụ đề (chia bằng `|`, đếm từ 0) mà lúc giọng đọc nói tới thì ý tương ứng hiện ra, ví dụ `[0, 3, 6, 8]` cho tiêu đề và 3 ý.
- `reveal: true`: các ý của đoạn hiện **dồn lần lượt** theo lời đọc (chỉ dùng khi ít chữ); `reveal_sfx` chọn tiếng đi kèm (`ting`, `pop`, `whoosh`). Dòng ngắt đôi của một ý "•" tự hiện cùng ý đó. Khối không có "•" thì mỗi dòng là một ý; đặt `+` ở đầu dòng (sau `^` nếu có) để nối dòng đó vào ý phía trên.
- `sfx`: thêm hiệu ứng âm thanh trong đoạn, ví dụ `[{"name": "ting", "at": 0.25}]` cho tiếng "ting" cảnh báo ở hook, `whoosh` cho tiếng "vút" chuyển cảnh. Có sẵn: `ting`, `whoosh`, `pop`, `ding`, `water` (tiếng nước trôi).
- **Kịch bản người dùng gửi sẵn** (lời đọc + text + SFX): dựng luôn theo nguyên văn, không cần gửi duyệt lại. Emoji trong text (🚫 📍) không hiển thị được bằng font chữ video nên bỏ đi, và báo cho người dùng biết.
- Tên tiếng Anh trong lời đọc viết phiên âm trong `say` (ví dụ "Cadillac Myopia Control" thành "Ca đi lác Mai ô pi a Côn trôn", "SHMC" thành "ét hát em xi").
- `title_style: "product"` dùng cho tên sản phẩm: chữ to, màu xanh COKI.
- Bọc 1–2 từ khóa bằng `*dấu sao*` trong title, subtitle hoặc caption để tô **hồng nhấn**.
- `"logo"`: giữ mặc định (`width_ratio` 0.2, `y` 150, tức mép trên). Để `null` nếu người dùng không muốn logo.
- **Phát âm:** script tự đổi "COKI" thành "Cô Ki" khi đọc. Phụ đề vẫn viết "COKI". Gặp tên riêng hoặc từ tiếng Anh khác bị đọc sai thì viết phiên âm trong `say` và giữ chữ gốc trong `caption`.
- `"outro": "default"` tự nối outro COKI. Đổi outro thì ghi đường dẫn file khác; không muốn outro thì để `null`.
- Đặt `output` theo tên `COKI_<chu_de>.mp4`.

### Bước 6 – Dựng
`python scripts/build_video.py plan.json`

Script tự làm các việc sau:
- Lồng tiếng bằng **giọng nữ chuẩn miền Bắc** `vi-VN-HoaiMyNeural` (Microsoft Edge TTS, miễn phí), tốc độ +25%, có cắt khoảng lặng.
- Cắt và ghép clip sang khung 1080×1920 với hiệu ứng phóng chậm. Hook có chớp trắng và tiếng whoosh.
- **Không chỉnh màu**: giữ nguyên màu gốc của source (`"grade": false`, mặc định). Clip HDR của iPhone (HLG/PQ, 10-bit) được script **tự nhận ra và chuyển sang SDR**: với HLG thì giữ độ sáng gốc, đổi dải màu BT.2020 sang BT.709 và tăng nhẹ tương phản (người dùng đã duyệt "bản I"); với PQ thì tone-map. Mọi đoạn đều được gắn nhãn màu BT.709. Nếu chuyển thẳng, hình sẽ bị nhạt như đen trắng. **Tự kiểm tra:** so độ bão hòa trung bình của khung hình đoạn đã cắt với ảnh gốc đã chuyển màu đúng. Nếu bằng bản chưa chuyển thì bước nhận HDR đã hỏng. Khi xem footage, kiểm tra `color_transfer` của từng clip; nếu bản dựng có clip trông nhạt hơn source, xem lại bước này.
- Làm phụ đề (trắng viền đen), chữ tiêu đề bật lên (xanh COKI viền trắng), nút CTA xanh COKI, gắn logo COKI ở mép trên, rồi nối outro COKI.
- Tạo nhạc nền sôi động 122 BPM (`mood`: `bright`, `chill`, hoặc `tet` là nhạc Tết hiện đại có giai điệu ngũ cung kiểu đàn tranh), tự nhỏ lại khi có giọng đọc, kèm hiệu ứng âm thanh pop và ding.
- Chuẩn hóa âm lượng về −14 LUFS.

Phương án dự phòng:
- **Giọng đọc lỗi mạng** (speech.platform.bing.com bị chặn): xin mở quyền máy chủ đó. Nếu không được, đề xuất 2 cách:
  - Người dùng tự thu âm: truyền `"voice": {"files": [...]}`, mỗi đoạn một file.
  - Dùng giọng AI trả phí, như vidIQ voiceover nếu có kết nối: kiểm tra số credit và báo giá trước khi dùng.
- **Nhạc riêng:** `"music": {"mode": "file", "file": "..."}`. Không muốn nhạc thì để `"none"` và người dùng tự thêm nhạc trend khi đăng.
- **Giọng nam:** `vi-VN-NamMinhNeural` (Microsoft, chuẩn miền Bắc, miễn phí). Nếu người dùng muốn giọng "Adam" trend TikTok: đó là giọng ElevenLabs "Adam" có trên vidIQ (`pNInz6obpgDQGcFmaJgB`), tốn khoảng 28 credit mỗi 1.000 ký tự. Kiểm tra số dư, nhận credit miễn phí hằng ngày, rồi hỏi người dùng trước khi dùng.
- Microsoft chỉ có **1 giọng nữ tiếng Việt** (HoaiMy, chuẩn Hà Nội). Nếu người dùng chê giọng, nói thật điều này và đưa phương án khác.

### Bước 7 – Tự kiểm tra trước khi gửi
- Trích khoảng 8 khung hình rải đều thành 1 ảnh và xem:
  - Chữ có lỗi dấu, có ký tự lạ (ví dụ mã ASS lọt ra như "150)}") không.
  - Phụ đề có chồng lên nhau không.
  - Chữ có bị nút TikTok che không.
  - Cảnh có khớp với lời không.
- Đo âm lượng (`ffmpeg -af ebur128`): mục tiêu khoảng −14 LUFS. Kiểm tra thời lượng đúng yêu cầu.
- Có lỗi thì sửa rồi dựng lại, không gửi bản lỗi.

### Bước 8 – Giao file và hỏi chỉnh sửa
- Gửi file mp4 cho người dùng.
- Tóm tắt ngắn: thời lượng, giọng đọc, nhạc, những điểm đã làm khác kịch bản hoặc chưa khớp (ví dụ thiếu cảnh chứng minh cho một ý).
- Hỏi người dùng muốn chỉnh gì: tốc độ đọc, chữ, nhạc, thứ tự cảnh.
- Mỗi lần chỉnh: sửa `plan.json` rồi chạy lại Bước 6. Không cần làm lại từ đầu.

## Ghi chú kỹ thuật
- **Cần có:** ffmpeg có libass, python3 có numpy, curl. Script tự cài `edge-tts` và `gdown` bằng pip nếu thiếu.
- **Font:** script tự chọn Inter ExtraBold/SemiBold, rồi đến Montserrat, cuối cùng là DejaVu Sans. Font nào cũng đủ dấu tiếng Việt.
- **Proxy:** edge-tts không tự dùng proxy của môi trường. Script tự truyền `--proxy $HTTPS_PROXY` khi biến này có giá trị.
- **Gỡ lỗi phụ đề ASS:** một dòng Dialogue phải đủ 10 trường, có trường Effect để trống (`,0,0,0,,`). Thiếu trường này thì mã hiệu ứng sẽ hiện thành chữ trên màn hình.
