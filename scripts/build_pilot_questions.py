"""Rebuild the draft pilot labels from explicit, source-checked annotations.

This does not approve questions. Every output remains draft until independent
human review; reference answers were authored for this pilot, not an LLM benchmark.
"""
import hashlib
import json
from pathlib import Path
from rag_study.pilot_artifacts import write_frozen

ROOT = Path(__file__).resolve().parents[1]


def build():
    manifest = json.loads((ROOT / "data/manifests/pilot-v1.json").read_text(encoding="utf-8"))
    sources = {s["source_id"]: s for s in manifest["sources"]}
    by_number = {int(key.split("-")[0]): value for key, value in sources.items()}
    rows = []

    def anchor(number, quote):
        source = by_number[number]
        raw = (ROOT / source["path"]).read_bytes()
        if hashlib.sha256(raw).hexdigest() != source["source_sha256"]:
            raise ValueError(f"Changed source: {source['path']}")
        text = raw.decode("utf-8-sig")
        if text.count(quote) != 1:
            raise ValueError(f"Quote must occur exactly once: {number}: {quote}")
        start = text.index(quote)
        return dict(source_sha256=source["source_sha256"], char_start=start,
                    char_end=start + len(quote), quote=quote)

    def add(number, kind, question, answer, quotes):
        split = "dev" if number <= 6 else "test"
        rows.append(dict(
            schema_version=2, question_id=f"pilot-{len(rows)+1:03d}",
            question_type=kind, question=question, reference_answer=answer,
            answerable=answer is not None, split=split,
            group_id=f"topic-{number:02d}",
            evidence_sets=[[anchor(n, quote) for n, quote in quotes]] if answer is not None else [],
            review=dict(status="draft", reviewer=None, reviewed_at=None),
            annotation_origin="agent_authored_source_checked_draft",
        ))

    add(1, "direct", "Học máy hướng tới xây dựng những gì và học từ đâu?",
        "Các thuật toán và mô hình có khả năng học từ dữ liệu huấn luyện.",
        [(1, 'Học máy (tiếng Anh: Machine learning) là một lĩnh vực của trí tuệ nhân tạo (AI), hướng tới việc xây dựng các thuật toán và mô hình có khả năng "học" từ dữ liệu huấn luyện.')])
    add(1, "paraphrase", "So với thống kê truyền thống, học máy ưu tiên điều gì?",
        "Khả năng dự đoán và tự động hóa trên dữ liệu lớn, trong khi thống kê truyền thống thường chú trọng kiểm định giả thuyết và diễn giải.",
        [(1, "Điểm khác biệt chính là thống kê truyền thống thường tập trung vào việc kiểm định giả thuyết và diễn giải kết quả, trong khi học máy ưu tiên khả năng dự đoán và tự động hóa trên dữ liệu lớn.")])
    add(1, "direct", "Kể ba ứng dụng học máy được đoạn trích nêu.",
        "Phát hiện thư rác, nhận dạng tiếng nói và dịch tự động.",
        [(1, "Ngày nay, học máy được ứng dụng rộng rãi trong nhiều lĩnh vực, từ tìm kiếm thông tin, chẩn đoán y khoa, phát hiện thư rác và gian lận tài chính, đến nhận dạng tiếng nói, dịch tự động, và điều khiển robot.")])

    add(2, "exact", "AI là chữ viết tắt của cụm từ tiếng Anh nào?",
        "Artificial intelligence.", [(2, "Trí tuệ nhân tạo (tiếng Anh: artificial intelligence, viết tắt là AI)")])
    add(2, "exact", "Theo đoạn trích, AI được thành lập như một ngành học thuật vào năm nào?",
        "Năm 1956.", [(2, "Trí tuệ nhân tạo ban đầu được thành lập như một ngành học thuật vào năm 1956")])
    add(2, "paraphrase", "Trong lịch sử AI, các giai đoạn thất vọng và mất nguồn tài trợ được gọi là gì?",
        "Mùa đông AI.", [(2, "những giai đoạn thất vọng và mất nguồn tài trợ, được gọi là mùa đông AI.")])

    add(3, "direct", "Học sâu có thể sử dụng những chế độ giám sát nào?",
        "Có giám sát, nửa giám sát hoặc không giám sát.",
        [(3, "Việc học này có thể có giám sát, nửa giám sát hoặc không giám sát.")])
    add(3, "exact", "Hai framework nào được đoạn trích học sâu nêu tên?",
        "TensorFlow và Pytorch.", [(3, "các framework (TensorFlow hay Pytorch)")])
    add(3, "paraphrase", "Một hình ảnh có thể được biểu diễn theo những cách nào trong đoạn trích học sâu?",
        "Dưới dạng vector cường độ điểm ảnh hoặc các đặc trưng trừu tượng như cạnh và vùng hình dạng.",
        [(3, "Một quan sát (ví dụ như, một hình ảnh) có thể được biểu diễn bằng nhiều cách như một vector của các giá trị cường độ cho mỗi điểm ảnh, hoặc một cách trừu tượng hơn như là một tập hợp các cạnh, các khu vực hình dạng cụ thể, vv.")])

    add(4, "exact", "NLP là viết tắt của cụm từ tiếng Anh nào?",
        "Natural language processing.", [(4, "Xử lý ngôn ngữ tự nhiên (natural language processing - NLP)")])
    add(4, "direct", "Xử lý ngôn ngữ tự nhiên tập trung vào ứng dụng trên đối tượng nào?",
        "Ngôn ngữ của con người.",
        [(4, "là một nhánh của trí tuệ nhân tạo tập trung vào các ứng dụng trên ngôn ngữ của con người.")])
    add(4, "paraphrase", "Vì sao xử lý ngôn ngữ tự nhiên được đoạn trích xem là một phần khó của AI?",
        "Vì phải hiểu ý nghĩa ngôn ngữ, công cụ của tư duy và giao tiếp.",
        [(4, "Trong trí tuệ nhân tạo thì xử lý ngôn ngữ tự nhiên là một trong những phần khó nhất vì nó liên quan đến việc phải hiểu ý nghĩa ngôn ngữ-công cụ hoàn hảo nhất của tư duy và giao tiếp.")])

    add(5, "direct", "Mục tiêu tổng thể của khai phá dữ liệu là gì?",
        "Trích xuất thông tin từ dữ liệu và chuyển thành cấu trúc dễ hiểu để sử dụng tiếp.",
        [(5, "Mục tiêu tổng thể của quá trình khai thác dữ liệu là trích xuất thông tin từ một bộ dữ liệu và chuyển nó thành một cấu trúc dễ hiểu để sử dụng tiếp.")])
    add(5, "exact", "KDD được đoạn trích khai phá dữ liệu giải thích là quá trình gì?",
        "Khám phá kiến thức trong cơ sở dữ liệu.",
        [(5, 'Khai thác dữ liệu là bước phân tích của quá trình "khám phá kiến thức trong cơ sở dữ liệu" hoặc KDD.')])
    add(5, "paraphrase", "Khai phá dữ liệu nằm ở giao điểm của những nhóm phương pháp nào?",
        "Học máy, thống kê và hệ thống cơ sở dữ liệu.",
        [(5, "các phương pháp tại giao điểm của máy học, thống kê và các hệ thống cơ sở dữ liệu.")])

    add(6, "direct", "Nêu ba dạng dữ liệu hình ảnh được đoạn trích thị giác máy tính liệt kê.",
        "Chuỗi video, cảnh từ đa camera và dữ liệu đa chiều từ máy quét y học.",
        [(6, "Dữ liệu hình ảnh có thể nhiều dạng, chẳng hạn như chuỗi video, các cảnh từ đa camera, hay dữ liệu đa chiều từ máy quét y học.")])
    add(6, "paraphrase", "Đoạn trích mô tả mục tiêu khoa học của thị giác máy tính là gì?",
        "Nghiên cứu lý thuyết các hệ thống nhân tạo trích xuất thông tin từ hình ảnh.",
        [(6, "Thị giác máy tính là một môn học khoa học liên quan đến lý thuyết đằng sau các hệ thống nhân tạo có trích xuất các thông tin từ các hình ảnh.")])
    add(6, "direct", "Kể ba lĩnh vực con của thị giác máy tính được nêu.",
        "Theo dõi video, đánh giá chuyển động và phục hồi ảnh.",
        [(6, "Các lĩnh vực con của thị giác máy tính bao gồm tái cấu trúc cảnh, dò tìm sự kiện, theo dõi video, nhận diện bố cục đối tượng, học, chỉ mục, đánh giá chuyển động và phục hồi ảnh.")])

    add(7, "direct", "Dữ liệu huấn luyện của học có giám sát gồm những thành phần nào?",
        "Các cặp đối tượng đầu vào và đầu ra mong muốn.",
        [(7, "Dữ liệu huấn luyện bao gồm các cặp gồm đối tượng đầu vào (thường dạng vec-tơ), và đầu ra mong muốn.")])
    add(7, "paraphrase", "Hồi quy và phân loại khác nhau về loại đầu ra như thế nào?",
        "Hồi quy cho giá trị liên tục; phân loại dự đoán nhãn.",
        [(7, "Đầu ra của một hàm có thể là một giá trị liên tục (gọi là hồi qui), hay có thể là dự đoán một nhãn phân loại cho một đối tượng đầu vào (gọi là phân loại).")])
    add(7, "direct", "Học có giám sát có thể tạo mô hình toàn cục hay chỉ mô hình cục bộ?",
        "Có thể tạo mô hình toàn cục hoặc một tập mô hình cục bộ.",
        [(7, "Học có giám sát có thể tạo ra hai loại mô hình. Phổ biến nhất, học có giám sát tạo ra một mô hình toàn cục (global model) để ánh xạ đối tượng đầu vào đến đầu ra mong muốn. Tuy nhiên, trong một số trường hợp, việc ánh xạ được thực hiện dưới dạng một tập các mô hình cục bộ")])

    add(8, "direct", "Trong học không có giám sát, đầu ra đúng tương ứng đầu vào có biết trước không?",
        "Không biết trước.",
        [(8, "Nó khác biệt với học có giám sát ở chỗ là đầu ra đúng tương ứng cho mỗi đầu vào là không biết trước.")])
    add(8, "paraphrase", "Vì sao đoạn trích liên hệ học không giám sát với nén dữ liệu?",
        "Vì các giải thuật nén dựa tường minh hoặc không tường minh vào phân bố xác suất của tập đầu vào.",
        [(8, "Học không có giám sát cũng hữu ích cho việc nén dữ liệu: về cơ bản, mọi giải thuật nén dữ liệu hoặc là dựa vào một phân bố xác suất trên một tập đầu vào một cách tường minh hay không tường minh.")])
    add(8, "direct", "Dạng học không giám sát nào đôi khi không mang tính xác suất?",
        "Phân nhóm dữ liệu.",
        [(8, "Một dạng khác của học không có giám sát là phân nhóm dữ liệu, nó đôi khi không mang tính xác suất.")])

    add(9, "direct", "Agent trong học tăng cường chọn hành động nhằm mục tiêu gì?",
        "Cực đại hóa phần thưởng về lâu dài.",
        [(9, "nghiên cứu cách thức một agent trong một môi trường nên chọn thực hiện các hành động nào để cực đại hóa một khoản thưởng (reward) nào đó về lâu dài.")])
    add(9, "exact", "MDP trong đoạn trích là dạng mô hình môi trường nào?",
        "Quá trình quyết định Markov trạng thái hữu hạn.",
        [(9, "Môi trường thường được biểu diễn dưới dạng một quá trình quyết định Markov trạng thái hữu hạn (Markov decision process - MDP)")])
    add(9, "paraphrase", "Trong học tăng cường, agent cần cân bằng hai hoạt động nào?",
        "Khám phá và khai thác.",
        [(9, "tìm kiếm một sự cân bằng giữa khám phá (lãnh thổ chưa lập bản đồ) và khai thác (tri thức hiện có).")])

    add(10, "exact", "ANN là chữ viết tắt được dùng cho mô hình nào?",
        "Mạng thần kinh nhân tạo (Artificial neural network).",
        [(10, "Mạng thần kinh nhân tạo (tiếng Anh: Artificial neural network hay chỉ đơn giản là Neural network, viết tắt ANN)")])
    add(10, "direct", "Một mạng thần kinh nhân tạo có những nhóm lớp nào?",
        "Lớp đầu vào, một hoặc nhiều lớp ẩn và lớp đầu ra.",
        [(10, "lớp đầu vào nhận dữ liệu thô, một hoặc nhiều lớp ẩn thực hiện các phép biến đổi phi tuyến, và lớp đầu ra trả về kết quả.")])
    add(10, "paraphrase", "Trọng số của kết nối giữa hai neuron thể hiện điều gì và có điều chỉnh được không?",
        "Nó xác định mức ảnh hưởng của tín hiệu đầu vào và có thể được điều chỉnh khi huấn luyện.",
        [(10, "Mỗi kết nối giữa hai neuron mang một trọng số (weight), một con số xác định mức độ ảnh hưởng của tín hiệu đầu vào có thể được điều chỉnh trong quá trình huấn luyện.")])

    add(1, "multi_source", "Tổng hợp hai đoạn trích học máy và học sâu: AI, học máy và học sâu có quan hệ thế nào?",
        "Học máy thuộc AI; học sâu thuộc các phương pháp học máy dựa trên mạng thần kinh và học biểu diễn.",
        [(1, "Học máy (tiếng Anh: Machine learning) là một lĩnh vực của trí tuệ nhân tạo (AI)"),
         (3, "Học sâu (tiếng Anh: deep learning, còn gọi là học cấu trúc sâu) là một phần trong một nhánh rộng hơn các phương pháp học máy dựa trên mạng thần kinh nhân tạo kết hợp với việc học biểu diễn đặc trưng (representation learning).")])
    add(4, "multi_source", "Đối chiếu hai tài liệu: NLP và thị giác máy tính hướng đến loại thông tin đầu vào nào?",
        "NLP hướng đến ngôn ngữ con người; thị giác máy tính trích xuất thông tin từ hình ảnh.",
        [(4, "là một nhánh của trí tuệ nhân tạo tập trung vào các ứng dụng trên ngôn ngữ của con người."),
         (6, "Thị giác máy tính là một môn học khoa học liên quan đến lý thuyết đằng sau các hệ thống nhân tạo có trích xuất các thông tin từ các hình ảnh.")])
    add(2, "multi_source", "Bài AI nêu vai trò GPU sau năm 2012 ra sao, và bài học sâu nhắc hai framework nào?",
        "GPU tăng tốc mạng nơ-ron sau năm 2012; bài học sâu nêu TensorFlow và Pytorch.",
        [(2, "Nguồn tài trợ và sự quan tâm dần tăng mạnh sau năm 2012 khi các bộ xử lý đồ họa (GPU) bắt đầu được sử dụng để tăng tốc mạng nơ-ron và kỹ năng học sâu dần vượt trội hơn so với các kỹ thuật AI trước đó."),
         (3, "các framework (TensorFlow hay Pytorch)")])
    add(5, "multi_source", "Thống kê liên hệ với học máy và khai phá dữ liệu như thế nào theo hai đoạn trích?",
        "Học máy và thống kê cùng xây dựng mô hình từ dữ liệu để suy luận; khai phá dữ liệu dùng phương pháp ở giao điểm học máy, thống kê và cơ sở dữ liệu.",
        [(1, "Học máy có liên hệ mật thiết với thống kê, vì cả hai lĩnh vực đều xây dựng mô hình từ dữ liệu để đưa ra suy luận."),
         (5, "các phương pháp tại giao điểm của máy học, thống kê và các hệ thống cơ sở dữ liệu.")])
    add(7, "multi_source", "Đối chiếu tài liệu học có giám sát và không giám sát về đầu ra huấn luyện.",
        "Có giám sát dùng cặp đầu vào và đầu ra mong muốn; không giám sát không biết trước đầu ra đúng cho mỗi đầu vào.",
        [(7, "Dữ liệu huấn luyện bao gồm các cặp gồm đối tượng đầu vào (thường dạng vec-tơ), và đầu ra mong muốn."),
         (8, "Nó khác biệt với học có giám sát ở chỗ là đầu ra đúng tương ứng cho mỗi đầu vào là không biết trước.")])
    add(9, "multi_source", "So sánh nguồn tín hiệu học trong hai bài học có giám sát và học tăng cường.",
        "Có giám sát dùng cặp đầu vào/đầu ra mong muốn; học tăng cường không có cặp vào/kết quả đúng mà chọn hành động để tối đa phần thưởng lâu dài.",
        [(7, "Dữ liệu huấn luyện bao gồm các cặp gồm đối tượng đầu vào (thường dạng vec-tơ), và đầu ra mong muốn."),
         (9, "Khác với học có giám sát, trong học tăng cường không có các cặp dữ liệu vào/kết quả đúng, các hành động gần tối ưu cũng không được đánh giá đúng sai một cách tường minh."),
         (9, "nghiên cứu cách thức một agent trong một môi trường nên chọn thực hiện các hành động nào để cực đại hóa một khoản thưởng (reward) nào đó về lâu dài.")])

    for number, question in [
        (1, "Trong thí nghiệm của luận văn này, model embedding nào đạt Recall@5 cao nhất và số điểm là bao nhiêu?"),
        (2, "Thí nghiệm RAG của repo này đã dùng bao nhiêu GPU, model GPU cụ thể nào?"),
        (7, "Hạn nộp chính xác của báo cáo đề tài RAG tại lớp của tác giả là ngày giờ nào?"),
        (10, "Checksum của checkpoint mạng thần kinh do tác giả luận văn này tự huấn luyện là gì?"),
    ]:
        add(number, "unanswerable", question, None, [])
    if len(rows) != 40:
        raise ValueError(f"Expected 40 draft questions, got {len(rows)}")
    output = ROOT / "data/evaluation/pilot-v1.questions.jsonl"
    write_frozen(output, "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8"))
    return rows


if __name__ == "__main__":
    rows = build()
    print(f"Built {len(rows)} draft questions; none is human-approved.")