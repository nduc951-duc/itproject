# Sổ rủi ro và việc cần báo lại

Cập nhật 15/11/2026 — mốc 06.
Yêu cầu người dùng: về sau nếu chưa giải quyết rủi ro thì phải báo lại.

## Khi nào báo?

- Cuối mỗi mốc: cập nhật bằng chứng và báo các rủi ro còn mở ảnh hưởng bước tiếp/nghiệm thu.
- Trước benchmark chính thức, dùng điểm trong báo cáo, mở test hoặc batch API có phí: rà toàn bộ điều kiện phụ thuộc, nhãn/protocol/ngân sách.
- Nếu lỗi tái xuất: mở lại trạng thái và ghi ví dụ, không tiếp tục tuyên bố đã đóng.
- Chưa kiểm tra thì ghi chưa xác nhận. Báo ngắn và dẫn file này; không cần lặp toàn bộ lịch sử.

## Trạng thái hiện tại

| ID | Nội dung | Trạng thái | Bằng chứng / điều còn thiếu |
| --- | --- | --- | --- |
| RV-01 | Draft/corpus nhỏ | CÒN MỞ — P1 | 40/40 draft; 10 bản trích. Cần duyệt, kiểm tra câu ngoài phạm vi và tính đại diện trước kết luận |
| RV-02 | Checkpoint/nhận diện mã | ĐÃ GIẢM, CHƯA ĐÓNG HẾT | Có 10cd570 và e4bb513; run v2 có code snapshot/hash, Git/environment, full archive và isolated replay. Còn clean setup, completion/recovery; run v1 giữ giới hạn lịch sử |
| RV-03 | Chunk chưa nối runner | CÒN MỞ — P1 trước so chunking | BM25 vẫn dùng paragraph gốc. Cần adapter và integration test source ranges |
| RV-04 | benchmark_ready gây hiểu sai | ĐÃ SỬA LỖI KỸ THUẬT | Tách gates; fixture 0 answerable không tự ready. Protocol/data acceptance vẫn chưa đạt và phải báo trước benchmark |
| RV-05 | Strict range/separator/metric proxy | CÒN MỞ — P2 | Thiếu newline giữa các phần vẫn không phủ đủ quote. Cần khóa policy trước đổi chunker/phép chấm |
| RV-06 | Định dạng ngày duyệt | ĐÃ SỬA | Chỉ YYYY-MM-DD và ngày lịch hợp lệ; compact/week/impossible date bị chặn. Mở lại nếu import mới bỏ validator |
| RV-07 | Lý thuyết chưa đủ sâu | CÒN MỞ — P1 học thuật | RAG/DPR mới abstract; cần nguồn gốc, nguyên lý và ưu nhược điểm trước so thành phần |

RV-04 đã sửa cờ không có nghĩa benchmark được duyệt.

## Rủi ro vận hành tiếp tục theo dõi

- Run nhiều file chưa có completion marker/transaction. Nếu gián đoạn, không coi partial directory là kết quả hợp lệ.
- Chưa nghiệm thu clean setup/Python tối thiểu 3.11; mới xác nhận 3.14.5.
- Model/OCR/API chưa được đo chi phí; trước chạy lớn phải dự toán/cache.
- group_id không phát hiện hết câu gần trùng về nghĩa; cần duyệt dữ liệu.
- Corpus chưa có PDF/OCR/bảng/hình; không suy kết quả lên các nhóm đó.

## Đóng rủi ro

Ghi ID, thay đổi, fail trước/pass sau, artifact/version, AC, giới hạn và ngày. Giữ review gốc là ảnh chụp lịch sử; trạng thái hiện tại ở file này và TIEN_DO.md.