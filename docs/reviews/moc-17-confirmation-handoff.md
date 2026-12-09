# Mốc 17 — Confirmation sau Reviewer vòng 1

## Phạm vi

Xác nhận hai finding MEDIUM từ `moc-17-review-round-1.md` đã được giải quyết trong Bài 11 và implementation plan; kiểm tra trạng thái/AC/RV sau sửa. Snapshot chỉ gồm các file trong `moc-17-confirmation-scope.json`.

## Checklist

1. LF/CRLF được hỗ trợ; lone CR và các separator U+000B/U+000C/U+001C–U+001E/U+0085/U+2028/U+2029 được từ chối trước parse; ca kiểm tra tương ứng đã thêm vào Task 2.
2. `source_char_length` và `block_char_length` đi vào map validator/projection; mọi segment endpoint được kiểm tra; có test source end vượt decoded extent.
3. Schema-v2 anchor chỉ nhận `decoded_text_codepoint_v1` sau checksum và exact decoded-slice validation.
4. Không còn literal escape artifacts; design-only/AC/RV claims nhất quán.

Read-only, không sửa file, không chạy tests, không duyệt nhãn hay benchmark. Xác minh HEAD và hash trước/sau, báo từng finding còn lại.
