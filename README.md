# Tập Đúng

App hướng dẫn động tác dưỡng sinh và calisthenics bằng người mẫu 3D. Cài thẳng từ trình duyệt lên điện thoại Android (PWA), chạy được khi mất mạng, không cần máy chủ.

- Xoay được góc nhìn, xem chậm, soi gương, lặp lại từng bước
- Mỗi bước có thuyết minh, nhịp thở, ánh mắt và nút đọc thành tiếng
- Bài calisthenics tô màu nhóm cơ ngay trên người
- 131 bài: Bát đoạn cẩm (8 thức), Ngũ cầm hí (10 thức), Thái cực quyền giản hoá (24 thức), calisthenics với xà, rings, tạ tay và tay không (89 bài)
- Lọc bài calisthenics theo dụng cụ, nhóm cơ và mức khó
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
| Người mẫu, quần áo, tóc | [MakeHuman](http://www.makehumancommunity.org) | CC0 |
| Chuyển động Bát đoạn cẩm, Ngũ cầm hí | [neodojo](https://github.com/MiaoDX/neodojo) | MIT |
| Bản đồ nhóm cơ (`data/people/muscles.png`) | Z-Anatomy, BodyParts3D, qua [ecorche-body](https://github.com/AygunAlpKagan/ecorche-body), đã chuyển sang da của người mẫu này | CC BY-SA 4.0 |
| Thuyết minh động tác | Ghi ở cuối mỗi bài | |
| Hiển thị 3D | [three.js](https://threejs.org) | MIT |
| Phông chữ | [Be Vietnam Pro](https://github.com/bettergui/BeVietnamPro) | OFL |
