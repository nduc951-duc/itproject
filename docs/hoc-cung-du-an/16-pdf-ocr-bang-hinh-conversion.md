# Bài 16 — Conversion tài liệu PDF, OCR, bảng và hình cho RAG

**Cập nhật:** 17/11/2026 — tổng hợp nghiên cứu và protocol; chưa chạy parser/OCR benchmark trên corpus dự án.

## Mục tiêu

PDF là định dạng trình bày trang, không phải lúc nào cũng chứa luồng chữ theo thứ tự đọc. Muốn RAG tìm được bằng chứng trong tài liệu nhiều cột, scan, bảng/hình, phải biến trang thành cấu trúc có thể truy vấn mà vẫn truy vết được về trang và vùng nguồn. “OCR đúng nhiều ký tự” chưa đủ chứng minh RAG trả lời đúng.

## 1. Document model trước khi chọn parser

Dùng bốn lớp để không trộn file gốc với text trích xuất hay chunks:

- **Document**: thực thể logic, ví dụ tên tài liệu, tác giả/tổ chức, ngày, loại nguồn, license/attribution.
- **DocumentRevision**: một snapshot byte cụ thể của nguồn; `source_uri`, `sha256`, MIME, kích thước, thời điểm lấy, parser/config/version, access/rights; nội dung trích xuất thuộc revision này.
- **Block**: vùng có cấu trúc trên một trang: heading, paragraph, list item, table, figure, caption, formula, header/footer, OCR text… Mỗi block giữ `page_number`, `bbox` trong hệ tọa độ đã định nghĩa (origin, đơn vị), reading-order index, text/table/asset ref, confidence và source mapping.
- **Chunk**: đơn vị index/retrieval được dựng từ một hoặc nhiều block; lưu document revision, chunker/version, ranges/refs về block nguồn, text được index, metadata filter và tokenization/index config. Chunk là derived artifact, không thay nguồn.

Tài liệu mẫu schema v1 hiện có trong Bài 11: đây là lớp khái niệm bổ sung cho PDF/media; không xem schema v1 hiện tại là đã hỗ trợ page/bbox OCR evidence. Mọi transform (deskew/crop/rotate/resize) cần có transform map để bbox/crop quay về trang gốc; nếu chưa map được, không trích dẫn tọa độ giả.

### Metadata tối thiểu gợi ý

```text
DocumentRevision: document_id, revision_id, source_sha256, license, source_url
Block: block_id, revision_id, page, bbox, bbox_origin, reading_order, block_type,
       text, asset_id, parent_heading_id, confidence, extraction_method, parser_version
Asset: asset_id, revision_id, page, original_bbox, crop_sha256, mime, rights, caption_ref
Chunk: chunk_id, revision_id, block_refs/source_ranges, text, strategy_version,
       retrieval_fields, indexed_at, tokenizer/model_revision
```

Checksum của PDF byte gốc không đủ để tái tạo text nếu parser/config/model đổi; lưu config, software version, page render settings, output hash và asset/crop hashes riêng.

## 2. Nhận diện PDF: native text, scan hay mixed

Không bật OCR đại trà ngay. Với mỗi trang đo/ghi: số ký tự native, tỷ lệ ký tự thay thế/garbled, font/encoding anomalies, số raster regions, layout block coverage và so thử text với render. Phân loại sơ bộ:

| Loại | Dấu hiệu | Luồng xử lý |
|---|---|---|
| Born-digital | text layer chọn/copy có nghĩa, vị trí glyph đủ | native text extraction + layout/order + table detection khi cần; OCR chỉ khi vùng nghi thiếu |
| Image-only scan | không có/ít text layer có nghĩa, trang là ảnh | render theo DPI/color đã khóa → deskew/denoise nếu được ghi → OCR/layout → map bbox ngược ảnh trang |
| Mixed / broken layer | một số vùng text native, vùng khác ảnh/vector outlines/garbled | phân loại theo vùng; giữ text layer tốt, OCR đúng vùng thiếu; dedupe hai nguồn theo polygon/overlap và provenance |
| Complex layout | nhiều cột, bảng dày, footnote, công thức | layout-aware parser; kiểm tra reading order; region OCR/table/formula riêng nếu cần |

Lưu ý: chọn native text vì nhanh là hợp lý với born-digital; OCR scan ở full-page; OCR cả mixed page có thể làm trùng/misalign chữ native. Thực tế, detector “có text layer” không đồng nghĩa layer đầy đủ/đúng. Cần kiểm tra render ngẫu nhiên theo strata.

## 3. Pipeline conversion từng trang

1. **Ingest & rights:** lưu nguồn bất biến, checksum, license/source attribution; kiểm tra password, page count, page boxes, rotation.
2. **Render/audit:** giữ ảnh trang hoặc crop cần thiết với render config và hash. Không tự rasterize một PDF native rồi gọi là scan tự nhiên; synthetic scan chỉ là augmentation.
3. **Region/layout detection:** nhận dạng text line, heading, paragraph, list, table, figure, caption, formula, header/footer; sắp reading order. Lưu layout model revision và bbox.
4. **Text acquisition:** native text cho region tin cậy; OCR khi region không có text layer hoặc garbled; chạy OCR theo region/page với engine/language/config đã khóa. Giữ raw OCR, normalized text và confidence riêng.
5. **Table reconstruction:** phát hiện table, row/column/cell boundaries, headers, merged cells; lưu cell grid có tọa độ. Render thêm markdown cho retrieval nhưng vẫn giữ cell structure/source. Không nối số liệu theo thứ tự OCR phẳng nếu quan hệ hàng/cột bị mất.
6. **Image/figure:** lưu image/crop asset gắn `revision_id/page/bbox/hash`; trích caption gần figure, OCR text nằm trong hình, hoặc tạo mô tả/caption dẫn xuất có model/version/confidence riêng. Có thể lập visual index riêng nếu cần; text-only encoder chỉ tìm được thông tin thị giác đã chuyển thành text.
7. **Normalization & validation:** khôi phục reading order, nối từ bị ngắt dòng theo ngôn ngữ, giữ dấu tiếng Việt, dấu thập phân/âm/dấu mũ; loại header/footer chỉ theo quy tắc đã log. Không xóa nội dung pháp lý/đơn vị/số liệu tùy tiện.
8. **Block/Chunk creation:** tạo block bảo toàn loại/heading/parent; chunk riêng bảng hoặc hàng nhóm liên quan, figure và caption; không trộn body với header/footer hoặc hai cột khác luồng. Mỗi chunk map về block/source ranges/bbox.
9. **Quality gate:** trang lỗi/low-confidence/table mismatch chuyển review queue; không silently ghi output partial như hoàn tất. Lưu status per document/page, warnings và completion marker.

## 4. Tổ chức bảng và hình thành bằng chứng

### Bảng

Bảng cần giữ title/caption, header hierarchy, row labels, units/footnotes, cell values và vị trí. Có hai cách lập representation đồng thời:

- **Structured cells** cho truy vấn so sánh/hỏi số liệu: mỗi cell có row/column header path và page/bbox.
- **Text view** cho text search: ví dụ `Bảng 2 — Doanh thu (đơn vị tỷ đồng) | 2024: ... | 2025: ...` hoặc từng row có header lặp.

Chunk nguyên bảng nếu nhỏ và liên kết ngữ nghĩa cao; bảng lớn chia theo nhóm hàng nhưng mỗi chunk phải lặp schema/header/units để cell không mất nghĩa. Gold evidence cho câu hỏi bảng nên gắn tới cell/row ranges, không chỉ toàn trang. Cần audit sign, decimal separators tiếng Việt, merged cells, row labels và footnotes.

### Hình, biểu đồ, sơ đồ

Giữ ảnh gốc/crop + caption + OCR labels + mô tả sinh (nếu có) thành các asset/block khác loại. Với chart, cần giữ title, legend, axes/units, series-label và value/source; OCR caption một mình có thể bỏ quan hệ thị giác. Mô tả tự sinh là annotation dẫn xuất, không được ghi như text nguyên văn. Nếu figure cần hiểu quan hệ không thể mô tả tin cậy bằng text, lưu reference tới visual asset và cân nhắc multimodal retrieval/model; nếu hệ thống chưa hỗ trợ, ghi hạn chế và đừng tạo claim từ figure.

Hình có license riêng có thể khác license tài liệu. Audit hình/media theo source rights trước ingest/đưa vào corpus chia sẻ; crop không làm biến mất yêu cầu attribution/license.

## 5. Chunking phụ thuộc cấu trúc sau extraction

Chunking đến sau parsing/layout vì parser quyết định ranh giới block, reading order và provenance. Chunker không sửa được OCR sai cột hay table cell lệch. Các quy tắc an toàn:

- không trộn body hai cột theo thứ tự sai; block index theo reading order kiểm tra được;
- heading/parent metadata gắn theo hierarchy đã quan sát, không tự suy mọi heading cùng cấp;
- bảng giữ header/units trong mọi child chunk; liên kết cell IDs về table block;
- figure caption và description nối được tới asset bbox/page;
- không normalize bỏ dấu, dấu âm, dấu thập phân, superscript/footnote quan trọng;
- chunk overlap không làm cùng source evidence được đếm lặp; overlap/reference metric dùng union ranges.

## 6. Đánh giá conversion: nhiều tầng và số liệu

### Các phép đo tầng parser/OCR

| Tầng | Chỉ số | Vì sao cần |
|---|---|---|
| Text | CER/WER, normalized edit similarity, precision/recall token/character | đo lỗi ký tự/từ; chuẩn hóa phải giữ lỗi dấu/số cần bắt |
| Layout/order | block type precision/recall/F1; reading-order pair accuracy hoặc inversion rate | OCR đúng text nhưng đảo cột vẫn làm retrieval hỏng |
| Table | cell detection/structure F1, row/column alignment, exact cell/value accuracy; TEDS nếu schema phù hợp | token overlap không phát hiện số rơi sai hàng/cột |
| Visual provenance | page/bbox IoU hoặc overlap; asset/caption linkage precision | citation phải chỉ về đúng vùng hình/trang |
| Downstream | evidence recall, answer correctness/completeness/faithfulness/citation coverage | mục tiêu là RAG hữu ích, không phải text giống nguồn một cách máy móc |
| Ops | pages/min, p50/p95 per page, memory/GPU, failure/partial rate | chọn parser phù hợp tài nguyên và retry/recovery |

Không dùng một metric thay mọi tầng. CER/WER là lỗi nội dung chuỗi; reading order/table structure có thể tệ dù CER tốt. Downstream retrieval QA là metric end-to-end nhưng không cho biết parser stage nào sai; giữ các phép đo trung gian và audit errors.

### Số liệu đã công bố (tham khảo, không phải kết quả repo)

- Adhikari & Agarwal so 10 parser trên DocLayNet, 6 loại tài liệu born-digital, phần lớn tiếng Anh. Họ dùng normalized Levenshtein similarity threshold 0.7 cho text match; table detection dùng Jaccard 0.75 và bbox IoU 0.6/0.7, với số tài liệu cân bằng giữa loại. Scientific subset: pypdfium F1 0.8525/BLEU-4 0.7089; Patent: PyMuPDF F1 0.973, pypdfium F1 0.969. TATR table recall trên Scientific là 0.9038 ở bbox IoU 0.60, nhưng 0.8850 ở IoU 0.70; không gộp hai ngưỡng thành một con số. Study dùng table Jaccard threshold 0.75 cho rule-based tools, còn TATR được đánh giá bằng bbox IoU (0.60/0.70). Kết luận của authors: parser winner thay đổi theo document type/metric, và khác biệt lớn có thể nằm ở structure/layout thay vì từng từ. Giới hạn: corpus mostly English born-digital; Nougat comparison sample nhỏ; equation ground truth hạn chế.
- ACL Industry 2026 InduOCRBench bao phủ 11 kiểu scan khó. Authors báo OCR benchmark tốt/CER-WER thấp không đảm bảo RAG tốt; lỗi cấu trúc/ngữ nghĩa làm retrieval và generation giảm, khác nhau theo document category. Abstract không cung cấp một số điểm duy nhất để chuyển sang corpus tiếng Việt của đề tài.

Điểm so sánh trên đây không thể chọn sẵn parser cho đề tài: nguồn, tiếng Việt, scans, parser version và query mix khác. Không lấy số của paper làm score project.

## 7. Protocol pilot tại repo (chưa chạy)

- **Gold page sample đầu:** ít nhất 30 trang, chia 6 strata (native clean, multi-column, scan sạch, scan khó/low quality, table, figure/chart/mixed); 5 trang mỗi nhóm chỉ là error discovery sample, không đủ kết luận đại diện. Trước benchmark cần mở rộng theo corpus/domain và chọn ngẫu nhiên trong mỗi stratum.
- Hai người kiểm tra transcription/layout/table/asset mapping trên subset overlap; giữ corrected text/cells/bboxes làm gold phiên bản hóa. Phân biệt source annotation với derived caption/OCR.
- Cùng trang render, DPI, crop, hardware và parser versions/configs; so native parser baseline, OCR-first, layout-aware/hybrid region OCR. Không dùng ảnh rasterized tổng hợp thay toàn bộ scan tự nhiên.
- Chốt target generalization trước khi chia: mặc định là tài liệu/tác phẩm mới. Group theo document family hoặc source template khi template lặp; mọi trang kề, revision của cùng một tác phẩm và synthetic raster/blur/crop variants ở cùng group. Chia group-level dev/test, không random page-level; test chỉ mở sau khi khóa parser/config.
- Nếu mục tiêu là đánh giá các trang khác nhau trong một tài liệu đã biết, ghi riêng là within-document diagnostic; không dùng kết quả đó để tuyên bố generalization sang tài liệu mới.
- Chấm CER/WER, reading-order, block/layout F1, table cell/value accuracy, bbox/source mapping, latency/failure; tiếp theo chạy cùng query/qrels qua retrieval/RAG và đo evidence/answer/citation metrics.
- Audit errors theo dấu tiếng Việt, số/đơn vị, multi-column, formula, chart label, table merged cells, page rotation, low-contrast/stamp/watermark; report count per stratum.
- Không benchmark ngay: RV-08/RV-09/RV-10 còn mở; source/license/gold pages và Vietnamese translated/summarized docs chưa được duyệt. Sample hiện 2 page source audit, zero embedded raster images trên đúng hai trang đó; không generalize.

## 8. Quyết định thiết kế tạm thời

Một pipeline rõ để hiện thực sau khi gates được duyệt: PDF inspection → classify each page/region → native text where reliable + OCR only where needed → layout reading order → table/caption/image assets with page/bbox provenance → structured Block → structure-aware Chunk → text index and optional visual index. Không chốt Docling/PyMuPDF/OCR engine/model trước pilot tiếng Việt và quyền sử dụng.

## Tự kiểm tra

1. Có text layer đồng nghĩa PDF được parse xong chưa? Chưa; có thể sai encoding, thiếu region, đảo layout hoặc bỏ figure/table.
2. CER thấp có nghĩa câu hỏi trả lời bằng RAG đúng chưa? Không; reading order và cấu trúc table có thể sai.
3. Hình có caption thì OCR/caption đã đủ chưa? Không nếu câu hỏi cần legend, axes, relation hoặc data trong hình.
4. Chunker có tự sửa table row bị lệch không? Không; cần sửa extraction/structure trước.
5. Có thể đếm mốc 2 trang audit thành benchmark OCR không? Không; chỉ là audit subset ban đầu.

## Nguồn

- Adhikari & Agarwal, [A Comparative Study of PDF Parsing Tools Across Diverse Document Categories](https://arxiv.org/abs/2410.09871).
- Sun et al., [When Good OCR Is Not Enough: Benchmarking OCR Robustness for RAG, ACL Industry 2026](https://aclanthology.org/2026.acl-industry.60/).
- [Docling PDF conversion and OCR guidance](https://github.com/docling-project/docling/blob/main/docling/.agents/skills/docling/references/cli.md) (vendor docs; current guidance/spec, not independent benchmark).
- [DocLayNet dataset and paper](https://arxiv.org/abs/2206.01062).

## Trạng thái mốc

Đã tổng hợp conversion design và parser evaluation protocol; chưa cài parser/OCR, không benchmark và chưa có Vietnamese page gold. AC-P01/P02/P03/P04, AC-E01/E03 chưa đạt nghiệm thu PDF/OCR. RV-08/RV-09/RV-10 chặn claims; UI không sửa.