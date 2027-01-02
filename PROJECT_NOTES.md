# Ghi chú dự án: Tập Đúng

Đọc file này trước khi sửa. Mỗi lần làm xong, cập nhật mục **Hiện trạng** và thêm một mục vào đầu **Nhật ký**.

- **Loại app:** PWA thuần HTML, CSS, JS (ES modules), không framework, không máy chủ. Chạy offline bằng service worker.
- **Đưa lên:** GitHub Pages, nhánh `main`, thư mục gốc. Đẩy lên `main` là cập nhật app của người dùng.
- **Lệnh:** `npm run build` (bắt buộc sau mọi lần sửa), `npm test`, `npm start`. Cần Node 22 trở lên.
- **Người dùng:** tập một mình, ở miền Bắc (nước uống tính theo bốn mùa). Cần thuyết minh chi tiết, người mẫu xám tượng có hai cách xem: lớp da nhẵn nổi khối, hoặc lớp cơ gồm các cơ nằm khít nhau, thấy rõ thớ, đầu có cơ mặt (kiểu liền khối, người dùng đã chọn ngày 2026-12-26, không dùng kiểu tách khối); đầu có ngũ quan dạng khối, không giống ai cụ thể; và hình tách từng bước. Dưỡng sinh và võ thuật mặc áo luyện công ở lớp da (người dùng đã duyệt mẫu); calisthenics và Animal Flow chưa cần quần áo.

## Hiện trạng

Đủ cả bốn phần của kế hoạch, thêm phần tự soạn bài tập (mục "Bài của tôi").

| Phần | Có | Chuyển động lấy từ đâu |
|---|---|---|
| Bát đoạn cẩm | 8 thức, nối liền | neodojo; đoạn vào thế 2 giây tự dựng |
| Ngũ cầm hí | 10 thức, nối liền | neodojo; đoạn vào thế 2 giây tự dựng, ghi rõ trong `basis` của từng bài |
| Thái cực quyền | 24 thức, nối liền, đủ số lần lặp | dựng tay theo bản thuyết minh từng nhịp, không phải số đo |
| Dịch cân kinh | 12 thức (mã `dck-…`), nối liền, mỗi bên làm một lần, số lần thật ghi ở `dose` | dựng tay theo bản của Tổng cục Thể thao Trung Quốc, đối chiếu dáng và nhịp với số liệu neodojo; chưa có người dạy khí công xem |
| Bát cực quyền | bài lão giá 28 thức, gộp thành 18 đoạn (mã `bc-…`), nối liền, kết thúc đúng hướng ban đầu | dựng tay theo bản thuyết minh bằng chữ; góc quay ở thức 19 đến 24 và 27 là tự chọn |
| Calisthenics | 147 bài: xà đơn 25, xà kép 8, rings 15, tạ tay 27, tay không 72 | dựng tay theo tài liệu kỹ thuật ghi trong `sources` |
| Animal Flow | 29 bài mã `af-…`, xếp từ dễ tới khó | dựng tay theo giáo trình cấp 1 (2023) và cấp 2 của Animal Flow; số lần tập và nhóm cơ là gợi ý của app, chưa có huấn luyện viên xem |
| Khởi động, giãn cơ | 11 động tác mã `kd-…`, 14 động tác mã `gc-…`; app tự ghép vào đầu và cuối buổi theo nhóm cơ, tắt được | dựng tay theo NHS, Mayo Clinic, ACE… ghi trong `sources`; số giây và cách chọn là của app, chưa có huấn luyện viên xem |
| Bài của tôi | tự soạn bài từ 273 động tác, chạy có đếm giờ, tiếng báo, tập tiếp khi lỡ thoát | |
| Bài mẫu | 146 bài. Theo phần thân: toàn thân 9, thân trên 5, thân dưới 5, Animal Flow 12, dưới 5 phút 7. Theo cách tập: bắt đầu nhẹ 5, ghép cặp 6, xoay vòng 7, đẩy và kéo 8, một dụng cụ 8, kỹ năng 10. Mỗi nhóm cơ 2 đến 5 | tự soạn theo các nguồn ghi cuối trang Bài mẫu (`SOURCES` trong `src/ui/samples.js`), chưa có huấn luyện viên duyệt |
| Lịch tập | lịch tuần gợi ý theo mục tiêu, nhật ký theo tháng, tiến bộ từng động tác | quy tắc xếp và tăng mức trong `src/core/{schedule,progress}.js`, dựa trên ACSM 2009 và 2026, chưa có huấn luyện viên duyệt |
| Lộ trình kỹ năng | 9 lộ trình, 3 đến 6 bậc, mốc qua bậc đọc từ nhật ký | thứ tự bậc theo nguồn ghi trong `data/skills.json`, mốc do app chọn, chưa có huấn luyện viên xem |
| Sức khoẻ | hồ sơ, BMI, calories, nước theo bốn mùa | công thức và nguồn trong `src/core/body.js` |
| Tính calo | 22 món, 130 thực phẩm, tính theo nhãn đồ đóng gói, tổng trong ngày | số liệu và nguồn từng dòng trong `data/foods.json`; cỡ phần, công thức món, tỉ lệ hao khi nấu là ước lượng của app, chưa có chuyên gia dinh dưỡng xem |

Có thể làm thêm: huấn luyện viên xem lại Thái cực quyền, Bát cực quyền, Dịch cân kinh, các bài mẫu và cách xếp lịch. Người dùng không cần xếp hạng và kết bạn.

## Bản đồ mã nguồn

| File | Việc |
|---|---|
| `src/main.js` | định tuyến theo `#mã-bài`, `#mã-bài/lien` (chạy liền cả bài), `#bai-tap`, `#bai-tap/moi`, `#bai-tap/<mã>` (soạn), `#bai-mau`, `#bai-mau/<mã>` (bài mẫu), `#tap/<mã>` (tập, nhận cả mã bài mẫu và `ca-bai-<mã mục>`), `#lich`, `#lich/xep`, `#nhat-ky`, `#nhat-ky/<mã buổi>`, `#tien-bo`, `#tien-bo/<mã động tác>`, `#calo`, `#calo/nhan`, `#suc-khoe`, `#nguon`; dòng báo ngắn; giữ một `Stage` dùng chung |
| `src/ui/{home,move,health,about}.js` | mỗi trang trả về `{ title, html, ready(root) }`; `ready` trả về `{ leave, refresh }` nếu cần |
| `src/ui/browser.js` | danh sách động tác có chia phần, bộ lọc, ô tìm; trang đầu và bảng chọn lúc soạn bài dùng chung |
| `src/ui/{workouts,compose,train}.js` | danh sách bài đã soạn; soạn và sửa (lưu ngay mỗi lần đổi); trang tập theo bài |
| `src/core/{workouts,session}.js` | dữ liệu bài tự soạn, trải thành từng hiệp; máy trạng thái chuẩn bị, tập, nghỉ, xong. Không đụng tới trang nên kiểm thử được bằng Node |
| `src/core/samples.js`, `src/ui/samples.js` | đọc bài mẫu, đổi sang dạng bài tự soạn, đếm hiệp theo nhóm cơ; trang danh sách và trang xem trước |
| `src/core/{cues,backup}.js` | tiếng bíp, rung, giữ sáng màn hình; file sao lưu gồm hồ sơ, bài tự soạn, nhật ký và lịch |
| `src/core/{journal,progress,schedule,dates}.js` | nhật ký; kỷ lục, số liệu biểu đồ và gợi ý buổi tới; lịch tuần và cách xếp; ngày tháng. Không đụng tới trang, kiểm thử ở `tests/plan.test.mjs` |
| `src/core/warmup.js`, `src/ui/wrap.js` | chọn động tác khởi động, giãn cơ theo nhóm cơ của bài (`wrapOf`) và trải cả buổi thành từng hiệp (`sessionSets`); phần "App tự ghép thêm" có nút bật tắt ở trang bài mẫu và trang soạn bài. Kiểm thử ở `tests/warmup.test.mjs` |
| `src/core/volume.js`, `src/ui/volume.js` | số hiệp mỗi nhóm cơ trong 7 ngày (`weekVolume`), nằm đầu trang Tiến bộ. Cơ chính tính một hiệp, cơ phụ nửa hiệp (Pelland 2024); mốc 10 hiệp theo ACSM 2026; khởi động và giãn cơ không tính |
| `src/core/cardio.js`, `src/ui/cardio.js` | số phút đi bộ, chạy, đạp xe người dùng tự ghi, nằm đầu trang Nhật ký; so với 150 phút một tuần của WHO, phút nặng tính gấp đôi |
| `src/core/skills.js`, `src/ui/skills.js` | lộ trình kỹ năng `#ky-nang`, `#ky-nang/<mã>`: tính bậc từ nhật ký (`skillState`), tạo bài tự soạn cho bậc đang tập. Đạt một bậc thì coi như qua mọi bậc trước nó |
| `src/core/reminder.js`, `src/ui/reminder.js` | nhắc giờ tập: file `.ics` (mỗi thứ một sự kiện lặp, UID cố định để mở lại thì thay) và đường dẫn mở sẵn trong Google Calendar. Giờ nhớ ở `prefs.remindAt`, `prefs.remindBefore` |
| `src/core/food.js`, `src/ui/food.js`, `css/food.css` | mục Tính calo: `#calo` chọn món hoặc thực phẩm, `#calo/nhan` chép số từ nhãn. Kiểm thử ở `tests/food.test.mjs` |
| `src/core/plans.js` | tra bài theo mã: bài tự soạn, bài mẫu, hoặc cả bài liền ở dạng bài tập (`ca-bai-…`) |
| `src/ui/{schedule,journal,record,progress}.js` | lịch tuần, xếp lịch và thẻ "Hôm nay"; nhật ký tháng; sửa một buổi (dùng chung với trang tập xong); tiến bộ |
| `src/ui/{chart,stepper,format}.js` | biểu đồ đường, ô sửa số đã làm, cách viết số hiệp và mức tạ |
| `src/stage/stage.js` | `Stage`: `mount`, `open(move, continues)` (nối cảnh, không nhảy máy quay khi chạy liền), `chained` và `onEnd`, `setStep`, `keep(lượt)` (vào thế giãn cơ của một bên rồi giữ), `setView`, `showBody(lớp, có tô cơ)`, `showMuscles`, `clear`; `shoot` chỉ để chụp ảnh. Người mẫu, cách cơ co giãn, tô nhóm cơ và cách đọc tệp chuyển động nằm ở kho `TienYuu/nguoi-mau-3d` (lớp `Figure`), gộp vào `vendor/three.min.js` |
| `src/stage/{props,trails}.js` | dụng cụ (xà, vòng, tạ, ghế…); mũi tên đường đi |
| `src/core/{data,catalog,prefs,speech}.js` | tải JSON, danh mục và lọc bài, nhớ lựa chọn, giọng đọc |
| `src/core/{profile,body}.js` | hồ sơ lưu trên máy; công thức BMI, calories, nước |
| `src/core/offline.js`, `sw.js` | cài app và lưu để dùng khi mất mạng: phần lõi lưu lúc cài, phần còn lại trang tải dần; mỗi file lưu kèm mã nội dung nên bản mới chỉ tải file đã đổi |
| `tools/build.mjs` | tạo `data/catalog.json` và `precache.js` |
| `tools/pictures.mjs` | chụp bìa, ảnh từng bước, ảnh nhìn gần, biểu tượng từ chính người mẫu 3D |
| `dung-hinh/` | mã Python dựng chuyển động, không được tải lên điện thoại |
| `dung-hinh/animal_flow.py` | 23 bài Animal Flow. Thế viết bằng vai, hướng từ hông lên vai và hướng ngực nhìn; chân tay trên không đặt bằng góc khớp (`co_chan`, `tay_khong`, `tay_nguc`). Bật các kênh `xoay_tron`, `goi_san`, `tay_thang` của `the_tap.py`: lật người không kẹt góc, gối không chạm sàn, tay chống tự thẳng |
| `dung-hinh/{khoi_dong,gian_co}.py` | 11 động tác khởi động, 14 động tác giãn cơ. Viết bằng các hàm của `animal_flow.py`, thêm `tay_o`, `tay_dat` (tay theo trục ngực hoặc theo chỗ có thật như tường, sàn), `giu_hong` (hông đứng yên khi lưng cong hay vặn) |
| `dung-hinh/tap_bu.py` | 9 bài bù cho nhóm cơ ít động tác: đùi trong, bắp chân, cẳng chân, lưng dưới. Bài dùng ghế có `bench` trong `props` để chân dưới luồn qua |
| `dung-hinh/{them_xa_vong,them_san,animal_flow_2}.py` | 26 bài thêm ngày 2027-01-02: 8 bài xà, rings, tạ; 12 bài tay không; 6 bài Animal Flow. Trồng chuối dựa tường: lưng quay về tường thì ngón tay và đầu hướng về tường, khuỷu chếch ra phía bụng |
| `dung-hinh/ky_nang.py` | 12 động tác khó: muscle-up, front lever, back lever, planche, cờ người, trồng chuối không dựa tường. `can` dời thân để trọng tâm nằm đúng dưới xà hoặc trên tay, `_hai_tay` cho hai tay nắm hai thanh khác nhau; kênh `treo_thang` trong `the_tap.py` giữ khuỷu thẳng ở mọi khung |
| `dung-hinh/can_bang.py` | bước sau khi dựng: dời thân êm để trọng tâm nằm trên chân trụ trước khi nhấc chân kia, hạ hông và nhấc gót khi chân với không tới, hạ bàn chân lơ lửng xuống sát sàn. Chạy cho cả bài liền và các bài trong `DUNG` của `xuat_app.py` |
| `dung-hinh/khuyu_vai.py` | bước sau nữa, chỉ cho bài liền: xoay khuỷu và bàn tay để vai không vặn quá tầm |
| `tests/motion.test.mjs` | soi cả 273 động tác bằng `checkMotion` của kho nguoi-mau-3d (quy chuẩn ở `QUY-CHUAN.md` kho đó): tầm khớp, thăng bằng, lún sàn, va chạm, tốc độ. `FINE` là các chỗ máy báo nhưng vẫn đúng, mỗi chỗ phải có lý do |
| `tests/technique.test.mjs` | soi 147 bài calisthenics, 29 bài Animal Flow, 25 động tác khởi động và giãn cơ theo quy chuẩn kỹ thuật (`chuan/ky-thuat.json`, `KY-THUAT.md` ở kho nguoi-mau-3d): cẳng tay thẳng đứng ở đáy bài đẩy, thân thẳng, độ sâu, cằm qua xà... Thêm bài mới thì thêm quy chuẩn ở kho đó trước, rồi gộp lại `vendor/three.min.js` |

## Dữ liệu một động tác

`data/index.json` xếp bài vào mục, chỉ dùng khi `npm run build` để tạo `data/catalog.json` cho trang đầu. `data/moves/<mã>.json`:

- Cả app dùng một người mẫu gồm ba tệp trong `data/people/`: `khung.glb` (chỉ có xương và số liệu cơ), lớp cơ `vo-co-nhe.bin` và lớp da `lop-da.bin` (nén gzip). `prefs.layer` vẫn ghi `'muscles'` cho lớp cơ; `VIEWS` trong `src/stage/stage.js` đổi sang kiểu xem `'shell'` của nguoi-mau-3d. Lớp da chỉ một màu xám tượng, không tô nhóm cơ. `layerFor(move)` trong `src/core/prefs.js` chọn lớp: người dùng bấm nút "Da" thì nhớ cho mọi bài, chưa bấm thì calisthenics mở lớp cơ, dưỡng sinh và võ mở lớp da. `props`: mảng `{ type, … }`, các loại ở `src/stage/props.js`.
- Quần áo `data/people/ao-luyen-cong.bin`, chép từ `model/` của kho nguoi-mau-3d. Chỉ bài không có `muscles` mới mặc (`hasClothes`, `isDressed` trong `src/core/prefs.js`), chỉ hiện ở lớp da, nút "Áo" nhớ lựa chọn. Cách may áo mới: `QUAN-AO.md` ở kho đó.
- Calisthenics và Animal Flow: `equipment` (mã trong `src/core/catalog.js`), `level` 1 đến 3, `muscles`. `avoid`: mã chỗ đau trong `src/core/profile.js`; chỉ ghi khi bài thật sự dồn lực vào chỗ đó, vì app sẽ hiện lời nhắc.
- `frame`: tâm nhìn `y`, chiều cao và rộng cần thấy (mét). `view`: góc máy quay (radian, 0 là trước mặt, dương là nhìn từ bên trái người tập).
- `travels`: true khi người mẫu bước tới, bước lui nhiều (Bát cực quyền), để máy quay đi theo cả chiều trước sau.
- `steps[]`: `time` [đầu, cuối] tính bằng giây trong chuyển động, `trails` là các khớp vẽ mũi tên, `still` là lúc chụp ảnh nếu khác cuối bước, `view` là góc máy riêng của bước. `cover`: `{ time, angle }` cho ảnh bìa.
- `muscles.main`, `muscles.support`: mã trong `data/muscles.json`. Mã nhóm trùng mã trong tệp người mẫu.
- `lead`: số giây vào thế ở đầu thức (Bát đoạn cẩm, Ngũ cầm hí). Khi lặp một thức, đoạn này chỉ chạy lần đầu.
- `data/index.json`: mục có `"chain": true` là một bài liền. `kind` là dòng nhỏ dưới tên mục, `count` thay cho số thức đếm được khi một đoạn gộp nhiều thức. **Khung đầu của mỗi thức phải trùng khung cuối thức trước**, thức cuối trùng thức đầu; `npm test` kiểm tra (dưới 0,5 độ, 2 mm).
- `basis`: nói thật hình lấy từ dữ liệu đo hay tự dựng. `sources`: tài liệu đã đối chiếu.

- Khởi động và giãn cơ: `use` là `'warm'` hoặc `'stretch'`. Động tác có `use` không tính vào nhóm cơ của bài khi chọn phần ghép. Ở giãn cơ, `muscles.main` là cơ được giãn. `hold`: mỗi bên một mục `{ side, from, loop: [đầu, cuối] }` (bài làm hai bên cùng lúc thì một mục, không có `side`): lúc tập theo bài, người mẫu chạy từ `from` vào thế rồi đưa qua đưa lại nhẹ trong `loop`. Lời của bên thứ hai lấy từ lời bên thứ nhất, đổi chữ trái và phải, nên trong ba bước đầu đừng dùng "phải" với nghĩa "cần".
- `props` loại `bench` là ghế có chân (`y` độ cao mặt ghế, `size` rộng và dài, `at`), loại `box` là khối đặc.
- `data/skills.json`: `goal` là số lần hoặc giây trong một hiệp, theo `plan.kind` của động tác, phải nằm trong `range` của nó (`npm test` kiểm tra).
- `props` loại `ladder` là thang gióng ở mặt phẳng `x`, thanh cách nhau 0,2875 m.
- `props` có thêm `wall` đứng bên cạnh (`x`) và `door` (khung cửa).
- `dose`: ngoài để đọc, `planOf` trong `tools/build.mjs` còn lấy số hiệp gợi ý từ câu này. Viết đúng mẫu "3 hiệp, mỗi hiệp 8 đến 15 lần mỗi chân. Nghỉ 1 phút." hoặc "3 lần, mỗi lần 20 đến 40 giây. Nghỉ 1 phút."

**Không đổi mã bài đã có**, vì bài người dùng tự soạn cũng trỏ tới mã đó. Tệp `data/motion/<mã>.bin`: xem đầu `src/motion.js` trong kho nguoi-mau-3d.

## Dữ liệu bài tự soạn

Lưu trong `localStorage`, khoá `tap-dung-bai-tap`: `[{ id, name, rounds, roundRest, last, items: [{ move, sets, kind, amount, rest }] }]`. `kind` là `reps` (calisthenics: lần, người tập tự bấm xong; dưỡng sinh: lượt của người mẫu, đủ lượt tự sang) hoặc `time` (giây). `rest` là giây nghỉ sau mỗi hiệp. Buổi đang dở ở khoá `tap-dung-dang-tap`, giữ 3 giờ. Đổi dạng dữ liệu thì `cleanWorkouts` phải đọc được dạng cũ.

## Dữ liệu thực phẩm

- `data/foods.json`: `foods[]` có `per100` là `[kcal, đạm, béo, bột đường]` cho 100 g phần ăn được, `portions` là cỡ phần tính sẵn (ước lượng), `also` là tên gọi khác để tìm. `from`: `VN <mã>` là Bảng thành phần thực phẩm Việt Nam 2007, `US <mã>` là USDA SR28, dùng khi bảng Việt Nam không có (cơm chín, thịt thăn, món đã nấu).
- `cooked`: phần khối lượng còn lại sau khi nấu, chỉ có ở thịt cá ghi số lúc sống. 0,75 cho thịt và 0,8 cho cá tôm, làm tròn từ tỉ lệ đạm sống và chín trong SR28.
- `dishes[]`: `parts` là `[mã thực phẩm, gam lúc chưa nấu]` cho một `portion`. Phở bò theo lượng chuyên gia Viện Dinh dưỡng nêu (350 đến 400 kcal), các món khác tự ước lượng.
- Nhãn: các dòng, đơn vị và mức tham chiếu theo Thông tư 30/2026/TT-BYT (hiệu lực 10/7/2026, thay Thông tư 29/2023). Thông tư không ghi hệ số kcal mỗi gam; app dùng 4, 4, 9 như bảng Việt Nam 2007 để soát số và để tính khi nhãn thiếu năng lượng.
- Lưu ở khoá `tap-dung-do-an`: `{ date, items, products }`. `items` là đồ đã ăn trong ngày `date`, sang ngày mới thì bỏ; `products` là nhãn đã lưu, có trong file sao lưu bản 5.

## Nhật ký và lịch

- Nhật ký ở khoá `tap-dung-nhat-ky`: `[{ id, date, workout, name, seconds, total, entries: [{ move, kind, sets: [{ amount, kg, spare? }] }] }]`. `spare` là số lần người tập thấy còn làm thêm được (0 đến 4, 4 là từ 4 trở lên), hỏi lúc nghỉ, chỉ có ở bài tính theo lần. Ghi lại sau từng hiệp, nên thoát giữa chừng vẫn còn; tập tiếp thì ghi vào đúng buổi đó (`entry` trong `Session`). `kg` null là không cầm tạ. `name` là tên bài lúc tập, để bài bị xoá vẫn đọc được.
- Đi bộ, chạy, đạp xe ở khoá `tap-dung-van-dong`: `[{ id, date, type, minutes, hard }]`. File sao lưu bản 4 có thêm phần này.
- Lịch ở khoá `tap-dung-lich`: `{ days, setup }`, `days` là bảy mảng mã bài từ thứ Hai, `setup` là lựa chọn lúc xếp gần nhất.
- `data/harder.json`: động tác khó hơn kế tiếp, cùng nhóm cơ, không vòng lại. `npm run build` chép vào danh mục thành `next`. Danh mục còn có `range` (khoảng số lần hoặc giây, đọc từ `dose`) và `loads` (động tác ghi được mức tạ: dụng cụ là tạ, hoặc câu `harder` có nhắc tới tạ).
- Gợi ý tăng: mọi hiệp đạt số cao nhất của `range` trong hai buổi liền ở cùng mức tạ. Có tạ thì tăng 2 đến 10%, không thì sang bài trong `next`. Động tác dồn lực vào chỗ đau trong hồ sơ thì không bao giờ gợi ý tăng. Hiệp cuối có `spare` thì: 0 là giữ nguyên, từ 3 trở lên thì tăng ngay không chờ buổi thứ hai, chưa đủ số lần thì cộng thêm nhiều hơn một.

## Khởi động và giãn cơ tự ghép

- Trang tập ghép `[khởi động, bài chính, giãn cơ]`. Hiệp ghép thêm có `part`; `Session.done`, `Session.total` và nhật ký bỏ qua các hiệp này, nên số hiệp và tiến bộ không đổi. Thời gian buổi tập thì có tính.
- Khởi động nhiều nhất 6 động tác, luôn mở đầu bằng nâng gối tại chỗ; bài đẩy chống tay xuống sàn thêm Lắc cổ tay quỳ. Giãn cơ nhiều nhất 5 động tác, mỗi bên một lần 15 đến 30 giây.
- Không ghép vào bài dưỡng sinh, võ thuật (không ghi nhóm cơ), và không ghép phần mà bài tự soạn đã có sẵn. Bỏ động tác có `avoid` trùng chỗ đau trong hồ sơ.
- Bật tắt bằng `prefs.warmup`, `prefs.stretch`, chung cho mọi bài. Đổi giữa lúc có buổi đang dở thì buổi đó không tập tiếp được, vì số hiệp đã khác.
- Lời trong app không hứa giãn cơ làm bớt đau hay hồi phục nhanh: nghiên cứu không cho thấy điều đó (Afonso 2021, ACE 2026).

## Dữ liệu bài mẫu

`data/samples.json`: `kinds[]` gồm `toan-than`, `than-tren`, `than-duoi`, `animal-flow`, `duoi-5-phut` (có `name`; bài dưới 5 phút ghi `"short": true` nên không ghép khởi động và giãn cơ, vì vậy phải mở đầu bằng động tác nhẹ; bài Animal Flow mức dễ còn hiện ở ô "Những ngày còn lại" khi xếp lịch, xem `gentleFlows`), rồi mỗi nhóm cơ một mục (mã lấy từ `data/muscles.json`, tên cũng lấy ở đó). Mỗi bài: `{ id, name, about, rounds?, roundRest?, items: [{ move, sets?, rest?, kind?, amount?, join? }] }`. `join: true` là tập xen kẽ từng hiệp với động tác ngay trên (ghép cặp, hoặc cụm ba), bài tự soạn cũng có; thứ tự hiệp tính ở `groupsOf` và `setsOf` trong `src/core/workouts.js`. Loại có `"way": true` nằm ở hàng "Cách tập"; điều kiện của từng loại kiểm ở `tests/workouts.test.mjs`. Số nào không ghi thì lấy số gợi ý của động tác, nên thường chỉ cần ghi `move`. Mã bài phải có dấu gạch ngang để không trùng mã bài tự soạn. Mức và thứ cần có (xà thấp, ghế chắc, tường) app tự suy từ động tác, đừng viết lại trong `about`.

Cách xếp: động tác nặng hoặc cần thăng bằng trước, nhẹ sau; bật nhảy, vung tạ để đầu; phần lớn 3 hiệp một động tác. `npm test` kiểm tra bài có đánh đúng nhóm cơ ghi trên tên không.

## Thêm một động tác

1. Tìm tài liệu chuẩn, chép yếu lĩnh và lỗi hay gặp.
2. Dựng chuyển động trong `dung-hinh/<tên>.py`, có hàm `build(rig)`. Bốn bài dưỡng sinh và Bát cực quyền dùng `THU_TU` và `ca_bai(rig)` để dựng cả bài theo thứ tự, thức sau lấy tư thế cuối của thức trước (`noi_tiep.py`):
   - có dữ liệu khớp: `theo_khop.py` (mẫu: `ho_vo_moi.py`), chỉ đặt thêm bàn tay, đầu, bàn chân theo mốc;
   - không có dữ liệu: `theo_moc.py` (mẫu: `the_tap.py` cho bài calisthenics, đã có sẵn cách đặt tay lên xà, vòng, tạ, sàn);
   - Thái cực quyền: `thai_cuc.py`, mỗi thức là một chuỗi tư thế mốc ngắn, tay lấy từ bảng `TAY_TC`; `Thuc.noi(thức trước)` lấy mốc cuối làm mốc đầu;
   - Bát cực quyền: `bat_cuc.py`, cùng cách với `thai_cuc.py`, tay lấy từ bảng `TAY_BC`; `mo` mở đầu gối ra ngoài cho mã bộ.
   - Dịch cân kinh: `dich_can_kinh.py`, mỗi thức là các thế mốc dựng bằng `the_tap.tap`; `dung` đặt chân, hông, ngực, `mot`/`ca_hai` đặt tay theo trục ngực, `cham` đặt tay tới một chỗ ngoài không gian, `lat` soi gương, `quay` xoay cả người. Cổ tay cho bằng một số (độ ngửa) thì không bị nghiêng; lòng bàn tay lật 180 độ phải có mốc ở giữa. Xuất cả bài mất hơn 2 phút vì giữ thăng bằng tính trên cả chuỗi;
3. Bài lẻ: thêm vào `BAI` trong `xuat_app.py`; thức dưỡng sinh: thêm vào `THU_TU` của mô-đun, xuất lại cả thức ngay sau nó. Rồi chạy `python -I dung-hinh/xuat_app.py <mã>`.
4. Viết `data/moves/<mã>.json`, thêm vào `data/index.json`.
5. `node tools/pictures.mjs <mã>`, xem ảnh bằng mắt, rồi `npm run build` và `npm test`.

Hệ trục: x sang trái người tập, y lên, z ra trước mặt. Bài dưỡng sinh làm bên trái trước. Bàn tay nội suy theo cẳng tay trong tầm khớp (`CoTay` ở `theo_khop.py`), không theo hướng thế giới, để cẳng tay không xoắn. Dữ liệu neodojo trích từ video soi gương nên `doc()` lật lại.

## Thư viện và dữ liệu ngoài

- `vendor/three.min.js`: three.js 0.186.1 (chỉ phần ghi trong `tools/three-entry.js`) và thư viện nguoi-mau-3d. Tạo lại: `npm i --no-save three@0.186.1 esbuild github:TienYuu/nguoi-mau-3d` rồi `npx esbuild tools/three-entry.js --bundle --minify --format=esm --legal-comments=eof --outfile=vendor/three.min.js`.
- Lấy người mẫu bản mới: chạy lệnh trên, chép `khung.glb`, `vo-co-nhe.bin`, `lop-da.bin`, `ao-luyen-cong.bin` trong `node_modules/nguoi-mau-3d/model/` vào `data/people/` (phải cùng một bản), khung xương có đổi thì xuất lại mọi chuyển động, chụp lại ảnh, `npm run build`.
- Dựng chuyển động cần numpy, scipy và các kho đặt cạnh nhau hoặc chỉ đường bằng biến môi trường: `NGUOI_MAU` (kho nguoi-mau-3d, có `nguoi.py`, `tu_the.py`), `MAKEHUMAN` (kho makehumancommunity/makehuman), `NEODOJO` (kho MiaoDX/neodojo).
- Vùng chậu nhẵn trung tính: giữ nguyên như vậy. Đầu có ngũ quan nằm trong `lop-da.bin`, người dùng đã duyệt. Người mẫu theo CC BY-SA 4.0, phải giữ dòng ghi nguồn ở `about.js` và README, có cả Blender Studio và Booca (lớp da từ bản 3.16).
- Khớp vai: `Rig.nhip_vai` tự nâng xương đòn, ngửa bả vai khi giơ tay; `vai` hay `nhun` trong từng bài chỉ là phần cộng thêm. `Rig.bot_xoan` giữ cẳng tay sấp ngửa trong tầm khi tay đủ thẳng, phần dư do vai xoay. `Rig.tim_khuyu` tự chọn hướng khuỷu, `Rig.ham_co_tay` giữ cổ tay trong tầm. Người mẫu đọc `khung.json` của kho nguoi-mau-3d, không cần dữ liệu giải phẫu.
- Số đo người mẫu: hông cao 0,888 m, chân 0,8155, tay 0,524, hông tới vai 0,505, khớp gốc `root` ở giữa hai khớp háng. Các bài calisthenics viết từ trước theo số đo người mẫu đời đầu, `so_do.py` đổi sang lúc dựng; bài viết mới thì đặt `that=1` và dùng thẳng số đo này. `thang` duỗi hết khuỷu ở thế phải thẳng tay, `dung` giữ cẳng tay thẳng đứng ở thế thấp nhất.
- `chan_dung.py` chỉnh hông để cổ chân, háng, gối ở trong tầm khi đứng tấn. Tầm khớp chuẩn và cách đo: `do_goc.py`, `thu_khop.py` trong kho nguoi-mau-3d.
- `can_bang.py` đo cổ chân giống `ankle.flex` của quy chuẩn. Chân gốc không duỗi hết thì chừa gối gập khoảng 22 độ (`CHUA`), nếu không gối bật thẳng rồi gập lại trong một khung. Sửa tệp này xong nên so gia tốc góc gối với bản trước khi giữ thăng bằng.
- Tư thế riêng của tay ở một nhịp Thái cực quyền: `Thuc.tay(t, bên, tên)`.
- Tên xương cho `trails` và ảnh nhìn gần: đốt sống là `L5`…`L1`, `T12`…`T1`, `C7`…`C1`; giữa thân dùng `T12`, gáy dùng `C7`.
- Không dùng lại video gốc trong neodojo, chỉ dùng số liệu khớp.

## Nhật ký

- **2027-01-02:** thêm mục Tính calo ở thanh dưới: món và thực phẩm hằng ngày, đồ đóng gói theo nhãn kiểu Việt Nam, tổng trong ngày so với mức ở mục Sức khoẻ. File sao lưu lên bản 5. Mới thử trên màn hình điện thoại giả lập.
- **2027-01-02:** thêm 68 bài mẫu, 6 loại mới theo cách tập (bắt đầu nhẹ, ghép cặp, xoay vòng, đẩy và kéo, một dụng cụ, kỹ năng). Thêm cách tập ghép cặp cho bài mẫu và bài tự soạn. Sửa 3 bài cũ: Thân dưới tay không thêm gập hông, hai bài Đùi sau thêm động tác gập gối (cầu mông bước gót). Mới thử trên màn hình điện thoại giả lập, chưa có huấn luyện viên xem.
- **2027-01-02:** thêm 20 bài calisthenics và 6 bài Animal Flow (mã mới ở `dung-hinh/them_xa_vong.py`, `them_san.py`, `animal_flow_2.py`), 4 bài mẫu, 2 lộ trình kỹ năng (chống đẩy một tay, chống đẩy trồng chuối). Sửa bài Trồng chuối dựa tường: trước đây ngón tay quay ngược, nay hướng về tường, và gót không còn lún vào tường. Quy chuẩn kỹ thuật bản 7 ở kho nguoi-mau-3d 3.17.0. Chuyển động dựng theo mô tả bằng chữ, chưa có huấn luyện viên xem. Người dùng nói các bài dưỡng sinh đã đủ, không thêm nữa.
- **2027-01-02:** người mẫu 3.16.1: dáng người và khuôn mặt mới (người dùng đã chọn mẫu), lớp cơ và áo luyện công may lại theo dáng mới. Khung xương và chuyển động giữ nguyên. Chụp lại ảnh cả 247 động tác và biểu tượng. Da nằm sâu trong áo không vẽ nữa nên tay gập hết cỡ không lòi mảng da (Bịt tai cúi mình). Cập nhật dòng ghi nguồn. Tốc độ trên điện thoại thật chưa đo.
- **2026-12-29:** thêm Dịch cân kinh 12 thức (mục Dưỡng sinh, mã `dck-…`), nối liền gần 5 phút, có thu thế. Chỉ làm một lần mỗi bên trong hình, riêng Tam bàn lạc địa và Đả cung đủ ba mức sâu. Máy soi khớp, thăng bằng, va chạm không báo lỗi. Chưa có người dạy khí công xem.
- **2026-12-29:** thêm 12 động tác khó (muscle-up trên xà và rings, front lever hai bậc, back lever hai bậc, planche ba bậc, cờ người hai bậc, trồng chuối không dựa tường) và trang Lộ trình kỹ năng. Thế giữ vài giây: mức thấp nhất của một hiệp hạ từ 5 xuống 2 giây, chỉnh từng giây, buổi tới tăng 2 giây. Quy chuẩn kỹ thuật bản 6 ở kho nguoi-mau-3d 3.15.0. Mới thử trên màn hình điện thoại giả lập, chưa có huấn luyện viên xem.
- **2026-12-29:** hỏi số lần còn dư sau mỗi hiệp và dùng cho gợi ý buổi tới; 5 bài mẫu dưới 5 phút; ghi phút đi bộ, chạy, đạp xe; nhắc giờ tập qua ứng dụng lịch. File lịch mới kiểm bằng thư viện đọc `.ics`, chưa mở trên điện thoại thật.
- **2026-12-29:** thêm 9 động tác bù nhóm cơ còn ít (plank Copenhagen hai mức, nhón gót khi ngồi, nảy cổ chân, nhấc mũi chân, đứng một chân, nâng chân và nâng ngực khi nằm sấp, squat tôm), nhóm cơ mới `cang_chan` (Cẳng chân), 5 bài mẫu, và bảng số hiệp mỗi nhóm cơ trong 7 ngày ở trang Tiến bộ; `#bai-mau/<mã nhóm cơ>` mở thẳng loại đó. Quy chuẩn kỹ thuật bản 5 ở kho nguoi-mau-3d 3.14.0. Mới thử trên màn hình điện thoại giả lập, chưa có huấn luyện viên xem.
- **2026-12-27:** thêm 11 động tác khởi động và 14 động tác giãn cơ có hình 3D, tự ghép vào đầu và cuối buổi theo nhóm cơ. Giãn cơ thì người mẫu vào thế rồi giữ, từng bên một. Quy chuẩn kỹ thuật bản 4 ở kho nguoi-mau-3d 3.13.0. Mới thử trên màn hình điện thoại giả lập, chưa có huấn luyện viên xem.
- **2026-12-27:** thêm 24 động tác: 17 calisthenics (treo chữ L, ba bài xà kép, nâng tạ ra trước, 12 bài tay không) và 7 Animal Flow (gấu đi ngang, gấu lớn, báo rình, vượn bật tới, xoay chạm nhanh, bước xuyên chân, đá trước). Thêm loại bài mẫu Animal Flow 9 bài, xen được vào ngày nghỉ của lịch tuần. Quy chuẩn kỹ thuật bản 3 ở kho nguoi-mau-3d 3.12.0. Thanh ngang thấp hơn 0,4 m trong `props` hiện là "chỗ móc gót chân" chứ không phải "xà thấp". Chưa có huấn luyện viên xem.
- **2026-12-27:** thêm mục Lịch tập: lịch tuần, nhật ký tự ghi từng hiệp, tiến bộ từng động tác; bài hôm nay ở trang đầu; tập cả bài dưỡng sinh có ghi nhật ký. File sao lưu lên bản 3, vẫn mở được bản cũ. Mới thử trên màn hình điện thoại giả lập.
- **2026-12-26:** người mẫu 3.11.1. Lớp da vẽ lại, nổi khối theo đúng ranh giới cơ của lớp cơ mới. Áo luyện công may gọn hơn (thân, tay áo, ống quần), hết vệt viền lạc sang quần. Chụp lại ảnh 60 thức mặc áo và biểu tượng app.
- **2026-12-26:** người mẫu 3.10.0, lớp cơ mới liền khối thay lớp cơ cũ, vai dời ra đúng chỗ. Phần người mẫu phải tải giảm từ 15 xuống 9 MB. Xuất lại 165 chuyển động cho khung vai mới, chỉnh 20 bài bị lệch (độ rộng tay, cẳng tay, cổ chân, chỗ dồn trọng tâm), chụp lại mọi ảnh. Tốc độ trên điện thoại thật chưa đo.
- **2026-12-26:** người mẫu 3.7.0. Thêm áo luyện công cho dưỡng sinh và võ thuật, nút "Áo", chụp lại ảnh 60 thức. Thêm mục Animal Flow 16 bài và bài mẫu "Animal Flow nhập môn", kèm quy chuẩn kỹ thuật ở kho nguoi-mau-3d. Hàng nút lọc dụng cụ chỉ hiện loại có trong mục. Sửa `xuat_app.py` ghi nhầm khớp xoay gần trọn vòng thành khớp đứng yên (tràn số). Tốc độ vải trên điện thoại thật chưa đo.
- **2026-12-26:** soi kỹ thuật cả 89 bài calisthenics và lập quy chuẩn kỹ thuật ở kho nguoi-mau-3d 3.4.0. Dựng lại các bài sai: cẳng tay vuông góc với mặt đất ở đáy các bài chống đẩy, dip, đẩy vai; burpee có một lần chống đẩy thật (thêm hai bước); sâu đo ra tới tấm ván thẳng; squat sang bên duỗi thẳng chân kia; tay thẳng khi vung tạ, kéo qua đầu, kéo tạ trong tấm ván, co gối xoay; cằm qua xà ở kéo lệch; nhón gót cao hơn; gập hông một chân bớt gập gối. Bàn tay tì sàn được ngửa tới 90 độ. Sửa lời các bài đẩy, dời xà của Kéo người dưới xà thấp vào đúng tay. Thêm `tests/technique.test.mjs`, chụp lại ảnh. Chưa có huấn luyện viên xem.
- **2026-12-26:** người mẫu 3.3.1: thêm lớp da xám tượng, đầu và bàn tay mới, thêm 80 cơ sâu, bả vai trượt theo tay. Nút "Da" ở trang động tác và trang tập để đổi giữa da và cơ, app nhớ lựa chọn. Dựng lại 149 chuyển động, chụp lại mọi ảnh. Sửa tay lấn vào bụng ở Nắm tay trợn mắt và Chèo tạ một tay, vai đưa ra sau quá tầm ở Hai tay vịn chân.
- **2026-12-26:** đưa quy chuẩn chuyển động và người mẫu 3.0.0 (tỉ lệ đầu và thân mới) vào app. Máy soi 149 động tác, 82 bài có lỗi; đã sửa hết, phần còn báo là chỗ tì lên ghế, tường hoặc tay chạm người, ghi trong `FINE`. Bài dưỡng sinh và võ dồn trọng tâm sang chân trụ rồi mới nhấc chân, vai và cổ chân trong tầm; chống đẩy, burpee, lunge, hạ chậm và vài bài tạ, vòng, xà dựng lại chỗ sai. Thêm `tests/motion.test.mjs`. Dựng lại mọi chuyển động và ảnh. Phần dời trọng tâm do máy tính theo quy tắc, chưa có huấn luyện viên xem.
- **2026-12-26:** người mẫu mới có khung xương đúng tỉ lệ người thật (đủ 24 đốt sống, xương sườn, bàn tay, bàn chân) và tầm khớp có giới hạn. Đo góc khớp cả 149 động tác rồi sửa: cổ tay, cổ chân, háng quá tầm ở các bài dưỡng sinh và võ; tay chưa thẳng ở thế treo, chống đẩy; dựng lại sâu đo, burpee, leo núi, plank, thế con quạ, lăn vòng, duỗi tay vòng. Dựng lại mọi chuyển động và ảnh.
- **2026-12-25:** người mẫu mới: 167 cơ và tấm gân, mỗi cái là một khối 3D riêng tự co giãn, thay cho cơ in trên mặt da. Mã người mẫu chuyển sang kho riêng nguoi-mau-3d. Chụp lại mọi ảnh.
- **2026-12-25:** khớp giữ được khối khi gập và xoắn, cơ phồng khi co, dẹt khi giãn; bả vai và xương đòn đi theo tay; cơ delta bám đúng giữa xương cánh tay; bỏ các chỗ cẳng tay xoắn quá tầm. Dựng lại mọi chuyển động và ảnh.
- **2026-12-25:** thêm mục võ thuật Bát cực quyền, 28 thức trong 18 đoạn; máy quay đi theo khi bước tới, bước lui (`travels`) và xoay êm hơn lúc chuyển thức.
- **2026-12-25:** thêm 54 bài mẫu cho toàn thân, thân trên, thân dưới và từng nhóm cơ; xem trước, tập ngay hoặc lưu về để sửa.
- **2026-12-25:** thêm phần tự soạn bài tập và trang tập có đếm giờ; ô tìm theo tên không cần gõ dấu; file sao lưu gồm cả bài tự soạn; sửa lỗi bộ lọc calisthenics còn dính khi chuyển sang phần dưỡng sinh.
- **2026-12-25:** đầu người mẫu thành đầu trơn, không mắt, mũi, miệng, tai, theo yêu cầu.
- **2026-12-25:** theo yêu cầu có ảnh mẫu, đổi sang một người mẫu giải phẫu xám cho cả app, cơ tác động tô cam đỏ; bỏ người mẫu mặc quần áo cùng `co.py`, `xuat.py`, `thu.py`. Ba bài dưỡng sinh dựng lại cho thức sau nối liền thức trước, Thái cực quyền làm đủ số lần lặp, thêm nút chạy liền cả bài.
- **2026-12-25:** đủ 24 thức Thái cực quyền; trang đầu chia bốn phần, lọc theo dụng cụ, nhóm cơ, mức; nhắc khi bài dồn lực vào chỗ đau ghi trong hồ sơ; lưu offline từng file theo mã nội dung; sửa lỗi hình nhảy về đầu khi đứng lại ở cuối bài.
- **2026-12-25:** 87 bài calisthenics, Bát đoạn cẩm và Ngũ cầm hí đủ bộ, phần Sức khoẻ. `xuat.py` giấu da dưới quần đùi và thêm cạp quần để không hở khi gập hông sâu.
- **2026-12-25:** bản đầu, khung app và 5 động tác.
