# Bài 07 — Chuyển đổi PDF, OCR, bảng và hình

## Mục tiêu bài học

Mốc này học cách biến tài liệu thành các khối nội dung có thể truy xuất mà vẫn lần ngược được về trang/vùng gốc. Chuyển đổi không phải bước “đọc file” trung tính: lỗi thứ tự đọc, OCR, cấu trúc bảng hoặc liên kết caption có thể làm retrieval không tìm thấy bằng chứng, dù thuật toán tìm kiếm tốt.

**Phạm vi Bài 07 (M09):** lý thuyết, thiết kế schema và giao thức thí nghiệm. Ở M10, nguồn Basic Vietnamese được audit cục bộ và hai trang được rasterize làm pilot; xem [báo cáo audit 02](../../report/02-audit-nguon-mau-basic-vietnamese.md). Chưa có converter tích hợp vào app, chưa có text gold được người kiểm tra, chưa chạy OCR hay đo CER/WER/benchmark. Quy mô 20–30 trang là mục tiêu AC-P05, không phải kết quả đo.

## 1. Nhìn tài liệu theo loại nội dung

PDF lưu cách vẽ chữ và hình lên trang; thường không lưu cấu trúc ý nghĩa như “đây là tiêu đề”, “đây là cột 2”, hay “đây là ô thuộc hàng nào”. Vì thế cần phân loại nội dung theo trang/vùng trước khi chọn cách chuyển đổi:

| Loại đầu vào | Dấu hiệu | Luồng khởi đầu | Lỗi cần soi |
| --- | --- | --- | --- |
| PDF born-digital | Có glyph/chữ chọn được | Trích text, word/block và tọa độ; giữ thứ tự đọc riêng | Mã hóa font, đọc sai cột, header/footer lẫn nội dung |
| PDF scan | Trang chủ yếu là ảnh, ít/không có text layer | Render trang → tiền xử lý có ghi cấu hình → OCR tiếng Việt | Mất dấu, nhầm ký tự, nghiêng, độ phân giải thấp |
| PDF mixed | Có trang/vùng text và vùng ảnh | Phân luồng theo trang/vùng; ghép nội dung có provenance | Trùng chữ khi OCR toàn trang, thứ tự ghép sai |
| DOCX | Có paragraph, heading, bảng và ảnh có cấu trúc | Đọc cấu trúc OOXML qua parser; không flatten ngay | Style không chuẩn, bảng lồng, textbox/SmartArt không hỗ trợ |

Không nên phân loại cả tài liệu bằng một nhãn duy nhất nếu từng trang khác nhau. Có thể ghi `page_mode = native_text | image_only | mixed | unknown`, kèm lý do và công cụ đã dùng. “Không trích được text” chỉ là tín hiệu cần kiểm tra; không tự động chứng minh trang là scan.

## 2. Luồng chuyển đổi và điểm mất mát

```text
tệp gốc + checksum + quyền sử dụng
  → kiểm tra định dạng / số trang / khả năng trích text
  → phân loại trang và vùng
  → parser chữ hoặc render + OCR
  → khôi phục thứ tự đọc / bảng / caption / liên kết hình
  → chuẩn hóa thành DocumentBlock có provenance
  → kiểm tra đầu ra với trang gốc và bộ chuẩn
```

Nên giữ riêng `raw_extraction` và bản chuẩn hóa. Chuẩn hóa Unicode NFC có thể giúp so khớp dấu tiếng Việt nhưng không được xóa bản gốc. Mọi bước sửa OCR phải ghi lại cách sửa; nếu tự động sửa theo từ điển, giữ cả raw text và corrected text để tránh biến phỏng đoán thành dữ kiện.

### PDF có text

PyMuPDF trả text, block, word và bounding box. Thứ tự nội bộ trong PDF có thể khác thứ tự đọc. Ở API hiện hành, chế độ `sort` của `blocks` sắp block theo vị trí; với output `text` và `words`, tài liệu ghi hành vi đã thay đổi từ v1.24.11 để gần với natural reading sequence hơn. Vì hành vi phụ thuộc kiểu output và phiên bản, thí nghiệm phải ghi rõ cả hai. Dù vậy, `sort=True` vẫn không bảo đảm hiểu đúng bố cục nhiều cột; hãy lưu thứ tự gốc và thứ tự đã sắp, rồi đối chiếu trang đại diện. [PyMuPDF Page.get_text API](https://pymupdf.readthedocs.io/en/latest/page.html#Page.get_text).

### Scan và OCR

OCR cần tối thiểu: render DPI, màu/nhị phân hóa nếu dùng, deskew nếu trang nghiêng, model/language pack, page segmentation mode, phiên bản, thời gian xử lý. Tesseract có dữ liệu ngôn ngữ tiếng Việt `vie`; tài liệu chất lượng của dự án nêu lệch nghiêng làm giảm khả năng phân đoạn dòng và khuyến nghị deskew. Đây là gợi ý xử lý, không đảm bảo OCR tiếng Việt đạt một độ chính xác định trước.

Với trang mixed, OCR toàn trang đơn giản nhưng có thể đọc lại text layer và tạo bản sao. OCR theo vùng trống giảm trùng nhưng phụ thuộc phát hiện vùng và quy tắc ghép. PyMuPDF API `Page.get_textpage_ocr(full=False)` ghi rõ chữ OCR được đặt sau phần text thường trong partial OCR, vì vậy không bảo đảm reading order. Lưu ý này áp dụng cho API/behavior được trích ở trang tài liệu hiện hành; ghi phiên bản thư viện trong benchmark. [PyMuPDF OCR API](https://pymupdf.readthedocs.io/en/latest/page.html#Page.get_textpage_ocr).

### Bảng

PDF thường không có đối tượng “table” ngữ nghĩa; đường kẻ và vị trí chữ được dùng để suy luận cấu trúc. pdfplumber cung cấp các chiến lược `lines`, `lines_strict`, `text`, `explicit`; có thể trả cấu trúc table → row → cell và vùng bbox. `text` suy ra đường phân cách từ căn lề từ; `lines` dựa vào đường/biên hình học. Mỗi cách có thể sai khi bảng không kẻ, có ô gộp, nhiều dòng trong ô, đường trang trí hoặc văn bản căn thẳng tình cờ.

Đừng chỉ lưu chuỗi nối bằng dấu cách. Lưu bảng thành hàng/cột/cell, giữ tiêu đề, đơn vị, chỉ số hàng/cột, vị trí nguồn và ô gộp nếu nhận ra. Có thể tạo thêm một biểu diễn văn bản thân thiện retrieval, ví dụ “Hàng: ...; Tên cột = giá trị”, nhưng luôn liên kết lại với cells gốc. Đây là thiết kế đề xuất cho nghiên cứu, không phải chuẩn bắt buộc của PDF.

### Hình, biểu đồ và caption

OCR chỉ đọc được chữ nhìn thấy; nó không tự hiểu trục, đơn vị, chuỗi dữ liệu, xu hướng hoặc quan hệ trong biểu đồ. Lưu file ảnh/crop gốc, bounding box, caption và liên kết `figure ↔ caption`; nếu dùng VLM để mô tả, lưu model/prompt và xem mô tả là dữ liệu sinh cần kiểm định, không thay ảnh gốc. Đánh giá riêng khả năng đọc nhãn và khả năng diễn giải quan hệ.

## 3. Schema DocumentBlock đề xuất

```json
{
  "document_id": "doc-001",
  "document_version": "sha256:...",
  "block_id": "doc-001-p03-b07",
  "parent_block_id": null,
  "block_type": "paragraph | heading | table | figure | caption | header | footer",
  "text_raw": "...",
  "text_normalized": "...",
  "source": {
    "page": 3,
    "bbox": [72.0, 110.0, 520.0, 168.0],
    "coordinate_unit": "PDF point",
    "origin": "top-left"
  },
  "reading_order": 7,
  "extraction": {
    "method": "native-text | OCR | table-parser | VLM-description",
    "tool": "name",
    "version": "...",
    "config_id": "...",
    "confidence": null
  },
  "relations": [{"type": "caption_of", "target_block_id": "..."}],
  "table": null,
  "asset_uri": null
}
```

Với table, `table` giữ danh sách row/cell; mỗi cell có `row_index`, `column_index`, `row_span`, `column_span`, raw text, bbox và extraction method. Với figure, `asset_uri` trỏ ảnh bất biến theo checksum, không nhúng ảnh nhị phân trực tiếp vào JSON nghiên cứu. `confidence` để null nếu công cụ không cung cấp confidence có ý nghĩa; không tự tạo điểm tin cậy.

Các trường trên là schema thí nghiệm đề xuất. Cần kiểm tra khả năng lấy tọa độ và quan hệ từ từng parser trước khi khẳng định adapter hỗ trợ đầy đủ.

## 4. Bài toán và lựa chọn phương pháp

| Bài toán | Cách tiếp cận ban đầu | Điểm mạnh | Giới hạn / khi cân nhắc cách khác |
| --- | --- | --- | --- |
| Trích text born-digital | PyMuPDF text/blocks/words + bbox | Nhanh, có vị trí và block cơ bản | Đọc thứ tự sai ở layout phức tạp; không có ngữ nghĩa table |
| Bố cục phức tạp | Layout parser như Docling | Có mô hình layout và table; có thể xuất cấu trúc tài liệu | Thêm mô hình/phụ thuộc; cần đo trên miền tiếng Việt của mình; tính năng hỗ trợ không đồng nghĩa độ đúng |
| Scan | Tesseract với `vie`, lưu render và cấu hình | Có baseline cục bộ, kiểm soát tham số | Nhạy với chất lượng ảnh; không hiểu cấu trúc/ý nghĩa hình |
| PDF nhiều bảng | pdfplumber settings theo loại bảng và debug overlay | Nhìn được cell/line/intersection, chỉnh được chiến lược | Heuristic; dễ nhận nhầm paragraph thành bảng hoặc ghép cell sai |
| Hình/biểu đồ | Giữ crop + caption; VLM trên tập con nếu cần | Giữ nguồn để kiểm chứng mô tả | Chi phí, hallucination, không thể lấy OCR như hiểu biểu đồ |

Chỉ chọn parser/model sau một pilot đại diện. Báo riêng khả năng kỹ thuật (đọc định dạng) với độ chính xác thực tế.

## 5. Đo chất lượng chuyển đổi

Không có một metric duy nhất đủ cho text, reading order, table và figure. Khóa cách chuẩn hóa và đơn vị tính trước khi chạy:

- **CER** = khoảng cách Levenshtein ở cấp ký tự / số ký tự bản chuẩn. Báo cả micro-average và phân nhóm theo trang nếu quy mô cho phép.
- **WER** = khoảng cách Levenshtein ở cấp token / số token chuẩn. Với tiếng Việt, cách tách theo khoảng trắng đếm âm tiết có dấu cách, không luôn tương ứng từ vựng; vì vậy phải định nghĩa tokenizer/normalization, không so WER của hai quy tắc khác nhau.
- **Reading order:** gán thứ tự tham chiếu cho block có quan hệ trước-sau; có thể dùng tỷ lệ cặp bị đảo hoặc Kendall tau-b. Bỏ qua cặp không có quan hệ thứ tự nếu rubric đánh dấu chúng là không so sánh được.
- **Bảng:** exact cell accuracy sau khi chuẩn hóa; thêm precision/recall/F1 cho quan hệ cell-hàng-cột; có thể cân nhắc TEDS/S-TEDS nếu xuất cấu trúc HTML/DOM tương thích. TEDS dùng tree edit distance để phản ánh cấu trúc bảng và nội dung OCR; phải nêu biến thể và implementation.
- **Hình:** rubric người chấm cho loại biểu đồ, trục/đơn vị, chuỗi, xu hướng, quan hệ và liên kết caption; báo fact precision/coverage và unsupported-claim rate. Đây là rubric cần định nghĩa/kiểm tra độ đồng thuận, chưa phải metric đã chuẩn hóa trong repo.
- **Lỗi rỗng/mất nội dung:** số trang không có block, số trang có chênh lệch lớn giữa image/text coverage; dùng cờ phát hiện để người xem lại, không chấm là pass tự động.
- **Ảnh hưởng retrieval:** sau khi nhãn corpus sẵn sàng, đo riêng evidence Recall@k/all-evidence success theo nhóm `born-digital`, `scan`, `table`, `figure`; hiện tại RV-01 và RV-03 chặn kết luận chính thức.

CER/WER thấp không chứng minh thứ tự đọc đúng; bảng đúng chữ nhưng sai cột vẫn có thể cho câu trả lời sai; hình mô tả trôi chảy không chứng minh được hỗ trợ bởi hình.

## 6. Giao thức so sánh công bằng dự kiến

1. Lập manifest tài liệu: URL, chủ sở hữu/nhà phát hành, license áp cho đúng tệp, ngoại lệ ảnh, ngày truy cập, checksum, định dạng, số trang, nhãn trang. Không xem “tải miễn phí” là đồng nghĩa với giấy phép tái sử dụng.
2. Chọn 20–30 trang gold đã kiểm tra thủ công theo master plan: có dấu tiếng Việt, nhiều cột, bảng, hình/caption; ghi số trang mỗi nhóm và vì sao chọn. Bộ này là pilot, chưa đại diện mọi tài liệu tiếng Việt.
3. Lưu ảnh trang gốc hoặc render bất biến; gold text/block/order/cell/figure facts gắn với trang/vùng. Người gán nhãn thứ hai kiểm tra một phần nếu có thể; ghi bất đồng.
4. So parser text đơn giản và parser layout trên cùng trang. So OCR baseline với một cấu hình có tiền xử lý trên cùng ảnh render, cùng vùng đánh giá, cùng quy tắc normalize.
5. Ghi phiên bản công cụ/model/language pack, cấu hình, DPI, thời gian, CPU/RAM, lệnh chạy, checksum đầu vào/đầu ra. Không để từng parser dùng trang hoặc ngôn ngữ khác nhau.
6. Báo kết quả theo nhóm và lỗi ví dụ; không gộp số trang để che lỗi scan/bảng. Nếu chọn tệp chỉ vì parser xử lý tốt, ghi selection bias.

### Tách pilot tổng hợp và scan tự nhiên

Một PDF có license phù hợp có thể rasterize để tạo cặp native-PDF/rasterized page. Text layer là nguồn tham chiếu ứng viên, chưa phải gold cho tới khi người kiểm tra đối chiếu với ảnh/trang gốc. Phép này kiểm soát cùng nội dung nhưng không mô phỏng giấy cũ, bóng gáy, cong trang, mực nhạt, nhiễu máy scan hoặc OCR lịch sử; không gọi là corpus scan thật.

## 7. Nguồn công khai ứng viên và trạng thái quyền

| Nguồn | Có thể dùng để | Trạng thái kiểm tra | Giới hạn |
| --- | --- | --- | --- |
| [Basic Vietnamese — MSU OpenBooks](https://openbooks.lib.msu.edu/vietnamese/front-matter/introduction/) | Mẫu hai trang đã tải, kiểm tra text layer và rasterize làm pilot mô phỏng | License CC BY-NC 4.0 trừ ngoại lệ; PDF hash và audit hai trang trong [báo cáo 02](../../report/02-audit-nguon-mau-basic-vietnamese.md) | Chỉ kiểm tra trang 76/119; text draft chưa human-checked; không đại diện scan thật; không dùng thương mại |
| [VOER](https://www.voer.edu.vn/index.php/m/ic) | Nguồn cần khảo sát tài liệu giáo dục tiếng Việt | Trang chính thức không truy cập được để xác minh điều khoản trong lần rà soát này; license hiện chưa xác nhận | Chưa chọn tài liệu cụ thể; phải xác minh quyền của từng tài liệu và ảnh/bảng nhúng trước khi dùng |

**Chưa tìm được bộ scan tự nhiên tiếng Việt có quyền dùng lại đã xác minh.** Đã audit và tạo pilot hai trang rasterized từ Basic Vietnamese; xem [báo cáo 02](../../report/02-audit-nguon-mau-basic-vietnamese.md) và attribution trong `data/pilot/raw/msu-basic-vietnamese/`. License từng trang/ảnh ngoài hai trang đã chọn chưa audit; VOER chưa xác minh điều khoản.

## 8. Bài tập tự kiểm tra

1. Một PDF có text layer nhưng trích ra thứ tự cột phải-trái. Bạn sẽ lưu bằng chứng nào để phân biệt lỗi parser với lỗi retrieval?
2. Khi nào dùng OCR toàn trang, OCR theo vùng, hoặc native text? Nêu rủi ro trùng/mất nội dung của mỗi cách.
3. Vì sao CER tốt chưa chứng minh bảng đúng? Cho một ví dụ sai quan hệ hàng/cột.
4. WER tiếng Việt cần khóa điều gì trước khi so OCR?
5. Nếu VLM mô tả “đường doanh thu tăng mạnh” nhưng không đọc được trục và đơn vị, mô tả đó được tính là thành công ở khía cạnh nào và thất bại ở khía cạnh nào?
6. Vì sao cặp PDF/rasterized cùng nguồn có giá trị kiểm soát, nhưng không thay cho scan tự nhiên?

## Nguồn kỹ thuật đã tham khảo

- [PyMuPDF — Text recipes](https://pymupdf.readthedocs.io/en/latest/recipes-text.html) và [Page.get_text API](https://pymupdf.readthedocs.io/en/latest/page.html#Page.get_text): thứ tự trích xuất và cách `sort` tác động phụ thuộc output/phiên bản; sắp xếp không bảo đảm đúng bố cục nhiều cột.
- [PyMuPDF — Appendix 1](https://pymupdf.readthedocs.io/en/latest/app1.html): text/blocks/words và bbox. [PyMuPDF — Page.get_textpage_ocr API](https://pymupdf.readthedocs.io/en/latest/page.html#Page.get_textpage_ocr): partial OCR ordering và ghi chú phiên bản.
- [Tesseract — Improving the quality of the output](https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html): deskew và ảnh hưởng phân đoạn dòng.
- [Tesseract — Data files](https://github.com/tesseract-ocr/tessdoc/blob/main/Data-Files.md): danh sách language data có `vie`.
- [pdfplumber — README](https://github.com/jsvine/pdfplumber/blob/stable/README.md): table extraction, cấu trúc cell, strategy và debug.
- [Docling — Technical report](https://arxiv.org/abs/2408.09869) và [supported formats](https://docling-project.github.io/docling/usage/supported_formats/): năng lực/định dạng được mô tả bởi dự án; không xem đó là benchmark độc lập cho corpus này.
- [PubTabNet/TEDS paper](https://arxiv.org/abs/1911.10683): metric tree-edit cho cấu trúc và nội dung nhận dạng bảng.

## Kết luận của mốc

DocumentBlock cần lưu loại block, nội dung raw/normalized, vị trí, thứ tự và nguồn tạo nội dung; table/figure cần giữ cấu trúc và quan hệ với ảnh/caption. Chọn parser theo loại trang, kiểm tra thủ công và đo theo nhiệm vụ tương ứng. M10 đã audit PDF Basic Vietnamese và tạo hai rasterized sample 300 DPI, kèm native-text drafts và provenance. Đây mới là pilot hai trang: draft chưa thành gold; chưa chạy OCR, chưa so parser và chưa có CER/WER hay retrieval downstream. AC-P01..AC-P07 chưa tick; RV-01/RV-02/RV-03/RV-05/RV-07/RV-08 vẫn mở.

