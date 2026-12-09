# Handoff review — mốc 10: audit nguồn Basic Vietnamese

- Phạm vi: kiểm tra/license-audit ở cấp file/trang, hai rasterized sample ở 300 DPI, text-layer draft, provenance, report/attribution/progress/risk updates. Không cài dependency vào repo, không chạy OCR, không benchmark.
- Nguồn: MSU Open Books, *Basic Vietnamese* của Tung Hoang. License page nêu CC BY-NC 4.0 “except where otherwise noted”; Image Credits liệt kê ảnh bìa/third-party; PDF có media attribution khác. Bìa và trang/media chưa audit bị loại khỏi repo.
- File PDF gốc (chỉ ở thư mục temp, không đóng gói trong repo): 6,622,946 bytes; PDF 1.7; 354 trang; SHA-256 `749aba2c7f6d8d583de68a9966aa80ba7eaa072ee7c24253e40f2f10b83963ed`.
- Chọn physical PDF pages 76/119, printed pages 66/109. PyMuPDF 2.1 báo 0 raster images và lần lượt 3/1 vector drawings; pages đã render và xem bằng mắt. PNG 300 DPI là rasterization sạch, không phải ảnh scan thật. Candidate text được xuất cùng trang, chưa được người duyệt, không gọi là gold.
- Artifact: `data/pilot/raw/msu-basic-vietnamese/` (manifest, PNG, text drafts, README, attribution); `report/02-audit-nguon-mau-basic-vietnamese.md`; Bài 07; reading matrix; TIEN_DO; RUI_RO; pilot README/ATTRIBUTION.
- Reviewer xác minh: checksums tất cả files; consistency page numbers/printed page/hash/tool/version; source URLs/license and exceptions; selected pages actually not containing raster photos; no overclaim for text layer/gold or scan quality; AC-P01..P07 remain unchecked; RV-08 partial reduction/open; no OCR/benchmark claimed.
- Không có OCR test hay CER/WER, chưa human verify text, chưa audit các media/trang còn lại; RV-01/02/03/05/07/08 tiếp tục mở. AC-P05 chưa đạt.
- Đóng băng repo sau khi tạo `moc-10-review-scope.json`.
