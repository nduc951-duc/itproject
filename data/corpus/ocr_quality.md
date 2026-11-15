# Kiểm tra chất lượng OCR tiếng Việt

OCR chuyển ảnh scan thành văn bản có thể tìm kiếm. Chất lượng nhận dạng phụ thuộc độ phân giải, độ nghiêng trang, font chữ và chất lượng bản scan. Với tiếng Việt, cần kiểm tra dấu thanh, dấu phụ và lỗi tách từ.

## Metadata cần lưu

Một quy trình kiểm tra tối thiểu cần lưu lại tên file nguồn, số trang, công cụ OCR và ngôn ngữ nhận dạng. Người đánh giá nên lấy mẫu các trang để tính CER bằng cách so ký tự nhận dạng với bản chép chuẩn.

## Ví dụ bảng kết quả

| Lần chạy | Ký tự đúng | Tổng ký tự |
| --- | ---: | ---: |
| A | 940 | 1000 |
| B | 970 | 1000 |