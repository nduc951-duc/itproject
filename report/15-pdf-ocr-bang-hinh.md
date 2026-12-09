# Báo cáo 15 — Conversion PDF/OCR/bảng/hình cho RAG

**Ngày:** 17/11/2026  
**Mốc:** M23  
**Trạng thái:** tổng hợp phương pháp/protocol; chưa chạy parser hoặc OCR trên corpus đề tài

## Kết luận

Tách `Document` → `DocumentRevision` → page-level `Block` → derived `Chunk` và `Asset`; checksum/config/parser version/page/bbox phải giữ provenance xuyên pipeline. Dùng native text khi region đáng tin, OCR cho scan/region thiếu hoặc hỏng, layout-aware extraction cho thứ tự đọc/bảng/hình. Không cho rằng có text layer hay CER tốt là đã đủ cho RAG.

## Comparison đã công bố

| Nguồn/thí nghiệm | Phạm vi | Kết quả được báo | Giới hạn |
|---|---|---|---|
| Adhikari & Agarwal, 2024 | 10 PDF tools, 6 DocLayNet categories, chủ yếu born-digital/English; text + table detection | scientific: pypdfium F1 0.8525/BLEU-4 0.7089; patent: PyMuPDF F1 .973, pypdfium .969; TATR scientific table recall .9038 at bbox IoU .60 and .8850 at IoU .70; rule-based table tools use Jaccard threshold .75, while TATR uses bbox IoU; parser tốt nhất đổi theo category/metric | sample/model task khác; Nougat sample nhỏ, equation gold hạn chế |
| InduOCRBench, ACL Industry 2026 | OCR-first RAG trên 11 loại document khó | CER/WER/benchmark OCR mạnh không đảm bảo retrieval/generation tốt; lỗi layout/ngữ nghĩa vẫn làm downstream giảm theo từng loại tài liệu | không phải số đo tiếng Việt/corpus đề tài |

Paper 2024 dùng normalized Levenshtein threshold .7, table Jaccard .75 và bbox IoU .6/.7, cân bằng số văn bản theo category. Chỉ nên trích như published comparative evidence; không dùng làm project score hay quyết định parser ngay.

## Protocol đề xuất

1. Stratify page: native, multi-column, scan sạch, scan khó, table, figure/chart/mixed. 30 trang đầu (5/stratum) chỉ để tìm lỗi; mở rộng trước mọi tuyên bố.
2. Tạo gold human-reviewed text, reading order, cell grid, page/bbox và asset/caption links.
3. Split theo target generalization: mặc định document/document family hoặc template group; giữ mọi page, revision và synthetic variant với nguồn trong cùng group, không random page split. Cùng render/DPI/hardware; so native, OCR-first, layout/hybrid trên dev; khóa trước test. Within-document diagnostic nếu cần phải báo riêng, không coi là unseen-document generalization.
4. Đo CER/WER + layout/reading-order + table cell/value accuracy + bbox source mapping + failure/latency.
5. Chạy cùng queries/qrels qua retrieval/RAG để đo evidence recall, answer completeness/faithfulness, citation coverage; tách lỗi parser/retrieval/generation.
6. Audit Vietnamese diacritics, decimals/units, row alignment, captions, charts, multi-column, low quality, rotation; báo số từng stratum.

## Status và rủi ro

Chưa cài engine, tải model, gọi API hay chạy benchmark. Corpus hiện audit hình ảnh rất hạn chế (2 trang đã xem, không raster image embedded ở hai trang đó). Chưa có Vietnamese gold pages; license từng image/scan chưa audit đủ. AC-P01/P02/P03/P04 và AC-E01/E03 chưa đạt phần PDF/OCR. RV-08/RV-09/RV-10 vẫn mở; xem sổ rủi ro.

## Nguồn

- [PDF parser comparison, 2024](https://arxiv.org/abs/2410.09871) ([Table 5](https://arxiv.org/html/2410.09871v1))
- [InduOCRBench paper, ACL 2026](https://aclanthology.org/2026.acl-industry.60/)
- [Docling PDF/OCR guidance](https://github.com/docling-project/docling/blob/main/docling/.agents/skills/docling/references/cli.md)