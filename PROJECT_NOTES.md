# Ghi chú dự án: Tập Đúng

Đọc file này trước khi sửa. Mỗi lần làm xong, cập nhật mục **Hiện trạng** và thêm một mục vào đầu **Nhật ký**.

- **Loại app:** PWA thuần HTML, CSS, JS (ES modules), không framework, không máy chủ. Chạy offline bằng service worker.
- **Đưa lên:** GitHub Pages, nhánh `main`, thư mục gốc. Đẩy lên `main` là cập nhật app của người dùng.
- **Lệnh:** `npm run build` (bắt buộc sau mọi lần sửa), `npm test`, `npm start`. Cần Node 22 trở lên.
- **Người dùng:** tập một mình, ở miền Bắc (nước uống tính theo bốn mùa). Cần thuyết minh chi tiết, người mẫu giải phẫu xám thấy rõ thớ cơ, đầu trơn không có ngũ quan, và hình tách từng bước.

## Hiện trạng

Đủ cả bốn phần của kế hoạch, thêm phần tự soạn bài tập (mục "Bài của tôi").

| Phần | Có | Chuyển động lấy từ đâu |
|---|---|---|
| Bát đoạn cẩm | 8 thức, nối liền | neodojo; đoạn vào thế 2 giây tự dựng |
| Ngũ cầm hí | 10 thức, nối liền | neodojo; đoạn vào thế 2 giây tự dựng, ghi rõ trong `basis` của từng bài |
| Thái cực quyền | 24 thức, nối liền, đủ số lần lặp | dựng tay theo bản thuyết minh từng nhịp, không phải số đo |
| Bát cực quyền | bài lão giá 28 thức, gộp thành 18 đoạn (mã `bc-…`), nối liền, kết thúc đúng hướng ban đầu | dựng tay theo bản thuyết minh bằng chữ; góc quay ở thức 19 đến 24 và 27 là tự chọn |
| Calisthenics | 89 bài: xà đơn 15, xà kép 4, rings 12, tạ tay 24, tay không 34 | dựng tay theo tài liệu kỹ thuật ghi trong `sources` |
| Bài của tôi | tự soạn bài từ 149 động tác, chạy có đếm giờ, tiếng báo, tập tiếp khi lỡ thoát | |
| Bài mẫu | 54 bài: toàn thân 5, thân trên 4, thân dưới 4, mỗi nhóm cơ 2 đến 3 | tự soạn theo ACSM 2026 và Recommended Routine, chưa có huấn luyện viên duyệt |
| Sức khoẻ | hồ sơ, BMI, calories, nước theo bốn mùa | công thức và nguồn trong `src/core/body.js` |

Có thể làm thêm: huấn luyện viên xem lại Thái cực quyền, Bát cực quyền và các bài mẫu, lịch tập.

## Bản đồ mã nguồn

| File | Việc |
|---|---|
| `src/main.js` | định tuyến theo `#mã-bài`, `#mã-bài/lien` (chạy liền cả bài), `#bai-tap`, `#bai-tap/moi`, `#bai-tap/<mã>` (soạn), `#bai-mau`, `#bai-mau/<mã>` (bài mẫu), `#tap/<mã>` (tập, nhận cả mã bài mẫu), `#suc-khoe`, `#nguon`; dòng báo ngắn; giữ một `Stage` dùng chung |
| `src/ui/{home,move,health,about}.js` | mỗi trang trả về `{ title, html, ready(root) }`; `ready` trả về `{ leave, refresh }` nếu cần |
| `src/ui/browser.js` | danh sách động tác có chia phần, bộ lọc, ô tìm; trang đầu và bảng chọn lúc soạn bài dùng chung |
| `src/ui/{workouts,compose,train}.js` | danh sách bài đã soạn; soạn và sửa (lưu ngay mỗi lần đổi); trang tập theo bài |
| `src/core/{workouts,session}.js` | dữ liệu bài tự soạn, trải thành từng hiệp; máy trạng thái chuẩn bị, tập, nghỉ, xong. Không đụng tới trang nên kiểm thử được bằng Node |
| `src/core/samples.js`, `src/ui/samples.js` | đọc bài mẫu, đổi sang dạng bài tự soạn, đếm hiệp theo nhóm cơ; trang danh sách và trang xem trước |
| `src/core/{cues,backup}.js` | tiếng bíp, rung, giữ sáng màn hình; file sao lưu gồm hồ sơ và bài tự soạn |
| `src/stage/stage.js` | `Stage`: `mount`, `open(move, continues)` (nối cảnh, không nhảy máy quay khi chạy liền), `chained` và `onEnd`, `setStep`, `setView`, `showMuscles`, `clear`; `shoot` chỉ để chụp ảnh |
| `src/stage/flesh.js` | da và cơ đi theo xương: xoay quanh tâm tính sẵn để khớp không xẹp, đo chiều dài từng cơ mỗi khung hình để cơ co thì phồng, giãn thì dẹt. `BULGE`, `THINNEST`, `THICKEST` chỉnh độ mạnh |
| `src/stage/{motion,muscles,props,trails}.js` | đọc tệp chuyển động; tô nhóm cơ lên da; dụng cụ (xà, vòng, tạ, ghế…); mũi tên đường đi |
| `src/core/{data,catalog,prefs,speech}.js` | tải JSON, danh mục và lọc bài, nhớ lựa chọn, giọng đọc |
| `src/core/{profile,body}.js` | hồ sơ lưu trên máy; công thức BMI, calories, nước |
| `src/core/offline.js`, `sw.js` | cài app và lưu để dùng khi mất mạng: phần lõi lưu lúc cài, phần còn lại trang tải dần; mỗi file lưu kèm mã nội dung nên bản mới chỉ tải file đã đổi |
| `tools/build.mjs` | tạo `data/catalog.json` và `precache.js` |
| `tools/pictures.mjs` | chụp bìa, ảnh từng bước, ảnh nhìn gần, biểu tượng từ chính người mẫu 3D |
| `dung-hinh/` | mã Python dựng người mẫu và chuyển động, không được tải lên điện thoại |

## Dữ liệu một động tác

`data/index.json` xếp bài vào mục, chỉ dùng khi `npm run build` để tạo `data/catalog.json` cho trang đầu. `data/moves/<mã>.json`:

- Cả app dùng một người mẫu `data/people/giai-phau.glb`. `props`: mảng `{ type, … }`, các loại ở `src/stage/props.js`.
- Riêng calisthenics: `equipment` (mã trong `src/core/catalog.js`), `level` 1 đến 3, `muscles`. `avoid`: mã chỗ đau trong `src/core/profile.js`; chỉ ghi khi bài thật sự dồn lực vào chỗ đó, vì app sẽ hiện lời nhắc.
- `frame`: tâm nhìn `y`, chiều cao và rộng cần thấy (mét). `view`: góc máy quay (radian, 0 là trước mặt, dương là nhìn từ bên trái người tập).
- `travels`: true khi người mẫu bước tới, bước lui nhiều (Bát cực quyền), để máy quay đi theo cả chiều trước sau.
- `steps[]`: `time` [đầu, cuối] tính bằng giây trong chuyển động, `trails` là các khớp vẽ mũi tên, `still` là lúc chụp ảnh nếu khác cuối bước, `view` là góc máy riêng của bước. `cover`: `{ time, angle }` cho ảnh bìa.
- `muscles.main`, `muscles.support`: mã trong `data/muscles.json`. Thứ tự nhóm trong file đó khớp giá trị điểm ảnh của `muscles.png` (1 + thứ tự), không đổi thứ tự.
- `lead`: số giây vào thế ở đầu thức (Bát đoạn cẩm, Ngũ cầm hí). Khi lặp một thức, đoạn này chỉ chạy lần đầu.
- `data/index.json`: mục có `"chain": true` là một bài liền. `kind` là dòng nhỏ dưới tên mục, `count` thay cho số thức đếm được khi một đoạn gộp nhiều thức. **Khung đầu của mỗi thức phải trùng khung cuối thức trước**, thức cuối trùng thức đầu; `npm test` kiểm tra (dưới 0,5 độ, 2 mm).
- `basis`: nói thật hình lấy từ dữ liệu đo hay tự dựng. `sources`: tài liệu đã đối chiếu.

- `dose`: ngoài để đọc, `planOf` trong `tools/build.mjs` còn lấy số hiệp gợi ý từ câu này. Viết đúng mẫu "3 hiệp, mỗi hiệp 8 đến 15 lần mỗi chân. Nghỉ 1 phút." hoặc "3 lần, mỗi lần 20 đến 40 giây. Nghỉ 1 phút."

**Không đổi mã bài đã có**, vì bài người dùng tự soạn cũng trỏ tới mã đó. Tệp `data/motion/<mã>.bin`: xem đầu `src/stage/motion.js`.

## Dữ liệu bài tự soạn

Lưu trong `localStorage`, khoá `tap-dung-bai-tap`: `[{ id, name, rounds, roundRest, last, items: [{ move, sets, kind, amount, rest }] }]`. `kind` là `reps` (calisthenics: lần, người tập tự bấm xong; dưỡng sinh: lượt của người mẫu, đủ lượt tự sang) hoặc `time` (giây). `rest` là giây nghỉ sau mỗi hiệp. Buổi đang dở ở khoá `tap-dung-dang-tap`, giữ 3 giờ. Đổi dạng dữ liệu thì `cleanWorkouts` phải đọc được dạng cũ.

## Dữ liệu bài mẫu

`data/samples.json`: `kinds[]` gồm `toan-than`, `than-tren`, `than-duoi` (có `name`), rồi mỗi nhóm cơ một mục (mã lấy từ `data/muscles.json`, tên cũng lấy ở đó). Mỗi bài: `{ id, name, about, rounds?, roundRest?, items: [{ move, sets?, rest? }] }`. Số nào không ghi thì lấy số gợi ý của động tác, nên thường chỉ cần ghi `move`. Mã bài phải có dấu gạch ngang để không trùng mã bài tự soạn. Mức và thứ cần có (xà thấp, ghế chắc, tường) app tự suy từ động tác, đừng viết lại trong `about`.

Cách xếp: động tác nặng hoặc cần thăng bằng trước, nhẹ sau; bật nhảy, vung tạ để đầu; phần lớn 3 hiệp một động tác. `npm test` kiểm tra bài có đánh đúng nhóm cơ ghi trên tên không.

## Thêm một động tác

1. Tìm tài liệu chuẩn, chép yếu lĩnh và lỗi hay gặp.
2. Dựng chuyển động trong `dung-hinh/<tên>.py`, có hàm `build(rig)`. Ba bài dưỡng sinh và Bát cực quyền dùng `THU_TU` và `ca_bai(rig)` để dựng cả bài theo thứ tự, thức sau lấy tư thế cuối của thức trước (`noi_tiep.py`):
   - có dữ liệu khớp: `theo_khop.py` (mẫu: `ho_vo_moi.py`), chỉ đặt thêm bàn tay, đầu, bàn chân theo mốc;
   - không có dữ liệu: `theo_moc.py` (mẫu: `the_tap.py` cho bài calisthenics, đã có sẵn cách đặt tay lên xà, vòng, tạ, sàn);
   - Thái cực quyền: `thai_cuc.py`, mỗi thức là một chuỗi tư thế mốc ngắn, tay lấy từ bảng `TAY_TC`; `Thuc.noi(thức trước)` lấy mốc cuối làm mốc đầu;
   - Bát cực quyền: `bat_cuc.py`, cùng cách với `thai_cuc.py`, tay lấy từ bảng `TAY_BC`; `mo` mở đầu gối ra ngoài cho mã bộ.
3. Bài lẻ: thêm vào `BAI` trong `xuat_app.py`; thức dưỡng sinh: thêm vào `THU_TU` của mô-đun, xuất lại cả thức ngay sau nó. Rồi chạy `python -I dung-hinh/xuat_app.py <mã>`.
4. Viết `data/moves/<mã>.json`, thêm vào `data/index.json`.
5. `node tools/pictures.mjs <mã>`, xem ảnh bằng mắt, rồi `npm run build` và `npm test`.

Hệ trục: x sang trái người tập, y lên, z ra trước mặt. Bài dưỡng sinh làm bên trái trước. Bàn tay nội suy theo cẳng tay trong tầm khớp (`CoTay` ở `theo_khop.py`), không theo hướng thế giới, để cẳng tay không xoắn. Dữ liệu neodojo trích từ video soi gương nên `doc()` lật lại.

## Thư viện và dữ liệu ngoài

- `vendor/three.min.js`: three.js 0.186.1, chỉ gồm phần ghi trong `tools/three-entry.js`. Tạo lại: `npm i --no-save three@0.186.1 esbuild` rồi `npx esbuild tools/three-entry.js --bundle --minify --format=esm --legal-comments=eof --outfile=vendor/three.min.js`.
- Dựng hình cần numpy, scipy, pillow và ba bộ dữ liệu, chỉ đường bằng biến môi trường: `MAKEHUMAN` (kho makehumancommunity/makehuman), `NEODOJO` (kho MiaoDX/neodojo), `ECORCHE` (kho Charleeh/ecorche, CC BY-SA 4.0; chỉ cần khi xuất người mẫu).
- Người mẫu: `python -I dung-hinh/xuat_app.py nguoi` (khoảng 1 phút). `giai_phau_nguon.py` đọc cơ, `giai_phau_khop.py` khớp hai cơ thể, `giai_phau.py` in thớ cơ, gân, độ nổi lên lưới MakeHuman có xương và ghi `muscles.png`. Vùng chậu là mảng nhẵn trung tính, giữ nguyên như vậy. Đầu trơn do `dau_tron` dựng: cắt ở đường hàm rồi thay bằng mặt cong có lưới riêng, còn cằm và gáy để thấy hướng quay đầu. Hai tệp này theo CC BY-SA 4.0, phải giữ dòng ghi nguồn ở `about.js` và README.
- `giai_phau_co.py` (chạy cùng lệnh `nguoi`) ghi thêm vào từng đỉnh: tâm xoay, số cơ, độ dày bụng cơ; và đường giữa của 116 cơ, chỗ bám qua khớp ở bảng `BAM`. `mem_khop` trong `giai_phau.py` trải rộng vùng chuyển quanh khớp, `nach` xử lý da nách.
- Khớp vai: `Rig.nhip_vai` tự nâng xương đòn, ngửa bả vai khi giơ tay; `vai` hay `nhun` trong từng bài chỉ là phần cộng thêm. `Rig.bot_xoan` giữ cẳng tay sấp ngửa trong khoảng 95 độ khi tay đủ thẳng, phần dư do vai xoay.
- Không dùng lại video gốc trong neodojo, chỉ dùng số liệu khớp.

## Nhật ký

- **2026-12-25:** khớp giữ được khối khi gập và xoắn, cơ phồng khi co, dẹt khi giãn; bả vai và xương đòn đi theo tay; cơ delta bám đúng giữa xương cánh tay; bỏ các chỗ cẳng tay xoắn quá tầm. Dựng lại mọi chuyển động và ảnh.
- **2026-12-25:** thêm mục võ thuật Bát cực quyền, 28 thức trong 18 đoạn; máy quay đi theo khi bước tới, bước lui (`travels`) và xoay êm hơn lúc chuyển thức.
- **2026-12-25:** thêm 54 bài mẫu cho toàn thân, thân trên, thân dưới và từng nhóm cơ; xem trước, tập ngay hoặc lưu về để sửa.
- **2026-12-25:** thêm phần tự soạn bài tập và trang tập có đếm giờ; ô tìm theo tên không cần gõ dấu; file sao lưu gồm cả bài tự soạn; sửa lỗi bộ lọc calisthenics còn dính khi chuyển sang phần dưỡng sinh.
- **2026-12-25:** đầu người mẫu thành đầu trơn, không mắt, mũi, miệng, tai, theo yêu cầu.
- **2026-12-25:** theo yêu cầu có ảnh mẫu, đổi sang một người mẫu giải phẫu xám cho cả app, cơ tác động tô cam đỏ; bỏ người mẫu mặc quần áo cùng `co.py`, `xuat.py`, `thu.py`. Ba bài dưỡng sinh dựng lại cho thức sau nối liền thức trước, Thái cực quyền làm đủ số lần lặp, thêm nút chạy liền cả bài.
- **2026-12-25:** đủ 24 thức Thái cực quyền; trang đầu chia bốn phần, lọc theo dụng cụ, nhóm cơ, mức; nhắc khi bài dồn lực vào chỗ đau ghi trong hồ sơ; lưu offline từng file theo mã nội dung; sửa lỗi hình nhảy về đầu khi đứng lại ở cuối bài.
- **2026-12-25:** 87 bài calisthenics, Bát đoạn cẩm và Ngũ cầm hí đủ bộ, phần Sức khoẻ. `xuat.py` giấu da dưới quần đùi và thêm cạp quần để không hở khi gập hông sâu.
- **2026-12-25:** bản đầu, khung app và 5 động tác.
