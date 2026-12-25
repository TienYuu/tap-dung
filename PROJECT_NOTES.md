# Ghi chú dự án: Tập Đúng

Đọc file này trước khi sửa. Mỗi lần làm xong, cập nhật mục **Hiện trạng** và thêm một mục vào đầu **Nhật ký**.

- **Loại app:** PWA thuần HTML, CSS, JS (ES modules), không framework, không máy chủ. Chạy offline bằng service worker.
- **Đưa lên:** GitHub Pages, nhánh `main`, thư mục gốc. Đẩy lên `main` là cập nhật app của người dùng.
- **Lệnh:** `npm run build` (bắt buộc sau mọi lần sửa), `npm test`, `npm start`. Cần Node 22 trở lên.
- **Người dùng:** tập một mình, ở miền Bắc (nước uống tính theo bốn mùa). Cần thuyết minh chi tiết, hình giống người thật và tách từng bước.

## Hiện trạng

| Phần | Có | Kế hoạch |
|---|---|---|
| Bát đoạn cẩm | Giương cung bắn điêu | đủ 8 thức, neodojo có dữ liệu cho cả 8 |
| Ngũ cầm hí | Hổ vồ mồi | đủ 10 thức, neodojo có dữ liệu cho cả 10 |
| Thái cực quyền | Đơn tiên | 24 thức. UMONS-TAICHI có số đo cho khoảng 11 thức, phần còn lại dựng tay |
| Calisthenics | Kéo xà, Dip trên rings | khoảng 80 bài xà, rings, tạ tay, tay không |
| Hồ sơ thể trạng, BMI, calories, nước theo mùa | chưa | bước 4 |

## Bản đồ mã nguồn

| File | Việc |
|---|---|
| `src/main.js` | định tuyến theo `#mã-bài`, `#nguon`; dòng báo ngắn; giữ một `Stage` dùng chung |
| `src/ui/{home,move,about}.js` | mỗi trang trả về `{ title, html, ready(root) }`; `ready` trả về `{ leave, refresh }` nếu cần |
| `src/stage/stage.js` | `Stage`: `mount`, `open(move)`, `setStep`, `setView`, `showMuscles`, `clear`; `shoot` chỉ để chụp ảnh |
| `src/stage/{motion,muscles,props,trails}.js` | đọc tệp chuyển động; tô nhóm cơ lên da; xà và vòng; mũi tên đường đi |
| `src/core/{data,prefs,speech,offline}.js` | tải JSON, nhớ lựa chọn, giọng đọc, cài app |
| `tools/pictures.mjs` | chụp bìa, ảnh từng bước, ảnh nhìn gần, biểu tượng từ chính người mẫu 3D |
| `dung-hinh/` | mã Python dựng người mẫu và chuyển động, không được tải lên điện thoại |

## Dữ liệu một động tác

`data/index.json` xếp bài vào mục. `data/moves/<mã>.json`:

- `person`: `shirt` (áo thun, quần dài) hoặc `shorts` (cởi trần, quần đùi, để thấy nhóm cơ). `props`: `bar` hoặc `rings`.
- `frame`: tâm nhìn `y`, chiều cao và rộng cần thấy (mét). `view`: góc máy quay (radian, 0 là trước mặt, dương là nhìn từ bên trái người tập).
- `steps[]`: `time` [đầu, cuối] tính bằng giây trong chuyển động, `trails` là các khớp vẽ mũi tên, `still` là lúc chụp ảnh nếu khác cuối bước.
- `muscles.main`, `muscles.support`: mã trong `data/muscles.json`. Thứ tự nhóm trong file đó khớp giá trị điểm ảnh của `muscles.png` (1 + thứ tự), không đổi thứ tự.
- `basis`: nói thật hình lấy từ dữ liệu đo hay tự dựng. `sources`: tài liệu đã đối chiếu.

**Không đổi mã bài đã có.** Tệp `data/motion/<mã>.bin`: xem đầu `src/stage/motion.js`.

## Thêm một động tác

1. Tìm tài liệu chuẩn, chép yếu lĩnh và lỗi hay gặp.
2. Dựng chuyển động trong `dung-hinh/<tên>.py`, có hàm `build(rig)`:
   - có dữ liệu khớp: `theo_khop.py` (mẫu: `ho_vo_moi.py`), chỉ đặt thêm bàn tay, đầu, bàn chân theo mốc;
   - không có dữ liệu: `theo_moc.py` (mẫu: `don_tien.py` cho đứng dưới đất, `dip_vong.py` cho treo người và dụng cụ).
3. Thêm vào `BAI` trong `xuat_app.py`, chạy `python -I dung-hinh/xuat_app.py <mã>`.
4. Viết `data/moves/<mã>.json`, thêm vào `data/index.json`, thêm giờ chụp bìa vào `COVERS` trong `tools/pictures.mjs`.
5. `node tools/pictures.mjs <mã>`, xem ảnh bằng mắt, rồi `npm run build` và `npm test`.

Hệ trục: x sang trái người tập, y lên, z ra trước mặt. Bài dưỡng sinh làm bên trái trước. Dữ liệu neodojo trích từ video soi gương nên `doc()` lật lại.

## Thư viện và dữ liệu ngoài

- `vendor/three.min.js`: three.js 0.186.1, chỉ gồm phần ghi trong `tools/three-entry.js`. Tạo lại: `npm i --no-save three@0.186.1 esbuild` rồi `npx esbuild tools/three-entry.js --bundle --minify --format=esm --legal-comments=eof --outfile=vendor/three.min.js`.
- Dựng hình cần numpy, scipy, pillow và bốn bộ dữ liệu, chỉ đường bằng biến môi trường: `MAKEHUMAN` (kho makehumancommunity/makehuman), `ARA3D_DATA` (gói npm ara3d-data 1.4.0, giải nén), `NEODOJO` (kho MiaoDX/neodojo), `ECORCHE` (gói npm ecorche-body 0.3.2, giải nén; chỉ cần khi chạy `co.py`).
- Không dùng lại video gốc trong neodojo, chỉ dùng số liệu khớp.

## Nhật ký

- **2026-12-25:** bản đầu, khung app và 5 động tác.
