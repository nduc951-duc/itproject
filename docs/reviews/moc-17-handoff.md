# Handoff Reviewer — Mốc 17

## Phạm vi

Review schema source map và implementation plan trong snapshot `moc-17-review-scope.json`. Kiểm tra ví dụ offset, quy tắc mapping/union, compatibility paragraph baseline, thứ tự task/interfaces/tests và tính nhất quán với code/AC/RV. Không review unrelated worktree changes.

## Câu hỏi

1. Coordinate `decoded_text_codepoint_v1`, UTF-8-SIG/BOM, CRLF→LF và ví dụ range có chính xác không?
2. Segment mapping cho heading/trim/code/table/list và synthetic Chunk `\n\n` có định nghĩa đủ để code không phải tự quyết định?
3. Metric strict multi-range union có tránh false coverage và ghi đúng giới hạn về anchors có source gaps không?
4. Plan task order/signatures tương thích hiện trạng; test names/assertions có bắt được failure modes chính không?
5. Progress/risk/AC status có chính xác, không nâng design thành implementation/benchmark không?

## Ràng buộc

Read-only; không viết file, không chạy tests, không duyệt labels hay benchmark. Báo verdict và từng finding với mức độ, file/vị trí, evidence, AC/RV và cách sửa. Xác minh HEAD/hash trước/sau từ scope; đóng băng repo trong review.
