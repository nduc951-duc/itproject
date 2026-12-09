# Handoff Reviewer — Mốc 16

## Phạm vi review

Review tính đúng và tính nhất quán của thiết kế source-range cho chunk retrieval trong snapshot được khóa tại `moc-16-review-scope.json`. Chỉ review tài liệu M16, progress/risk update và các hợp đồng code/criteria được liệt kê trong manifest. Không sửa file, không mở rộng sang thay đổi tồn đọng khác trong working tree.

## Câu hỏi cần trả lời

1. Các mô tả offset/checksum có khớp `models.py`, `ingest.py`, `chunking.py`, `retrieval.py` không?
2. Source-map + nhiều ranges có tránh false coverage nhưng vẫn giữ gold anchors gốc không? Thiếu trường hợp biên nào hiển nhiên?
3. Bài 10, report M16, TIEN_DO và RUI_RO có nhất quán trạng thái và giới hạn không?
4. Có tuyên bố nào vượt quá bằng chứng, hoặc AC/RV nào bị ghi sai trạng thái không?

## Ràng buộc reviewer

Read-only. Nêu finding theo mức độ, vị trí, bằng chứng, AC/RV liên quan và hướng khắc phục. Không duyệt nhãn thay người và không kết luận benchmark. Snapshot: HEAD và SHA-256 trong manifest; repo đóng băng đến khi review kết thúc.
