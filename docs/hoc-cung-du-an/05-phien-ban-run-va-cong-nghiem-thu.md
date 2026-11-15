# Bài 05 — Phiên bản run và cổng nghiệm thu

## Vì sao checkpoint?

Hash dữ liệu giống nhau không chứng minh code giống nhau. Đã có checkpoint nền 10cd570 và checkpoint sửa lỗi e4bb513, đều là commit local.

Run v2 lưu git_commit/git_dirty, code_sha256 và hash từng file, source snapshot trong code/, installed_versions, CPU/máy, seed/cache state và metric version.

Code fingerprint dùng Python trong rag_study/scripts và pyproject, chuẩn hóa LF để tránh khác biệt checkout. Không chuẩn hóa hash corpus: nguồn vẫn tính trên byte chính xác. Không đọc .env/cấu hình cá nhân vào snapshot.

Nếu code dirty, HEAD không đủ đại diện mã đang dùng; phải nhìn snapshot/hash.

## Gate chưa phải nghiệm thu nghiên cứu

Tất cả review metadata hợp lệ chưa chứng minh corpus đủ mẫu hay metric phù hợp.

Run v2 tách:
- data_integrity_passed: validator cấu trúc/hash/quote đạt.
- review_gate_passed: mọi câu đang chấm có metadata approved.
- retrieval_samples_present: có answerable để tính recall.
- protocol_passed: hiện false vì chưa có nghiệm thu protocol tự động.
- acceptance_status: draft_preview hoặc not_assessed.

benchmark_ready giữ để đọc tương thích nhưng hiện luôn false. Console chưa tự cấp chứng nhận khoa học; không chỉ đổi false thành true khi muốn báo cáo.

Tập chỉ có unanswerable có thể chạy chẩn đoán nhưng không tự trở thành benchmark retrieval chính.

## Ngày review

Chỉ nhận YYYY-MM-DD và ngày tồn tại:
- 2026-11-15: hợp định dạng.
- 20261115 hoặc 2026-W46-7: bị chặn.
- 2026-02-30: bị chặn.

Validator kiểm tra dữ liệu khai báo, không xác minh ai thực sự đã đọc/duyệt.

## Đã kiểm tra

83 tests đạt. Run dev mới từ e4bb513 có Git dirty=false tại lúc chạy. Replay Python isolated mode nạp mã trong snapshot thay live working tree: cùng bốn metric và cùng code fingerprint.

Full artifact ở report/experiments/bm25-dev-preview-02. Run cũ không bị sửa ngược để thêm metadata không tồn tại lúc chạy.

Sửa gate/provenance không làm retrieval tốt hơn và không thay việc duyệt nhãn.

## Tự kiểm tra hiểu bài

1. Cùng dữ liệu nhưng khác code có thể khác điểm không?
2. Vì sao HEAD không đủ khi code dirty?
3. Data gate và review gate đạt đã đủ nghiệm thu RAG chưa?
4. Vì sao không tự nâng 40 draft thành approved?
5. Rủi ro còn mở phải xem ở đâu và báo lúc nào?

Đọc docs/RUI_RO.md và docs/TIEU_CHI_NGHIEM_THU.md.