# Pilot v1 — hàng chờ duyệt 40 câu hỏi

**Đây là bản xem sinh tự động. Sửa nhãn ở pilot-v1.questions.jsonl, không sửa file này.**
Tất cả câu hiện là nháp do agent soạn và đối chiếu nguồn; chưa được người duyệt độc lập.
Không dùng điểm test để chọn cấu hình. Việc xây/duyệt câu hỏi diễn ra trước khi khóa test.

Khi duyệt, đọc nguồn; kiểm tra đáp án đúng và đủ, không có đáp án thay thế bị bỏ sót. Câu ngoài phạm vi cần kiểm tra toàn corpus. Sau đó sửa review.status=approved, reviewer và reviewed_at (YYYY-MM-DD) trong JSONL. Không duyệt hàng loạt chỉ vì validator đạt.

## pilot-001 — direct / dev

**Câu hỏi:** Học máy hướng tới xây dựng những gì và học từ đâu?

**Đáp án nháp:** Các thuật toán và mô hình có khả năng học từ dữ liệu huấn luyện.

**Nhóm:** topic-01 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học máy](../corpus/pilot-v1/01-hoc-may.txt), ký tự [9, 180), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75614728)

> Học máy (tiếng Anh: Machine learning) là một lĩnh vực của trí tuệ nhân tạo (AI), hướng tới việc xây dựng các thuật toán và mô hình có khả năng "học" từ dữ liệu huấn luyện.

## pilot-002 — paraphrase / dev

**Câu hỏi:** So với thống kê truyền thống, học máy ưu tiên điều gì?

**Đáp án nháp:** Khả năng dự đoán và tự động hóa trên dữ liệu lớn, trong khi thống kê truyền thống thường chú trọng kiểm định giả thuyết và diễn giải.

**Nhóm:** topic-01 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học máy](../corpus/pilot-v1/01-hoc-may.txt), ký tự [567, 757), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75614728)

> Điểm khác biệt chính là thống kê truyền thống thường tập trung vào việc kiểm định giả thuyết và diễn giải kết quả, trong khi học máy ưu tiên khả năng dự đoán và tự động hóa trên dữ liệu lớn.

## pilot-003 — direct / dev

**Câu hỏi:** Kể ba ứng dụng học máy được đoạn trích nêu.

**Đáp án nháp:** Phát hiện thư rác, nhận dạng tiếng nói và dịch tự động.

**Nhóm:** topic-01 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học máy](../corpus/pilot-v1/01-hoc-may.txt), ký tự [759, 963), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75614728)

> Ngày nay, học máy được ứng dụng rộng rãi trong nhiều lĩnh vực, từ tìm kiếm thông tin, chẩn đoán y khoa, phát hiện thư rác và gian lận tài chính, đến nhận dạng tiếng nói, dịch tự động, và điều khiển robot.

## pilot-004 — exact / dev

**Câu hỏi:** AI là chữ viết tắt của cụm từ tiếng Anh nào?

**Đáp án nháp:** Artificial intelligence.

**Nhóm:** topic-02 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Trí tuệ nhân tạo](../corpus/pilot-v1/02-tri-tue-nhan-tao.txt), ký tự [18, 87), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75705759)

> Trí tuệ nhân tạo (tiếng Anh: artificial intelligence, viết tắt là AI)

## pilot-005 — exact / dev

**Câu hỏi:** Theo đoạn trích, AI được thành lập như một ngành học thuật vào năm nào?

**Đáp án nháp:** Năm 1956.

**Nhóm:** topic-02 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Trí tuệ nhân tạo](../corpus/pilot-v1/02-tri-tue-nhan-tao.txt), ký tự [2116, 2192), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75705759)

> Trí tuệ nhân tạo ban đầu được thành lập như một ngành học thuật vào năm 1956

## pilot-006 — paraphrase / dev

**Câu hỏi:** Trong lịch sử AI, các giai đoạn thất vọng và mất nguồn tài trợ được gọi là gì?

**Đáp án nháp:** Mùa đông AI.

**Nhóm:** topic-02 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Trí tuệ nhân tạo](../corpus/pilot-v1/02-tri-tue-nhan-tao.txt), ký tự [2281, 2353), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75705759)

> những giai đoạn thất vọng và mất nguồn tài trợ, được gọi là mùa đông AI.

## pilot-007 — direct / dev

**Câu hỏi:** Học sâu có thể sử dụng những chế độ giám sát nào?

**Đáp án nháp:** Có giám sát, nửa giám sát hoặc không giám sát.

**Nhóm:** topic-03 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học sâu](../corpus/pilot-v1/03-hoc-sau.txt), ký tự [235, 301), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75355135)

> Việc học này có thể có giám sát, nửa giám sát hoặc không giám sát.

## pilot-008 — exact / dev

**Câu hỏi:** Hai framework nào được đoạn trích học sâu nêu tên?

**Đáp án nháp:** TensorFlow và Pytorch.

**Nhóm:** topic-03 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học sâu](../corpus/pilot-v1/03-hoc-sau.txt), ký tự [884, 922), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75355135)

> các framework (TensorFlow hay Pytorch)

## pilot-009 — paraphrase / dev

**Câu hỏi:** Một hình ảnh có thể được biểu diễn theo những cách nào trong đoạn trích học sâu?

**Đáp án nháp:** Dưới dạng vector cường độ điểm ảnh hoặc các đặc trưng trừu tượng như cạnh và vùng hình dạng.

**Nhóm:** topic-03 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học sâu](../corpus/pilot-v1/03-hoc-sau.txt), ký tự [1068, 1294), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75355135)

> Một quan sát (ví dụ như, một hình ảnh) có thể được biểu diễn bằng nhiều cách như một vector của các giá trị cường độ cho mỗi điểm ảnh, hoặc một cách trừu tượng hơn như là một tập hợp các cạnh, các khu vực hình dạng cụ thể, vv.

## pilot-010 — exact / dev

**Câu hỏi:** NLP là viết tắt của cụm từ tiếng Anh nào?

**Đáp án nháp:** Natural language processing.

**Nhóm:** topic-04 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Xử lý ngôn ngữ tự nhiên](../corpus/pilot-v1/04-xu-ly-ngon-ngu.txt), ký tự [25, 84), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=74511609)

> Xử lý ngôn ngữ tự nhiên (natural language processing - NLP)

## pilot-011 — direct / dev

**Câu hỏi:** Xử lý ngôn ngữ tự nhiên tập trung vào ứng dụng trên đối tượng nào?

**Đáp án nháp:** Ngôn ngữ của con người.

**Nhóm:** topic-04 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Xử lý ngôn ngữ tự nhiên](../corpus/pilot-v1/04-xu-ly-ngon-ngu.txt), ký tự [85, 174), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=74511609)

> là một nhánh của trí tuệ nhân tạo tập trung vào các ứng dụng trên ngôn ngữ của con người.

## pilot-012 — paraphrase / dev

**Câu hỏi:** Vì sao xử lý ngôn ngữ tự nhiên được đoạn trích xem là một phần khó của AI?

**Đáp án nháp:** Vì phải hiểu ý nghĩa ngôn ngữ, công cụ của tư duy và giao tiếp.

**Nhóm:** topic-04 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Xử lý ngôn ngữ tự nhiên](../corpus/pilot-v1/04-xu-ly-ngon-ngu.txt), ký tự [175, 357), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=74511609)

> Trong trí tuệ nhân tạo thì xử lý ngôn ngữ tự nhiên là một trong những phần khó nhất vì nó liên quan đến việc phải hiểu ý nghĩa ngôn ngữ-công cụ hoàn hảo nhất của tư duy và giao tiếp.

## pilot-013 — direct / dev

**Câu hỏi:** Mục tiêu tổng thể của khai phá dữ liệu là gì?

**Đáp án nháp:** Trích xuất thông tin từ dữ liệu và chuyển thành cấu trúc dễ hiểu để sử dụng tiếp.

**Nhóm:** topic-05 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Khai phá dữ liệu](../corpus/pilot-v1/05-khai-pha-du-lieu.txt), ký tự [266, 414), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=72080987)

> Mục tiêu tổng thể của quá trình khai thác dữ liệu là trích xuất thông tin từ một bộ dữ liệu và chuyển nó thành một cấu trúc dễ hiểu để sử dụng tiếp.

## pilot-014 — exact / dev

**Câu hỏi:** KDD được đoạn trích khai phá dữ liệu giải thích là quá trình gì?

**Đáp án nháp:** Khám phá kiến thức trong cơ sở dữ liệu.

**Nhóm:** topic-05 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Khai phá dữ liệu](../corpus/pilot-v1/05-khai-pha-du-lieu.txt), ký tự [696, 796), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=72080987)

> Khai thác dữ liệu là bước phân tích của quá trình "khám phá kiến thức trong cơ sở dữ liệu" hoặc KDD.

## pilot-015 — paraphrase / dev

**Câu hỏi:** Khai phá dữ liệu nằm ở giao điểm của những nhóm phương pháp nào?

**Đáp án nháp:** Học máy, thống kê và hệ thống cơ sở dữ liệu.

**Nhóm:** topic-05 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Khai phá dữ liệu](../corpus/pilot-v1/05-khai-pha-du-lieu.txt), ký tự [129, 211), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=72080987)

> các phương pháp tại giao điểm của máy học, thống kê và các hệ thống cơ sở dữ liệu.

## pilot-016 — direct / dev

**Câu hỏi:** Nêu ba dạng dữ liệu hình ảnh được đoạn trích thị giác máy tính liệt kê.

**Đáp án nháp:** Chuỗi video, cảnh từ đa camera và dữ liệu đa chiều từ máy quét y học.

**Nhóm:** topic-06 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Thị giác máy tính](../corpus/pilot-v1/06-thi-giac-may-tinh.txt), ký tự [964, 1089), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75631903)

> Dữ liệu hình ảnh có thể nhiều dạng, chẳng hạn như chuỗi video, các cảnh từ đa camera, hay dữ liệu đa chiều từ máy quét y học.

## pilot-017 — paraphrase / dev

**Câu hỏi:** Đoạn trích mô tả mục tiêu khoa học của thị giác máy tính là gì?

**Đáp án nháp:** Nghiên cứu lý thuyết các hệ thống nhân tạo trích xuất thông tin từ hình ảnh.

**Nhóm:** topic-06 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Thị giác máy tính](../corpus/pilot-v1/06-thi-giac-may-tinh.txt), ký tự [822, 963), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75631903)

> Thị giác máy tính là một môn học khoa học liên quan đến lý thuyết đằng sau các hệ thống nhân tạo có trích xuất các thông tin từ các hình ảnh.

## pilot-018 — direct / dev

**Câu hỏi:** Kể ba lĩnh vực con của thị giác máy tính được nêu.

**Đáp án nháp:** Theo dõi video, đánh giá chuyển động và phục hồi ảnh.

**Nhóm:** topic-06 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Thị giác máy tính](../corpus/pilot-v1/06-thi-giac-may-tinh.txt), ký tự [1248, 1425), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75631903)

> Các lĩnh vực con của thị giác máy tính bao gồm tái cấu trúc cảnh, dò tìm sự kiện, theo dõi video, nhận diện bố cục đối tượng, học, chỉ mục, đánh giá chuyển động và phục hồi ảnh.

## pilot-019 — direct / test

**Câu hỏi:** Dữ liệu huấn luyện của học có giám sát gồm những thành phần nào?

**Đáp án nháp:** Các cặp đối tượng đầu vào và đầu ra mong muốn.

**Nhóm:** topic-07 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học có giám sát](../corpus/pilot-v1/07-hoc-co-giam-sat.txt), ký tự [121, 220), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=65654286)

> Dữ liệu huấn luyện bao gồm các cặp gồm đối tượng đầu vào (thường dạng vec-tơ), và đầu ra mong muốn.

## pilot-020 — paraphrase / test

**Câu hỏi:** Hồi quy và phân loại khác nhau về loại đầu ra như thế nào?

**Đáp án nháp:** Hồi quy cho giá trị liên tục; phân loại dự đoán nhãn.

**Nhóm:** topic-07 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học có giám sát](../corpus/pilot-v1/07-hoc-co-giam-sat.txt), ký tự [221, 375), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=65654286)

> Đầu ra của một hàm có thể là một giá trị liên tục (gọi là hồi qui), hay có thể là dự đoán một nhãn phân loại cho một đối tượng đầu vào (gọi là phân loại).

## pilot-021 — direct / test

**Câu hỏi:** Học có giám sát có thể tạo mô hình toàn cục hay chỉ mô hình cục bộ?

**Đáp án nháp:** Có thể tạo mô hình toàn cục hoặc một tập mô hình cục bộ.

**Nhóm:** topic-07 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học có giám sát](../corpus/pilot-v1/07-hoc-co-giam-sat.txt), ký tự [775, 1046), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=65654286)

> Học có giám sát có thể tạo ra hai loại mô hình. Phổ biến nhất, học có giám sát tạo ra một mô hình toàn cục (global model) để ánh xạ đối tượng đầu vào đến đầu ra mong muốn. Tuy nhiên, trong một số trường hợp, việc ánh xạ được thực hiện dưới dạng một tập các mô hình cục bộ

## pilot-022 — direct / test

**Câu hỏi:** Trong học không có giám sát, đầu ra đúng tương ứng đầu vào có biết trước không?

**Đáp án nháp:** Không biết trước.

**Nhóm:** topic-08 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học không có giám sát](../corpus/pilot-v1/08-hoc-khong-giam-sat.txt), ký tự [170, 270), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75117791)

> Nó khác biệt với học có giám sát ở chỗ là đầu ra đúng tương ứng cho mỗi đầu vào là không biết trước.

## pilot-023 — paraphrase / test

**Câu hỏi:** Vì sao đoạn trích liên hệ học không giám sát với nén dữ liệu?

**Đáp án nháp:** Vì các giải thuật nén dựa tường minh hoặc không tường minh vào phân bố xác suất của tập đầu vào.

**Nhóm:** topic-08 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học không có giám sát](../corpus/pilot-v1/08-hoc-khong-giam-sat.txt), ký tự [697, 891), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75117791)

> Học không có giám sát cũng hữu ích cho việc nén dữ liệu: về cơ bản, mọi giải thuật nén dữ liệu hoặc là dựa vào một phân bố xác suất trên một tập đầu vào một cách tường minh hay không tường minh.

## pilot-024 — direct / test

**Câu hỏi:** Dạng học không giám sát nào đôi khi không mang tính xác suất?

**Đáp án nháp:** Phân nhóm dữ liệu.

**Nhóm:** topic-08 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học không có giám sát](../corpus/pilot-v1/08-hoc-khong-giam-sat.txt), ký tự [893, 991), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75117791)

> Một dạng khác của học không có giám sát là phân nhóm dữ liệu, nó đôi khi không mang tính xác suất.

## pilot-025 — direct / test

**Câu hỏi:** Agent trong học tăng cường chọn hành động nhằm mục tiêu gì?

**Đáp án nháp:** Cực đại hóa phần thưởng về lâu dài.

**Nhóm:** topic-09 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học tăng cường](../corpus/pilot-v1/09-hoc-tang-cuong.txt), ký tự [131, 279), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75270323)

> nghiên cứu cách thức một agent trong một môi trường nên chọn thực hiện các hành động nào để cực đại hóa một khoản thưởng (reward) nào đó về lâu dài.

## pilot-026 — exact / test

**Câu hỏi:** MDP trong đoạn trích là dạng mô hình môi trường nào?

**Đáp án nháp:** Quá trình quyết định Markov trạng thái hữu hạn.

**Nhóm:** topic-09 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học tăng cường](../corpus/pilot-v1/09-hoc-tang-cuong.txt), ký tự [434, 559), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75270323)

> Môi trường thường được biểu diễn dưới dạng một quá trình quyết định Markov trạng thái hữu hạn (Markov decision process - MDP)

## pilot-027 — paraphrase / test

**Câu hỏi:** Trong học tăng cường, agent cần cân bằng hai hoạt động nào?

**Đáp án nháp:** Khám phá và khai thác.

**Nhóm:** topic-09 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học tăng cường](../corpus/pilot-v1/09-hoc-tang-cuong.txt), ký tự [1099, 1197), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75270323)

> tìm kiếm một sự cân bằng giữa khám phá (lãnh thổ chưa lập bản đồ) và khai thác (tri thức hiện có).

## pilot-028 — exact / test

**Câu hỏi:** ANN là chữ viết tắt được dùng cho mô hình nào?

**Đáp án nháp:** Mạng thần kinh nhân tạo (Artificial neural network).

**Nhóm:** topic-10 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Mạng thần kinh nhân tạo](../corpus/pilot-v1/10-mang-no-ron.txt), ký tự [174, 285), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75602801)

> Mạng thần kinh nhân tạo (tiếng Anh: Artificial neural network hay chỉ đơn giản là Neural network, viết tắt ANN)

## pilot-029 — direct / test

**Câu hỏi:** Một mạng thần kinh nhân tạo có những nhóm lớp nào?

**Đáp án nháp:** Lớp đầu vào, một hoặc nhiều lớp ẩn và lớp đầu ra.

**Nhóm:** topic-10 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Mạng thần kinh nhân tạo](../corpus/pilot-v1/10-mang-no-ron.txt), ký tự [768, 888), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75602801)

> lớp đầu vào nhận dữ liệu thô, một hoặc nhiều lớp ẩn thực hiện các phép biến đổi phi tuyến, và lớp đầu ra trả về kết quả.

## pilot-030 — paraphrase / test

**Câu hỏi:** Trọng số của kết nối giữa hai neuron thể hiện điều gì và có điều chỉnh được không?

**Đáp án nháp:** Nó xác định mức ảnh hưởng của tín hiệu đầu vào và có thể được điều chỉnh khi huấn luyện.

**Nhóm:** topic-10 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Mạng thần kinh nhân tạo](../corpus/pilot-v1/10-mang-no-ron.txt), ký tự [889, 1053), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75602801)

> Mỗi kết nối giữa hai neuron mang một trọng số (weight), một con số xác định mức độ ảnh hưởng của tín hiệu đầu vào có thể được điều chỉnh trong quá trình huấn luyện.

## pilot-031 — multi_source / dev

**Câu hỏi:** Tổng hợp hai đoạn trích học máy và học sâu: AI, học máy và học sâu có quan hệ thế nào?

**Đáp án nháp:** Học máy thuộc AI; học sâu thuộc các phương pháp học máy dựa trên mạng thần kinh và học biểu diễn.

**Nhóm:** topic-01 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học máy](../corpus/pilot-v1/01-hoc-may.txt), ký tự [9, 88), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75614728)

> Học máy (tiếng Anh: Machine learning) là một lĩnh vực của trí tuệ nhân tạo (AI)

- [Học sâu](../corpus/pilot-v1/03-hoc-sau.txt), ký tự [9, 234), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75355135)

> Học sâu (tiếng Anh: deep learning, còn gọi là học cấu trúc sâu) là một phần trong một nhánh rộng hơn các phương pháp học máy dựa trên mạng thần kinh nhân tạo kết hợp với việc học biểu diễn đặc trưng (representation learning).

## pilot-032 — multi_source / dev

**Câu hỏi:** Đối chiếu hai tài liệu: NLP và thị giác máy tính hướng đến loại thông tin đầu vào nào?

**Đáp án nháp:** NLP hướng đến ngôn ngữ con người; thị giác máy tính trích xuất thông tin từ hình ảnh.

**Nhóm:** topic-04 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Xử lý ngôn ngữ tự nhiên](../corpus/pilot-v1/04-xu-ly-ngon-ngu.txt), ký tự [85, 174), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=74511609)

> là một nhánh của trí tuệ nhân tạo tập trung vào các ứng dụng trên ngôn ngữ của con người.

- [Thị giác máy tính](../corpus/pilot-v1/06-thi-giac-may-tinh.txt), ký tự [822, 963), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75631903)

> Thị giác máy tính là một môn học khoa học liên quan đến lý thuyết đằng sau các hệ thống nhân tạo có trích xuất các thông tin từ các hình ảnh.

## pilot-033 — multi_source / dev

**Câu hỏi:** Bài AI nêu vai trò GPU sau năm 2012 ra sao, và bài học sâu nhắc hai framework nào?

**Đáp án nháp:** GPU tăng tốc mạng nơ-ron sau năm 2012; bài học sâu nêu TensorFlow và Pytorch.

**Nhóm:** topic-02 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Trí tuệ nhân tạo](../corpus/pilot-v1/02-tri-tue-nhan-tao.txt), ký tự [2354, 2554), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75705759)

> Nguồn tài trợ và sự quan tâm dần tăng mạnh sau năm 2012 khi các bộ xử lý đồ họa (GPU) bắt đầu được sử dụng để tăng tốc mạng nơ-ron và kỹ năng học sâu dần vượt trội hơn so với các kỹ thuật AI trước đó.

- [Học sâu](../corpus/pilot-v1/03-hoc-sau.txt), ký tự [884, 922), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75355135)

> các framework (TensorFlow hay Pytorch)

## pilot-034 — multi_source / dev

**Câu hỏi:** Thống kê liên hệ với học máy và khai phá dữ liệu như thế nào theo hai đoạn trích?

**Đáp án nháp:** Học máy và thống kê cùng xây dựng mô hình từ dữ liệu để suy luận; khai phá dữ liệu dùng phương pháp ở giao điểm học máy, thống kê và cơ sở dữ liệu.

**Nhóm:** topic-05 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học máy](../corpus/pilot-v1/01-hoc-may.txt), ký tự [453, 566), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75614728)

> Học máy có liên hệ mật thiết với thống kê, vì cả hai lĩnh vực đều xây dựng mô hình từ dữ liệu để đưa ra suy luận.

- [Khai phá dữ liệu](../corpus/pilot-v1/05-khai-pha-du-lieu.txt), ký tự [129, 211), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=72080987)

> các phương pháp tại giao điểm của máy học, thống kê và các hệ thống cơ sở dữ liệu.

## pilot-035 — multi_source / test

**Câu hỏi:** Đối chiếu tài liệu học có giám sát và không giám sát về đầu ra huấn luyện.

**Đáp án nháp:** Có giám sát dùng cặp đầu vào và đầu ra mong muốn; không giám sát không biết trước đầu ra đúng cho mỗi đầu vào.

**Nhóm:** topic-07 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học có giám sát](../corpus/pilot-v1/07-hoc-co-giam-sat.txt), ký tự [121, 220), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=65654286)

> Dữ liệu huấn luyện bao gồm các cặp gồm đối tượng đầu vào (thường dạng vec-tơ), và đầu ra mong muốn.

- [Học không có giám sát](../corpus/pilot-v1/08-hoc-khong-giam-sat.txt), ký tự [170, 270), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75117791)

> Nó khác biệt với học có giám sát ở chỗ là đầu ra đúng tương ứng cho mỗi đầu vào là không biết trước.

## pilot-036 — multi_source / test

**Câu hỏi:** So sánh nguồn tín hiệu học trong hai bài học có giám sát và học tăng cường.

**Đáp án nháp:** Có giám sát dùng cặp đầu vào/đầu ra mong muốn; học tăng cường không có cặp vào/kết quả đúng mà chọn hành động để tối đa phần thưởng lâu dài.

**Nhóm:** topic-09 — **Duyệt:** draft

Tập bằng chứng 1 (cần đủ tất cả các phần):

- [Học có giám sát](../corpus/pilot-v1/07-hoc-co-giam-sat.txt), ký tự [121, 220), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=65654286)

> Dữ liệu huấn luyện bao gồm các cặp gồm đối tượng đầu vào (thường dạng vec-tơ), và đầu ra mong muốn.

- [Học tăng cường](../corpus/pilot-v1/09-hoc-tang-cuong.txt), ký tự [839, 1008), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75270323)

> Khác với học có giám sát, trong học tăng cường không có các cặp dữ liệu vào/kết quả đúng, các hành động gần tối ưu cũng không được đánh giá đúng sai một cách tường minh.

- [Học tăng cường](../corpus/pilot-v1/09-hoc-tang-cuong.txt), ký tự [131, 279), [phiên bản gốc](https://vi.wikipedia.org/w/index.php?oldid=75270323)

> nghiên cứu cách thức một agent trong một môi trường nên chọn thực hiện các hành động nào để cực đại hóa một khoản thưởng (reward) nào đó về lâu dài.

## pilot-037 — unanswerable / dev

**Câu hỏi:** Trong thí nghiệm của luận văn này, model embedding nào đạt Recall@5 cao nhất và số điểm là bao nhiêu?

**Đáp án nháp:** (Không có đáp án trong corpus)

**Nhóm:** topic-01 — **Duyệt:** draft

Chưa có người xác nhận độc lập rằng toàn corpus không chứa đáp án.

## pilot-038 — unanswerable / dev

**Câu hỏi:** Thí nghiệm RAG của repo này đã dùng bao nhiêu GPU, model GPU cụ thể nào?

**Đáp án nháp:** (Không có đáp án trong corpus)

**Nhóm:** topic-02 — **Duyệt:** draft

Chưa có người xác nhận độc lập rằng toàn corpus không chứa đáp án.

## pilot-039 — unanswerable / test

**Câu hỏi:** Hạn nộp chính xác của báo cáo đề tài RAG tại lớp của tác giả là ngày giờ nào?

**Đáp án nháp:** (Không có đáp án trong corpus)

**Nhóm:** topic-07 — **Duyệt:** draft

Chưa có người xác nhận độc lập rằng toàn corpus không chứa đáp án.

## pilot-040 — unanswerable / test

**Câu hỏi:** Checksum của checkpoint mạng thần kinh do tác giả luận văn này tự huấn luyện là gì?

**Đáp án nháp:** (Không có đáp án trong corpus)

**Nhóm:** topic-10 — **Duyệt:** draft

Chưa có người xác nhận độc lập rằng toàn corpus không chứa đáp án.

