# Mốc 16 — Reviewer

**Verdict: PASS WITH OPEN ITEMS.** Review chỉ áp dụng cho thiết kế M16 và các hợp đồng được liệt kê trong scope manifest; không phải nghiệm thu implementation hay benchmark.

- HEAD: `41befe172e618d9aa1be68d8d530905a05e07c96`.
- 11/11 SHA-256 khớp trước và sau review; không có scope mismatch.
- Không có finding lỗi mới. Reviewer xác nhận mô tả Block-local offset, decoded-source offset, raw-byte checksum và trạng thái design-only khớp code/tiến độ.
- Mục còn mở: RV-03 cần schema/adapter và integration evidence (AC-C01, AC-P02); RV-05 cần khóa separator/partial-overlap và metric version (AC-M03).
- Khi chốt schema, ghi rõ separator `\n\n` do chunker sinh, CRLF→LF, half-open boundaries quanh cú pháp bị bỏ, và xử lý ranges lặp/chồng lấn. Đây là checklist cho bước schema, không phải lỗi implementation đã xảy ra.
- RV-01/RV-02/RV-07/RV-08/RV-09/RV-10 vẫn theo trạng thái trong sổ rủi ro.

Handoff: [moc-16-handoff.md](moc-16-handoff.md). Snapshot: [moc-16-review-scope.json](moc-16-review-scope.json).
