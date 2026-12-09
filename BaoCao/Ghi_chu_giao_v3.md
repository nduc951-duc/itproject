# Ghi chú giao bản v3

Số trang dưới đây theo bản Word đã cập nhật các trường mục lục và xuất PDF A4 (27 trang). Tệp gốc v2 có cùng SHA-256 trước và sau biên tập. So sánh theo từng ô cho kết quả trùng nội dung ở tất cả các bảng. Các mục tài liệu tham khảo giữ nguyên nội dung và số thứ tự.

| Việc | Vị trí | Kết quả |
|---|---|---|
| 1 | 3.3, tr. 16 và 4.3, tr. 21 (trước đây là 4.2) | report/06 ghi năm ngưỡng từ 0,40 đến 0,80. Hai mục thống nhất về số ngưỡng. Phần hạn chế nêu rõ ảnh hưởng của việc chỉ có 5 câu ngoài phạm vi. |
| 2 | 2.3, tr. 9; 2.6, tr. 12; 3.6, tr. 18–19 | Bổ sung [11] tại bộ tách E5, [12] tại Qwen qua Ollama. Mục 3.6 dẫn [3] cho hiệu chỉnh độ dài và cách chia, [4] cho nhật ký tra chính sách, [5] cho phép so sánh trên nguồn cũ và [6] cho phản hồi console. |
| 3 | Phụ lục nguồn cũ, tr. 25 | Thêm ba câu trước MC1, xác định nguồn và mục đích lưu lịch sử của MC1–MC6. |
| 4 | 3.4, tr. 17 | Sau caption Bảng 3.4 có câu giải thích cách đọc bảng. Phân biệt Q10 là ví dụ truy xuất với sáu câu của phép thử sinh. Các hàng chỉ minh họa dạng lỗi, không dùng để tính tỷ lệ. |
| 5 | 2.1, tr. 8 | Hình 2.1 có sáu bước, hai hàng, số mục 2.2–2.7, chiều chuyển từ chỉ mục xuống xếp hạng và nhãn dữ liệu bàn giao. Đoạn dưới hình hướng dẫn đọc theo số bước. |
| 6 | 2.5, tr. 12 | Hình 2.4 có công thức cộng hạng RRF, ví dụ số và lưu ý về kho hai đoạn. |
| 7 | 2.3, tr. 10 | Hình 2.2 tô tím phần giao [838, 975) trên cả hai thanh ở hàng chồng lấn, kèm chú giải “vùng lặp”. |
| 8 | 2.5, tr. 11 | Tách quy tắc chuẩn hóa, tách đơn vị tiếng Việt khỏi đoạn giải thích cách chấm BM25. |
| 9 | Chương 4, tr. 20–21; mục lục, tr. 3 | Mục 4.1 chứa kết luận chính và Bảng 4.1. Đối chiếu câu hỏi nghiên cứu ở 4.2, hạn chế ở 4.3, hướng phát triển ở 4.4. Bảng 4.2 tiếp tục là bảng đối chiếu, nên dẫn chiếu đến bảng giữ nguyên. |
| 10 | 2.5, tr. 12 | Dùng cách diễn đạt trung tính về cấu hình mặc định và giới hạn của phép đo. **[CẦN XÁC NHẬN]** Lý do ban đầu chọn hybrid làm mặc định. `rag_study/rag_answer.py` đặt `mode="hybrid"`, còn `scripts/hoi_dap.py` gọi hàm mà không truyền mode. Hai vị trí xác minh cách chương trình chạy. |
| 11 | Bìa, tr. 1 | Bìa mẫu ITProject_Report.docx dùng tiếng Anh cho trường, khoa, loại báo cáo và thông tin học phần. Giữ bìa bản v2. |

## Số liệu được diễn đạt lại

Không thêm phép đo hoặc kết quả thực nghiệm mới. Các giá trị xuất hiện trong lời sửa và ba hình được đối chiếu với khối JSON ở cuối `report/06-so-sanh-chunking-va-thiet-ke-danh-gia.md`.

- `thresholds` ghi 0,40 / 0,50 / 0,60 / 0,70 / 0,80. Có 5 câu ngoài phạm vi, nên một câu chiếm 1/5 nhóm.
- `chunks`, cấu hình fixed_window, 256 token với phần chồng lấn 0 hoặc 38. Hai cửa sổ đầu có biên ngoài [2, 975) và [976, 2003) ở mức 0; [2, 975) và [838, 1843) ở mức 38. Phần giao của hai biên ở mức 38 là [838, 975).
- `retrievers.*.predictions`, câu store-dev-09: BM25 10,144 / 3,714; cosine 0,596 / 0,557. RRF của đoạn đứng đầu ở cả hai danh sách là 1/61 + 1/61 ≈ 0,03279. Các điểm đã làm tròn như v2.
- `generation` ghi 18 lượt thuộc 6 câu hỏi. Q10 trong bảng lỗi xuất phát từ bản ghi xếp hạng, không thuộc sáu câu sinh.

Cập nhật trước khi nộp: tác giả xác nhận đã đối chiếu cả 18 phản hồi với chính sách và đồng ý với 18/18 kết quả chấm sơ bộ của trợ lý AI. Đây là đối chiếu sau lần chấm đầu. Việc duyệt nhãn căn cứ, chia tập và kiểm tra chính thức vẫn còn mở (RV-01, RV-07, RV-09). Mục 3.3 giải thích hòa điểm RRF ở Q10. Mục 3.5 và README ghi cách chọn đúng mô hình đã đo.

