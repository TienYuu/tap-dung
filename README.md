# Tập Đúng

App hướng dẫn động tác dưỡng sinh, võ thuật, calisthenics và Animal Flow bằng người mẫu giải phẫu 3D, thấy rõ từng thớ cơ. Cài thẳng từ trình duyệt lên điện thoại Android (PWA), chạy được khi mất mạng, không cần máy chủ.

- Xoay được góc nhìn, xem chậm, soi gương, lặp lại từng bước
- Mỗi bước có thuyết minh, nhịp thở, ánh mắt và nút đọc thành tiếng
- Bài calisthenics và Animal Flow tô màu nhóm cơ ngay trên người
- Bốn bài dưỡng sinh và bài Bát cực quyền nối liền: thức sau bắt đầu đúng tư thế cuối của thức trước, có nút chạy liền cả bài
- 273 bài: Bát đoạn cẩm (8 thức), Ngũ cầm hí (10 thức), Thái cực quyền giản hoá (24 thức), Dịch cân kinh (12 thức), Bát cực quyền lão giá (28 thức, gộp thành 18 đoạn), calisthenics với xà, rings, tạ tay và tay không (147 bài), Animal Flow (29 bài), khởi động (11 động tác) và giãn cơ (14 động tác) tự ghép vào đầu và cuối buổi
- Lọc bài calisthenics theo dụng cụ, nhóm cơ và mức khó
- Bài dưỡng sinh và võ thuật mặc áo luyện công, vải lay động theo người, tắt mở bằng nút Áo
- 146 bài mẫu cho toàn thân, thân trên, thân dưới, Animal Flow, buổi dưới 5 phút và từng nhóm trong 17 nhóm cơ, hoặc theo cách tập (bắt đầu nhẹ, ghép cặp, xoay vòng, đẩy và kéo, một dụng cụ, kỹ năng). Tập ngay hoặc lưu về để sửa
- Tự soạn bài tập: chọn động tác, đặt số hiệp, số lần hoặc giây, thời gian nghỉ, số vòng. Khi tập, app đếm giờ, báo bằng tiếng và tự sang động tác kế
- Nhật ký tập tự ghi từng hiệp: số lần, số giây, mức tạ thật sự làm được, xem lại theo tháng
- Sau mỗi hiệp, chấm còn làm được mấy lần nữa để app gợi ý buổi tới sát sức hơn
- Ghi số phút đi bộ, chạy, đạp xe và so với mức WHO khuyên
- Nhắc giờ tập bằng ứng dụng lịch của điện thoại
- Số hiệp mỗi nhóm cơ trong 7 ngày, chỉ ra nhóm cơ chưa tập
- Tiến bộ từng động tác: biểu đồ, kỷ lục, gợi ý khi nào tăng số lần, tăng tạ hoặc sang bài khó hơn
- Lộ trình 7 kỹ năng khó (squat một chân, trồng chuối, muscle-up, front lever, back lever, planche, cờ người): app xem nhật ký để biết đang ở bậc nào
- Lịch tập tuần xếp theo mục tiêu, dụng cụ và chỗ đau, mở app là thấy bài hôm nay
- Tính calo nhanh: 22 món ăn sửa được từng nguyên liệu, 130 thực phẩm hằng ngày, và đồ đóng gói theo nhãn dinh dưỡng kiểu Việt Nam (Thông tư 30/2026/TT-BYT). Cộng dồn trong ngày, so với mức nên ăn
- Hồ sơ thể trạng, BMI, calories, lượng nước theo bốn mùa. Dữ liệu chỉ nằm trên máy người dùng

## Cài lên điện thoại

Mở trang bằng Chrome, chờ dòng "Đã lưu xong", rồi bấm **Cài lên điện thoại**.

## Sửa app

```
npm run build   # bắt buộc sau mỗi lần sửa: cập nhật danh mục bài và danh sách file offline
npm test        # kiểm tra nội dung, ảnh và chuyển động khớp nhau
npm start       # mở thử ở http://localhost:8000
```

Cần Node.js 22 trở lên. Bản đồ file và cách thêm động tác: [PROJECT_NOTES.md](PROJECT_NOTES.md).

## Nguồn

| Phần | Nguồn | Giấy phép |
|---|---|---|
| Lớp da (thân, đầu, bàn chân), đã chỉnh sửa | [Human Base Meshes](https://www.blender.org/download/demo-files/) của Blender Studio (CC0), qua bản đã gắn khớp trong Booca All Sports, © Booca, Inc. ([booca.org](https://booca.org)) | CC BY 4.0 |
| Bàn tay | [MakeHuman](http://www.makehumancommunity.org) | CC0 |
| Chuyển động Bát đoạn cẩm, Ngũ cầm hí; số liệu đối chiếu cho Dịch cân kinh | [neodojo](https://github.com/MiaoDX/neodojo) | MIT |
| Khối cơ và gân trên người mẫu (`data/people/khung.glb`, lớp cơ `vo-co-nhe.bin`, lớp da `lop-da.bin`, dựng ở kho [nguoi-mau-3d](https://github.com/TienYuu/nguoi-mau-3d)), đã đặt vào bộ xương và chỉnh sửa | [Écorché](https://github.com/Charleeh/ecorche). Based on BodyParts3D, © The Database Center for Life Science, CC BY 4.0, and Z-Anatomy by Gauthier Kervyn, CC BY-SA 4.0 | CC BY-SA 4.0 |
| Thuyết minh động tác | Ghi ở cuối mỗi bài | |
| Số liệu thực phẩm | Bảng thành phần thực phẩm Việt Nam 2007 (Viện Dinh dưỡng, NXB Y học); USDA National Nutrient Database SR28 | Trích số liệu có ghi nguồn; SR28 thuộc phạm vi công cộng |
| Hiển thị 3D | [three.js](https://threejs.org) | MIT |
| Phông chữ | [Be Vietnam Pro](https://github.com/bettergui/BeVietnamPro) | OFL |
