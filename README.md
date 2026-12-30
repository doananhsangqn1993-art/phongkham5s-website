# Website phòng khám Tiết niệu, Nam khoa, Niệu nữ

Website tĩnh viết bằng HTML, CSS và JavaScript thuần. Không cần máy chủ, không cần cơ sở dữ liệu. Đưa lên GitHub và bật GitHub Pages là chạy được.

## Trong thư mục có gì

| Tệp, thư mục | Nội dung |
| --- | --- |
| `index.html` | Trang chủ |
| `dat-lich.html` | Trang đặt lịch: chọn chuyên khoa, ngày, khung giờ, để lại số điện thoại |
| `goi-kham.html` | Năm gói khám, mỗi gói ghi rõ dành cho ai, gồm những gì, giá |
| `bac-si.html` | Hồ sơ bác sĩ |
| `hoi-dap.html` | 17 bài hỏi đáp, lọc được theo chuyên khoa, và các câu hỏi về đặt lịch, chi phí |
| `lien-he.html` | Địa chỉ, giờ khám, bản đồ |
| `tiet-nieu/`, `nam-khoa/`, `nieu-nu/`, `benh-lay-qua-duong-tinh-duc/` | Trang giới thiệu từng phân khu và một trang cho mỗi bệnh (22 bài) |
| `assets/css/style.css` | Toàn bộ giao diện. Màu sắc, phông chữ, bo góc đặt ở đầu tệp |
| `assets/css/trang-chu.css`, `assets/js/trang-chu.js` | Giao diện và chuyển động riêng của trang chủ (nền nước, chuỗi hình giải phẫu 3D ở `assets/img/giai-phau/`) |
| `assets/js/main.js` | Menu điện thoại, hỏi đáp, đặt lịch |
| `assets/img/` | Nơi để ảnh |
| `_nguon/` | Nội dung gốc dạng văn bản và công cụ dựng lại trang |

## Đưa lên GitHub, không cần cài gì

1. Đăng nhập github.com, bấm dấu **+** ở góc phải, chọn **New repository**.
2. Đặt tên, ví dụ `phong-kham`. Chọn **Public** (GitHub Pages miễn phí chỉ dùng cho repo công khai). Bấm **Create repository**.
3. Ở trang repo vừa tạo, bấm **uploading an existing file**.
4. Giải nén tệp zip trên máy. Mở thư mục `site-github`, chọn **tất cả** tệp và thư mục bên trong (kể cả tệp `.nojekyll`), kéo thả vào trang GitHub. Bấm **Commit changes**.
   Trên máy Mac, tệp `.nojekyll` bị ẩn. Bấm Cmd + Shift + dấu chấm trong Finder để hiện ra.
5. Vào **Settings**, chọn **Pages** ở cột trái. Mục **Source** chọn **Deploy from a branch**, nhánh **main**, thư mục **/ (root)**, bấm **Save**.
6. Chờ một hai phút, tải lại trang Settings > Pages. Địa chỉ website hiện ở đầu trang, dạng `https://ten-tai-khoan.github.io/phong-kham/`.

Nếu anh quen dùng Git trên máy:

```
cd site-github
git init
git add .
git commit -m "Website phòng khám"
git branch -M main
git remote add origin https://github.com/ten-tai-khoan/phong-kham.git
git push -u origin main
```

## Điền thông tin thật

Mọi chỗ cần điền đều nằm trong ngoặc vuông, ví dụ `[Tên phòng khám]`, `[số điện thoại]`, `[giá]`. Trên website, những chỗ này có nền vàng nhạt để dễ nhận ra. Khi điền xong thì nền vàng tự mất.

Có hai cách.

**Cách 1: sửa một tệp rồi dựng lại (nên dùng).** Mở `_nguon/thong-tin.json` và điền:

- `dien_thoai_hien_thi`: số điện thoại hiện trên web, ví dụ `0901 234 567`
- `dien_thoai_goi`: số viết liền để bấm gọi, ví dụ `0901234567`
- `zalo`: đường dẫn Zalo, ví dụ `https://zalo.me/0901234567`
- `form_endpoint`: địa chỉ nhận lịch đặt (xem phần dưới)
- `gio_kham`: giờ mở cửa hiện ở trang chủ, trang liên hệ, chân trang
- `giay_phep`: số giấy phép hoạt động
- `khung_gio`, `khung_gio_cuoi_tuan`, `ngay_cuoi_tuan`: khung giờ nhận đặt lịch ngày thường, cuối tuần, và những ngày tính là cuối tuần (0 là Chủ nhật, 6 là thứ Bảy)
- `so_ngay_dat_truoc`, `ngay_nghi_trong_tuan`: số ngày cho đặt trước, ngày nghỉ (0 là Chủ nhật, 1 là thứ Hai...)
- `ngay_nghi`: ngày nghỉ lễ, dạng `2027-01-01`. Trang đặt lịch bỏ qua những ngày này và ghi chú cho khách biết
- `thay_the`: bên trái là chữ trong ngoặc, bên phải là chữ thật. Ví dụ `"[Tên phòng khám]": "Phòng khám Tiết niệu An Khang"`
- `gia_goi`: giá từng gói

Sau đó mở Terminal (hoặc Command Prompt) tại thư mục repo và chạy:

```
python3 _nguon/build.py
```

Lệnh này tạo lại tất cả trang HTML. Máy chỉ cần có Python 3, không phải cài thêm gì. Xong thì đưa các tệp mới lên GitHub.

Muốn sửa câu chữ trong bài, sửa các tệp `.md` trong `_nguon/noi-dung/` rồi chạy lại lệnh trên. Tệp `chung.md` chứa trang chủ, gói khám, hồ sơ bác sĩ, hỏi đáp. Các tệp còn lại là bài theo từng bệnh.

**Cách 2: sửa thẳng trên GitHub.** Mở repo, bấm phím chấm `.` để vào trình soạn thảo trên web. Dùng **Tìm và thay trong mọi tệp** (Ctrl + Shift + H), gõ `[Tên phòng khám]` và chữ thay thế, bấm thay tất cả, rồi commit. Cách này nhanh nhưng nếu sau này chạy lại `build.py` thì phải điền lại ở `thong-tin.json`.

Vài chỗ có nhiều nghĩa như `[số]` (số giấy phép, số ngày kiêng xuất tinh...) cần sửa từng chỗ. Tìm chữ `[` trong toàn bộ thư mục để rà lần cuối.

## Video

Video ngắn của bác sĩ khai báo trong `_nguon/noi-dung/video.json`. Mỗi video cần hai tệp cùng tên (`ma`) trong `assets/video/`: `.mp4` đã nén còn 720x1280 (khoảng 1 đến 2,5 MB) và `.webp` làm ảnh bìa. Ô `trang` ghi các bài sẽ gắn video, ví dụ `nam-khoa/giam-ham-muon`; để trống thì video chỉ hiện ở trang Hỏi đáp. Thêm `"vi_tri": "cuoi"` nếu muốn video nằm cuối bài thay vì sau đoạn mở đầu. Muốn tạm ẩn một video: thêm `"an": true` và lấy hai tệp của nó ra khỏi `assets/video/`, cất ở ngoài repo (repo công khai). Bỏ `"an"` và chép hai tệp vào lại để hiện lại. Lệnh nén:

```
ffmpeg -i goc.mp4 -vf scale=720:-2 -c:v libx264 -crf 27 -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart assets/video/ten.mp4
```

## Ảnh

Trang chủ được thiết kế để đẹp sẵn khi chưa có ảnh. Chỉ cần ảnh bác sĩ:

| Tên tệp | Chỗ dùng |
| --- | --- |
| `bac-si.jpg` | Chân dung bác sĩ ở trang hồ sơ, tỉ lệ dọc 4:5 |
| `bac-si-2.jpg` | Ảnh bác sĩ ở trang chủ, tỉ lệ dọc 4:5. Thiếu ảnh nào thì chỗ đó hiện khối màu chữ BS |

Đặt ảnh vào `assets/img/` (đuôi `.jpg`, `.png` hoặc `.webp` đều được), rồi chạy lại `build.py`.

Ảnh nên rộng khoảng 1600 điểm ảnh và dưới 300 KB để trang tải nhanh trên điện thoại. Ảnh có người bệnh phải có sự đồng ý bằng văn bản và không để lộ mặt nếu họ không muốn.

## Nhận lịch đặt

GitHub Pages không tự lưu được dữ liệu. Có ba cách nhận lịch, website tự dùng cách cao nhất đã cài:

1. **Google Calendar (nên dùng).** Mỗi lịch đặt thành một sự kiện trong Google Calendar của phòng khám. Giờ đã có người đặt tự gạch trên web, hai người không đặt trùng được. Cách cài ở mục dưới.
2. **Formspree.** Đăng ký miễn phí tại formspree.io, tạo một form, dán địa chỉ dạng `https://formspree.io/f/abcdwxyz` vào `form_endpoint` trong `thong-tin.json`, chạy lại `build.py`. Mỗi lịch đặt gửi về email, nhưng web không biết giờ nào đã kín.
3. **Chưa gắn gì (mặc định).** Khi bấm giữ chỗ, người bệnh thấy nút soạn sẵn tin nhắn SMS gửi tới số phòng khám, kèm nút gọi.

Với cả ba cách, sau khi đặt người bệnh đều có nút "Thêm vào Google Calendar của bạn" để tự lưu lịch hẹn vào điện thoại. Sự kiện đó chỉ ghi "Lịch hẹn tại Phòng khám 5S", không ghi tên bệnh.

### Nối đặt lịch với Google Calendar

Làm một lần, mất khoảng 10 phút. Dùng tài khoản Google của phòng khám (tài khoản sở hữu lịch muốn nhận lịch hẹn).

1. Vào [script.google.com](https://script.google.com), bấm **Dự án mới**. Đặt tên, ví dụ `Dat lich phong kham`.
2. Xóa hết nội dung có sẵn trong tệp `Code.gs`. Mở tệp `_nguon/google-calendar/dat-lich.gs` trong thư mục này, sao chép toàn bộ, dán vào. Bấm biểu tượng lưu.
3. Sửa phần **CẤU HÌNH** ở đầu tệp nếu cần:
   - `CALENDAR_ID`: để `'primary'` là dùng lịch chính. Muốn tách riêng, tạo một lịch mới tên "Lịch khám" trong Google Calendar, vào Cài đặt của lịch đó, sao chép **ID lịch** và dán vào.
   - `SLOT_MINUTES`: số phút mỗi lượt khám, mặc định 30. Nhớ sửa `phut_moi_luot` trong `thong-tin.json` cho giống.
   - `NOTIFY_EMAIL`: điền email nếu muốn nhận thư mỗi khi có lịch mới.
4. Bấm **Triển khai** (Deploy) > **Tùy chọn triển khai mới** (New deployment). Bấm bánh răng, chọn **Ứng dụng web** (Web app).
   - Thực thi với tư cách (Execute as): **Tôi** (Me).
   - Ai có quyền truy cập (Who has access): **Bất kỳ ai** (Anyone).
5. Bấm **Triển khai**. Google hỏi cấp quyền: chọn tài khoản phòng khám, bấm **Nâng cao** > **Đi tới … (không an toàn)** > **Cho phép**. Cảnh báo này hiện vì script do chính bạn viết, chưa qua Google duyệt.
6. Sao chép **URL ứng dụng web**, dạng `https://script.google.com/macros/s/.../exec`. Dán vào `google_calendar_url` trong `_nguon/thong-tin.json`, chạy lại `python _nguon/build.py`, rồi đưa các tệp mới lên GitHub.
7. Thử: mở trang đặt lịch trên web, đặt một giờ bất kỳ. Sự kiện "Lịch khám: tên (số điện thoại)" sẽ hiện trong Google Calendar. Tải lại trang đặt lịch, giờ đó đã bị gạch.

Lưu ý:

- **Muốn chặn một giờ** (bác sĩ bận, nghỉ đột xuất): tạo một sự kiện có giờ trong lịch đó. Web sẽ gạch giờ đó. Sự kiện cả ngày (ví dụ ngày lễ) không chặn giờ. Muốn nghỉ cả ngày, tạo một sự kiện từ giờ mở cửa đến giờ đóng cửa.
- **Sửa script sau này:** sửa xong phải vào **Triển khai** > **Quản lý triển khai**, bấm bút chì, chọn **Phiên bản mới**, rồi **Triển khai**. Làm như vậy thì URL giữ nguyên.
- **Riêng tư:** web chỉ đọc được giờ bắt đầu và kết thúc của các sự kiện, không đọc được tên hay nội dung. Tên và số điện thoại người bệnh chỉ nằm trong Google Calendar của phòng khám. Chỉ chia sẻ lịch này cho người cần xem.
- Phòng khám vẫn nên gọi xác nhận như nội dung đã ghi trên trang.

## Bản đồ

Mở Google Maps, tìm phòng khám, bấm **Chia sẻ**, chọn **Nhúng bản đồ**, sao chép đoạn mã `<iframe ...>`. Dán vào `ban_do_iframe` trong `thong-tin.json` (đổi dấu `"` trong đoạn mã thành `'`), chạy lại `build.py`.

## Tên miền riêng

Nếu có tên miền như `phongkham.vn`: vào Settings > Pages, mục **Custom domain** điền tên miền, rồi trỏ DNS theo hướng dẫn của GitHub. Sau đó điền `ten_mien` trong `thong-tin.json` (ví dụ `https://phongkham.vn`) và chạy lại `build.py`. Lệnh sẽ tạo thêm `sitemap.xml` và `robots.txt` để Google tìm thấy các trang.

## Trước khi công khai

- Nội dung quảng cáo dịch vụ khám chữa bệnh cần được Sở Y tế xác nhận trước khi đăng. Chân trang hiện không ghi số xác nhận. Khi có số, thêm lại vào phần chân trang trong `_nguon/build.py`.
- Chỉ giữ những cam kết phòng khám làm được thật: khám riêng một bác sĩ một người bệnh, khung giờ buổi tối, tin nhắn không ghi tên bệnh, nhân viên nữ đi cùng khi khám niệu nữ.
- Bỏ dịch vụ nằm ngoài phạm vi chuyên môn ghi trên giấy phép. Xét nghiệm HIV tại phòng khám là sàng lọc, cần ghi đúng nơi giới thiệu khẳng định và nơi có thuốc dự phòng sau phơi nhiễm.
- Khung giờ trong trang đặt lịch là ví dụ. Sửa theo lịch làm việc thật.
- Quy định ai được đọc tin nhắn Zalo và cách xóa ảnh người bệnh gửi.

## Tính năng tiếp cận khách hàng

- **Tự kiểm tra** (`tu-kiem-tra/`): 4 bài theo thang IPSS, IIEF-5, PEDT, ICIQ-UI SF. Điểm tính ngay trên máy người dùng, không gửi đi đâu. Câu hỏi và mức điểm sửa trong `QUIZZES` ở `_nguon/build.py`. Các bài viết liên quan tự hiện thẻ gợi ý (xem `QUIZ_FOR_ARTICLE`).
- **Hỏi bác sĩ ẩn danh** (cuối trang Hỏi đáp): khi đã điền `google_calendar_url`, câu hỏi được lưu vào bảng tính "Câu hỏi từ website" trong Google Drive. Bảng tính này do script tự tạo. Khi chưa nối, câu hỏi được chép lại và Zalo được mở ra để khách tự dán. Sau khi cập nhật `dat-lich.gs`, nhớ **Triển khai, chọn Quản lý triển khai, sửa phiên bản thành Mới** để script nhận phần câu hỏi.
- **Bản đồ** ở trang Liên hệ tự lấy theo địa chỉ. Muốn dùng mã nhúng riêng thì dán vào `ban_do_iframe`.
- **Khu vực phục vụ** (`khu-vuc.html`): nội dung sửa trong `AREAS` ở `build.py`.
- **Dữ liệu có cấu trúc** (schema.org): MedicalClinic ở trang chủ, Liên hệ và Khu vực; Physician ở trang Bác sĩ; FAQPage ở trang Hỏi đáp. Kiểm tra tại search.google.com/test/rich-results.
- **Đồng ý xử lý dữ liệu** ở form đặt lịch và trang `chinh-sach-bao-mat.html`, theo Nghị định 13/2023/NĐ-CP.
- **Google Analytics 4**: điền `ga4_id` (dạng G-XXXXXXXXXX) rồi chạy lại `build.py`. Website đếm các sự kiện `bam_goi`, `bam_zalo`, `bam_ban_do`, `bam_dat_lich`, `dat_lich_xong`, `lam_xong_tu_kiem_tra`, `gui_cau_hoi`, và không gửi tên, số điện thoại hay điểm tự kiểm tra.
- **Google Tag Manager**: điền `gtm_id` (dạng GTM-XXXXXXX). Mỗi sự kiện ở trên cũng được đẩy vào `dataLayer`, trong GTM tạo trình kích hoạt "Sự kiện tùy chỉnh" đúng tên sự kiện. Nếu đã gắn GA4 bằng `ga4_id` thì đừng gắn thêm thẻ GA4 trong GTM, kẻo đếm đôi.
- **Google Ads**: điền `google_ads_id` (AW-XXXXXXXXX) và `google_ads_nhan_dat_lich` (nhãn của chuyển đổi Đặt lịch). Mỗi lượt đặt lịch thành công được báo về Google Ads là một chuyển đổi.
- **SEO địa phương**: điền `toa_do` (vĩ độ, kinh độ lấy từ Google Maps) và `lien_ket_khac` (link Google Maps, Facebook, YouTube... của phòng khám) để dữ liệu có cấu trúc đầy đủ hơn. Sitemap tự ghi ngày sửa của từng trang, lưu trong `_nguon/lastmod.json`.
- **`.htaccess`**: trên Hostinger, chặn truy cập vào `_nguon/`, `README.md`.

## Bài viết chuẩn SEO

Mỗi bài trong `_nguon/noi-dung/*.md` có thể thêm các dòng sau, ngay dưới dòng `Tiêu đề trang:`:

- `Tiêu đề SEO:` là tiêu đề hiện trên Google, nên dài khoảng 40 đến 55 ký tự và chứa từ khóa chính.
- `Mô tả:` là đoạn mô tả hiện dưới tiêu đề trên Google, dài khoảng 120 đến 155 ký tự.
- `Duyệt: chờ bác sĩ` dùng cho bài chưa được bác sĩ đọc lại. Khi còn dòng này, trang không ghi "Bài viết được bác sĩ kiểm duyệt". Bác sĩ đọc xong thì **xóa dòng này** rồi chạy lại `build.py`.
- Mục `### Câu hỏi thường gặp`, với câu hỏi in đậm `**...?**` và câu trả lời ở đoạn ngay sau, sẽ tự tạo dữ liệu FAQ cho Google.

Muốn thêm bài mới: viết thêm một mục `## Tên bài` ở cuối tệp chuyên khoa, rồi thêm đường dẫn (slug) vào cuối danh sách `slugs` của chuyên khoa đó trong `PHAN_KHU` ở `build.py`. Thứ tự slug phải đúng thứ tự bài trong tệp.

## Hình giải phẫu 3D ở trang chủ

Chuỗi ảnh trong `assets/img/giai-phau/` được dựng bằng Blender từ mô hình giải phẫu có giấy phép dùng thương mại. Giấy phép yêu cầu ghi nguồn, nên **không xóa dòng "Nguồn hình" cuối trang chủ**.

- Nam: BodyParts3D © The Database Center for Life Science, CC BY 4.0 (qua gói npm `@dagno/anatomy-model`).
- Nữ: BodyParts3D và Human Reference Atlas 3D Reference Organs (HuBMAP), chỉnh bởi [open-anatomy-3d](https://github.com/MervinR07/open-anatomy-3d), CC BY 4.0.
- Phần đã chỉnh: tô màu lại, làm mịn, bỏ bớt xương và mạch máu để thấy cơ quan bên trong, cắt ngắn niệu đạo nam. Ở mô hình nữ, tử cung và buồng trứng được dời lên phía trên và ra sau bàng quang, bàng quang và âm đạo được thu nhỏ cho đúng tương quan. Bác sĩ cần duyệt trước khi dùng.
- Hình bàng quang chức năng (`d`): mô hình nam cắt dọc ngang bàng quang; thành bàng quang được dựng dày lên, nước tiểu và cơ thắt niệu đạo là phần vẽ thêm để minh họa. Bác sĩ cần duyệt.
- Tên tệp: `a` là tiết niệu, `b` là niệu nữ, `c` là nam khoa và niệu đạo, `d` là bàng quang chức năng; đuôi `-l` là ảnh nét ở điểm dừng; `o-*` là ảnh nhỏ trong mục 5 chuyên ngành.

## Địa chỉ và bản đồ

`build.py` tự gắn liên kết Google Maps vào mọi chỗ ghi địa chỉ trong thân trang (hàm `noi_dia_chi`), nên khi viết bài chỉ cần gõ địa chỉ bình thường. Nút Chỉ đường dùng `ma_dia_diem` và `ten_tren_ban_do` trong `thong-tin.json`. Lượt bấm được đếm bằng sự kiện `bam_ban_do`.
