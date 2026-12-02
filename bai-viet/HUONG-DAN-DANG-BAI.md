# CÁCH ĐĂNG BLOG TỪ 02/12/2026: MÁY TỰ ĐĂNG, KHÔNG CẦN CLAUDE

Mỗi sáng 06:07 (giờ Việt Nam), GitHub tự chạy tệp `.github/workflows/blog.yml`, tệp này gọi `bai-viet/_dang.py`:
1. Đã có khoá `GEMINI_API_KEY` (Settings > Secrets and variables > Actions): Gemini viết trước, theo dòng đầu của `bai-viet/tieu-de.txt`; hết tiêu đề thì Gemini tự chọn chủ đề theo 5 chuyên mục. Luật viết nằm ở `bai-viet/CAU-LENH-GEMINI.md`.
2. Chưa có khoá, hoặc hôm đó Gemini hỏng: máy lấy bài dự phòng đứng đầu trong `bai-viet/kho/` để blog không đứt ngày.
3. Bài nào cũng qua bộ kiểm tra (độ dài, chuyên mục, cụm bị cấm, số liệu bịa) rồi mới đăng. Bài hỏng bị đổi đuôi `.loi`, lý do nằm ở tệp `.loi.txt` cạnh nó.
4. Máy tự tạo ảnh bìa, trang bài, danh sách bài, sơ đồ trang rồi đẩy lên. Trang lên mạng sau vài phút.

Muốn chạy ngay: vào tab Actions của kho, chọn "Dang bai blog moi ngay", bấm Run workflow.
Muốn tự thêm bài: tạo tệp mới trong `bai-viet/kho/` (chép một tệp cũ làm mẫu), kiểm tra bằng `python3 bai-viet/_dang.py kiem bai-viet/kho/<tệp>.json`.
Lịch trong Google Sheet từ nay chỉ còn là sổ ghi cũ, máy không đọc nữa.

---

(Phần dưới là quy trình cũ khi Claude đăng tay, giữ lại để tham khảo.)

# Quy trình đăng bài Blog lequydai.com/bai-viet (dành cho tác vụ tự động)

Lịch bài: Google Sheet "LỊCH BLOG LEQUYDAI.COM – ĐẠI LÊ AI"
(id 1GW4JnY6FtmHDxb0XjG8fDnkFSLKCxUO_GuYpg2O1zLA, trang "BLOG LEQUYDAI.COM").
Cột: A NGÀY · B CHUYÊN MỤC · C TIÊU ĐỀ · D TỪ KHÓA SEO · E BÀI VIẾT · F LINK BÀI ĐÃ ĐĂNG · G TIẾN ĐỘ · H DUYỆT · I GHI CHÚ

## Mỗi ngày
1. Tìm dòng có NGÀY = hôm nay (giờ Việt Nam). Cột F đã có link thì dừng, không đăng lại.
2. Cột E trống thì tự viết bài theo TIÊU ĐỀ, CHUYÊN MỤC, TỪ KHÓA SEO; ghi bài vào cột E, cột G = "Đã viết".
3. Thêm 1 mục vào `bai.json` → mảng `bai` với các trường:
   - `slug`: không dấu, nối gạch, ngắn (5–8 từ)
   - `cd`: đúng 1 trong 5 chuyên mục: Công cụ AI miễn phí · Chatbot Zalo chăm khách · Làm video bằng AI · Vận hành bằng Agent · Vibe Coding
   - `phut`, `ngay` (dd/mm/yyyy), `iso` (yyyy-mm-dd)
   - `tieu_de`: viết thường như câu bình thường (không VIẾT HOA cả câu)
   - `bia`: 3 dòng cho ảnh bìa, cách nhau bằng `|`, mỗi dòng ≤ 22 ký tự, dòng 2 được tô vàng
   - `anh`: BỎ TRỐNG trường này. `_bia.py` tự chọn ảnh thật của anh Đại trong `img/blog/` (ảnh dùng ít nhất, không trùng bài gần đây) để bìa mỗi bài một ảnh khác, không nhàm. Có ảnh mới của anh thì thêm vào `img/blog/anh-XX.jpg` (dọc 720x1080, mặt nằm trọn trong khung, sáng, tươi)
   - `mo_ta`: 1–2 câu (≤ 160 ký tự), có từ khoá SEO
   - `tra_loi`: ô "Trả lời nhanh" 2–3 câu, trả lời thẳng câu hỏi của tiêu đề
   - `than`: HTML, các mục `<h2>`, đoạn `<p>` ngắn, danh sách `<ul>/<ol>`, có ví dụ cụ thể
   - `o`: 2 ô giới thiệu cuối bài, chọn trong: congcu, donmay, chu, zaloai, vanhanh, video, vibe (hợp với chuyên mục)
4. Chạy `python3 bai-viet/_bia.py` TRƯỚC (tự chọn ảnh, ghi trường `anh` vào bai.json, tạo ảnh bìa cho bài mới), rồi mới chạy `python3 bai-viet/_tao.py`. Chạy ngược thứ tự thì `_tao.py` báo lỗi thiếu `anh`.
5. Commit + push lên nhánh main của repo lequydailb-dotcom/lequydai-home. Trang lên mạng sau 1–2 phút.
6. Ghi vào Sheet: cột F = https://lequydai.com/bai-viet/<slug>/ · cột G = "Đã đăng".

## Luật viết
- Tiếng Việt thuần, giọng người thật, xưng "tôi" hoặc "Đại"; không dấu hiệu AI, không chen chữ tiếng Anh khi có từ Việt.
- Dễ làm, tự động, tiết kiệm thời gian; ví dụ cụ thể cho người bán hàng nhỏ.
- Luôn ghi "ChatGPT hoặc Claude", không chỉ một cái.
- Không bịa số liệu, không hứa doanh thu. Không có số thật thì nói chung chung.
- Mỗi đoạn dưới 150 chữ, cả bài dưới 600 chữ.
- Tên thương hiệu chỉ viết "ĐẠI LÊ AI".
- Trên web không có ô bình luận: kêu gọi nhắn Zalo 0972 782 782 hoặc vào nhóm Zalo, không ghi "bình luận bên dưới".
- Bài phải hợp chuyên mục và dẫn khéo về công cụ hoặc khoá học liên quan qua 2 ô cuối bài.

## Khi không đẩy được mã
- Anh Đại đã đồng ý (21/11/2026) cho gắn kho này với quyền đẩy mã và đẩy thẳng lên nhánh main để đăng blog, chỉ trong thư mục `bai-viet/`.
- Nếu vẫn bị từ chối quyền: không tìm đường vòng. Viết bài vào cột E, ghi đúng thông báo lỗi vào cột I, và báo anh: "BLOG CHƯA ĐĂNG ĐƯỢC HÔM NAY: anh mở chat nhắn 'đăng blog' để em đăng tay."
- Không viết chủ đề "bán online không ôm kho / tìm nguồn hàng" (anh nói 17/11/2026 không phải việc chính).
