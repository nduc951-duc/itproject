# Duyệt đáp án cho bộ cửa hàng giả định v2

## Câu 1 — Người dùng đã duyệt ngày 28/11/2026

**Câu hỏi.** Tôi đặt 4 bóng đèn, lúc nhận hàng thấy 1 bóng bị vỡ. Tôi phải làm gì? Có mất phí giao lại không?

**Đáp án.** Khách ghi 1 bóng bị vỡ trên phiếu giao hàng và chụp ảnh bóng bị vỡ. Sau khi đối chiếu và xác nhận, cửa hàng giao bù 1 bóng và chịu phí vận chuyển.

[Bằng chứng trong chính sách v2, mục Hàng hư hỏng khi nhận](../data/corpus-examples/cua-hang-gia-dinh-v2/chinh-sach-mua-hang.md#hàng-hư-hỏng-khi-nhận)

## Bản chính sách ngày 07/12/2026

Câu 1 phía trên đã được duyệt cho văn bản trước lần chỉnh sửa này. Với nguồn hiện tại, cả 40 nhãn đang chờ duyệt. Đọc từng câu bên dưới cùng đoạn trích, kiểm tra mọi điều kiện và phí, rồi ghi mã câu cần sửa hoặc xác nhận các mã đã đối chiếu. Các câu dành cho tập kiểm tra được giữ trong tệp nhãn để người chấm duyệt riêng trước khi khóa bộ câu hỏi.

### store-dev-01 — Tôi muốn mua vật tư điện và keo. Cửa hàng có những nhóm sản phẩm nào?

Cửa hàng bán ổ điện, bóng đèn, đèn âm trần, keo silicone và băng keo.

> Cửa hàng bán ổ điện, bóng đèn, đèn âm trần, keo silicone và băng keo.

### store-dev-02 — Tôi xem thời điểm đơn chuyển trạng thái ở đâu?

Khách xem thời điểm thay đổi trạng thái trên trang theo dõi đơn.

> Khách xem thời điểm thay đổi trạng thái trên trang theo dõi đơn.

### store-dev-03 — Đơn ghi “Chờ soạn hàng” thì kho đã bắt đầu đóng gói chưa?

Chưa. Đơn đã được xác nhận và đang chờ kho đóng gói.

> “Chờ soạn hàng” nghĩa là đơn đã được xác nhận, kho chưa bắt đầu đóng gói.

### store-dev-04 — Trang theo dõi ghi “Đã bàn giao vận chuyển”. Ai đã nhận kiện hàng?

“Đã bàn giao vận chuyển” nghĩa là kiện hàng đã được giao cho đơn vị vận chuyển.

> “Đã bàn giao vận chuyển” nghĩa là kiện hàng đã được giao cho đơn vị vận chuyển.

### store-dev-05 — Đơn đèn âm trần còn chờ soạn. Tôi muốn chuyển sang ánh sáng vàng thì cần báo gì?

Có thể yêu cầu đổi. Hãy gửi mã đơn và màu ánh sáng muốn đổi để cửa hàng xác nhận.

> Khách có thể đổi mẫu ổ điện hoặc đổi màu ánh sáng của bóng đèn và đèn âm trần khi đơn còn ở trạng thái “Chờ soạn hàng”.
> Khách gửi mã đơn cùng mẫu hoặc màu muốn đổi để cửa hàng xác nhận trước khi kho xử lý.

### store-dev-06 — Kiện ổ điện vẫn còn ở kho nhưng đã đóng gói. Tôi còn đổi mẫu được không?

Không. Cửa hàng giao theo mẫu đã đặt kể từ khi đơn chuyển sang trạng thái đã đóng gói.

> Khi đơn đã chuyển sang “Đã đóng gói”, cửa hàng giao theo mẫu và màu đã đặt, kể cả khi kiện hàng còn ở kho.

### store-dev-07 — Với ổ điện, thời điểm nào tôi còn được yêu cầu đổi mẫu?

Khách có thể đổi mẫu ổ điện hoặc đổi màu ánh sáng của bóng đèn và đèn âm trần khi đơn còn ở trạng thái “Chờ soạn hàng”.

> Khách có thể đổi mẫu ổ điện hoặc đổi màu ánh sáng của bóng đèn và đèn âm trần khi đơn còn ở trạng thái “Chờ soạn hàng”.

### store-dev-08 — Tôi đặt vật liệu hết 1,4 triệu đồng. Muốn lập hóa đơn thì tôi cần làm gì và chuẩn bị thông tin nào?

Liên hệ trực tiếp với cửa hàng để lập hóa đơn. Cung cấp loại vật liệu, số lượng và địa chỉ nhận hàng để cửa hàng xác nhận tiền hàng và báo phí giao.

> Với đơn vật liệu có tổng tiền hàng khoảng 1.000.000 đồng trở lên, khách liên hệ trực tiếp với cửa hàng để lập hóa đơn.
> Khi liên hệ, khách cho biết loại vật liệu, số lượng cần mua và địa chỉ nhận hàng để cửa hàng xác nhận tiền hàng và báo phí giao cho đơn đó.

### store-dev-09 — Đơn vật liệu khoảng một triệu đồng thì phí giao dự kiến là bao nhiêu, và lúc nào tôi biết số tiền cụ thể?

Phí giao dự kiến từ 50.000 đến 100.000 đồng. Liên hệ cửa hàng để lập hóa đơn và xác nhận phí cụ thể.

> Với đơn vật liệu có tổng tiền hàng khoảng 1.000.000 đồng trở lên, khách liên hệ trực tiếp với cửa hàng để lập hóa đơn.
> Phí giao dự kiến cho đơn lớn là 50.000–100.000 đồng mỗi đơn.
> Cửa hàng xác nhận số tiền giao cụ thể khi lập hóa đơn.

### store-dev-10 — Tôi mua vài cuộn băng keo hết 200.000 đồng. Muốn biết phí giao thì hỏi ở đâu?

Liên hệ cửa hàng để hỏi phí giao cho đơn này.

> Với đơn vật liệu có tổng tiền hàng khoảng 1.000.000 đồng trở lên, khách liên hệ trực tiếp với cửa hàng để lập hóa đơn.
> Với đơn dưới mức tham khảo trên, khách liên hệ cửa hàng để hỏi phí giao.

### store-dev-11 — Tôi đặt 4 bóng đèn, lúc nhận hàng thấy 1 bóng bị vỡ. Tôi phải làm gì? Có mất phí giao lại không?

Ghi một bóng bị vỡ trên phiếu giao hàng và chụp ảnh bóng vỡ. Sau khi đối chiếu, cửa hàng giao bù một bóng đã xác nhận và chịu phí giao bù.

> Nếu bóng đèn hoặc đèn âm trần bị vỡ khi giao, khách ghi số lượng bị vỡ trên phiếu giao hàng và chụp ảnh sản phẩm bị vỡ.
> Cửa hàng đối chiếu phiếu với ảnh, giao bù đúng số lượng đã xác nhận và chịu phí giao bù.

### store-dev-12 — Tôi đã chụp hình bóng vỡ. Khi nào có thể bỏ phiếu giao hàng?

Giữ phiếu và ảnh đến khi cửa hàng đối chiếu xong.

> Khách giữ phiếu giao hàng và ảnh đến khi cửa hàng hoàn tất đối chiếu.

### store-dev-13 — Đơn có ba đèn âm trần, xác nhận vỡ hai chiếc lúc giao. Cửa hàng giao lại bao nhiêu chiếc?

Cửa hàng giao bù hai chiếc đã xác nhận.

> Cửa hàng đối chiếu phiếu với ảnh, giao bù đúng số lượng đã xác nhận và chịu phí giao bù.

### store-dev-14 — Nhận keo silicone được ba ngày mới thấy mình chọn nhầm màu. Còn đổi được không?

Còn trong hạn bảy ngày. Tuýp keo phải còn nguyên niêm phong.

> Khách chọn nhầm màu keo silicone hoặc khổ băng keo có thể yêu cầu đổi trong vòng 7 ngày kể từ khi nhận hàng.
> Tuýp keo silicone phải còn nguyên niêm phong.

### store-dev-15 — Tôi chọn nhầm khổ băng keo, mới nhận hôm qua và đã bóc bao nhưng chưa dùng. Có đủ điều kiện đổi không?

Không. Dù còn hạn bảy ngày, cuộn băng keo phải còn nguyên bao và chưa sử dụng.

> Khách chọn nhầm màu keo silicone hoặc khổ băng keo có thể yêu cầu đổi trong vòng 7 ngày kể từ khi nhận hàng.
> Cuộn băng keo phải còn nguyên bao và chưa sử dụng.

### store-dev-16 — Tôi chọn nhầm màu keo và đã nhận hàng mười ngày. Còn trong hạn yêu cầu đổi không?

Đã quá hạn bảy ngày tính từ khi nhận hàng.

> Khách chọn nhầm màu keo silicone hoặc khổ băng keo có thể yêu cầu đổi trong vòng 7 ngày kể từ khi nhận hàng.

### store-dev-17 — Ai chịu tiền gửi về khi chính tôi chọn nhầm khổ băng keo?

Khách chịu phí gửi sản phẩm về cửa hàng khi đổi do tự chọn nhầm.

> Khách chịu phí gửi sản phẩm về cửa hàng khi đổi do tự chọn nhầm.

### store-dev-18 — Sau khi tôi gửi trả sản phẩm do chọn nhầm, khi nào cửa hàng gửi món thay thế?

Cửa hàng gửi sản phẩm thay thế sau khi nhận hàng trả và xác nhận tình trạng sản phẩm đáp ứng điều kiện đổi.

> Cửa hàng gửi sản phẩm thay thế sau khi nhận hàng trả và xác nhận tình trạng sản phẩm đáp ứng điều kiện đổi.

### store-dev-19 — Tôi đã trả phí giao lúc mua. Nếu gửi trả cuộn băng keo do tự chọn nhầm khổ thì ai chịu phí gửi về?

Khách chịu phí gửi cuộn băng keo về cửa hàng.

> Khách chịu phí gửi sản phẩm về cửa hàng khi đổi do tự chọn nhầm.

### store-dev-20 — Một bóng đèn âm trần giá bao nhiêu?

Chính sách chưa đủ thông tin.

Đã đối chiếu toàn văn. Chính sách không quy định giá bán theo sản phẩm.

### store-dev-21 — Chiều chủ nhật cửa hàng đóng cửa lúc mấy giờ?

Chính sách chưa đủ thông tin.

Đã đối chiếu toàn văn. Chính sách không quy định giờ mở và đóng cửa.

### store-dev-22 — Thuê cửa hàng lắp ba ổ điện thì tính công thế nào?

Chính sách chưa đủ thông tin.

Đã đối chiếu toàn văn. Chính sách không quy định dịch vụ và đơn giá lắp đặt.

### store-dev-23 — Cửa hàng xuất hóa đơn điện tử sau bao lâu?

Chính sách chưa đủ thông tin.

Đã đối chiếu toàn văn. Chính sách không quy định thời điểm xuất hóa đơn.

### store-dev-24 — Hôm nay kho còn bao nhiêu cuộn băng keo khổ lớn?

Chính sách chưa đủ thông tin.

Đã đối chiếu toàn văn. Chính sách không quy định số lượng tồn kho.
