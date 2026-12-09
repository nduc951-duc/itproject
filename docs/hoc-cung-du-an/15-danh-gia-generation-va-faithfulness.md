# Bài 15 — Đánh giá generation, grounding, citations và abstention

**Cập nhật:** 17/11/2026 — tổng hợp nghiên cứu và protocol; chưa chạy generator benchmark trên corpus dự án.

## Mục tiêu

Retrieval tốt không đảm bảo câu trả lời đúng, đủ, trung thực với context hay trích dẫn đúng. Mốc này tách chất lượng đầu ra thành các câu hỏi có đơn vị đo riêng, rồi thiết kế thí nghiệm để định vị lỗi ở retrieval, generation hay chính bộ chấm.

## 1. Năm khái niệm không nên gộp thành “accuracy”

1. **Correctness (đúng sự thật/đáp án):** câu trả lời có đúng theo gold/reference đã được người duyệt và nguồn chuẩn hay không. Phải chấp nhận diễn đạt tương đương, không dựa exact string match khi đáp án tự do.
2. **Completeness (đủ ý):** có bao phủ các atomic facts bắt buộc, qualifier, phạm vi, quan hệ và điều kiện trong đáp án chuẩn hay không. Một câu đúng nhưng bỏ mất điều kiện quan trọng là incomplete.
3. **Faithfulness/groundedness:** mỗi claim có căn cứ trong context hệ thống thực sự nhận được không; không thêm kiến thức ngoài context hoặc mâu thuẫn nguồn. Một claim có thể đúng theo kiến thức đời nhưng vẫn không faithful với context.
4. **Answer relevance:** câu trả lời có trả lời đúng câu hỏi, đúng phạm vi/độ dài hữu ích không. Câu trả lời faithful nhưng né câu hỏi vẫn kém.
5. **Attribution/citation quality:** citation có trỏ đúng nguồn và đoạn hỗ trợ claim không. Citation correctness (nguồn thật sự hỗ trợ claim) khác citation faithfulness (citation đó có phản ánh tài liệu mà model thực sự dựa vào lúc sinh hay chỉ được gắn sau để hợp thức hóa câu trả lời). Chỉ log citation không chứng minh faithfulness của quá trình sinh.

ARES mô hình hóa context relevance, answer faithfulness và answer relevance như các chiều riêng, đồng thời dùng một lượng nhãn người để hiệu chỉnh/ước lượng độ bất định của judge. RAGAS đưa ra nhiều metric reference-free để tăng tốc vòng lặp, nhưng reference-free không có nghĩa không cần kiểm định: judge/metric vẫn có thể sai theo domain/ngôn ngữ. RAGTruth cung cấp ví dụ đánh dấu hallucination tới mức span; GaRAGe nhấn mạnh câu trả lời dài cần grounding passage và khả năng từ chối khi evidence không đủ. Các benchmark công khai là ý tưởng thiết kế, không phải kết quả áp thẳng cho tiếng Việt của đề tài.

## 2. Unit chấm: claim trước, câu sau

Đối với câu trả lời tự do, chia output thành **atomic claims**: mỗi claim là một mệnh đề có thể kiểm tra độc lập. Gold answer được biểu diễn thành các facts/requirements bắt buộc, mỗi fact liên kết về source range đã duyệt. Reviewer gán cho từng claim một nhãn rõ:

- `supported`: được context đưa vào prompt hỗ trợ trực tiếp;
- `contradicted`: context nói ngược;
- `unsupported`: context không đủ căn cứ;
- `not_checkable`: ý kiến, lời chuyển tiếp hoặc claim quá mơ hồ để xác minh.

Ghi thêm citation span/ID nếu có; một claim có thể cần nhiều evidence ranges. Không đếm nhiều paraphrase của cùng một ý thành nhiều facts. Phải lưu quy tắc phân tách claim, người gán nhãn và adjudication; câu phức/điều kiện dễ bất đồng nên giữ ví dụ chuẩn.

## 3. Metrics và định nghĩa vận hành

| Chiều | Đơn vị | Gợi ý chỉ số | Câu hỏi trả lời |
|---|---|---|---|
| Correctness | fact/gold answer | tỷ lệ facts đúng; answer exact/semantic score nếu task ngắn | Có đưa thông tin đúng theo gold không? |
| Completeness | required facts | required-fact recall = facts bắt buộc được trả lời / tổng facts bắt buộc | Bỏ sót điều kiện/ý nào? |
| Faithfulness | answer claims | supported-claim precision = claims supported / claims checkable; unsupported/contradicted rate riêng | Bao nhiêu claim thực sự có căn cứ trong context? |
| Citation correctness | unique claim-citation pair và claim cần nguồn | pair precision; claim-level coverage theo evidence sets đủ điều kiện | Các link citation có hỗ trợ, và mỗi claim có đủ evidence? |
| Answer relevance | câu hỏi + output | rubric 1–5 hoặc pass/fail đã neo ví dụ | Có trả đúng câu hỏi, không lạc đề? |
| Abstention | câu hỏi answerable/unanswerable | confusion matrix, precision/recall/F1 abstain, false-refusal và unsupported-answer rate | Hệ thống biết trả lời khi đủ và dừng khi thiếu? |

Metric cần chốt chính xác đơn vị, mẫu số, cách xử lý nhiều evidence OR/AND, claim không thể kiểm tra, và câu bị từ chối. Không cộng các cột thành một điểm duy nhất trừ khi có trọng số và mục đích utility được nêu trước. BLEU/ROUGE/exact match có thể hỗ trợ tác vụ câu ngắn/format cố định, nhưng không thay việc kiểm tra facts/grounding trong câu trả lời tự do.

**Citation metrics — quy tắc vận hành.** Một assessed pair là `(claim_id, source_range/evidence_id)` duy nhất; trùng link do lặp định dạng chỉ tính một lần. `pair_precision = số unique pairs được chấm là support / tổng unique pairs được chấm`. Pair precision đo chất lượng từng link, không phải độ phủ claim. `claim_coverage = số source-required claims có ít nhất một evidence set đủ hỗ trợ / tổng source-required claims checkable`. Gold annotation biểu diễn evidence set theo AND bên trong một tập nguồn bắt buộc kết hợp (mọi phần đều phải được citation hỗ trợ), OR giữa các tập thay thế. Nếu câu hỏi một claim được hỗ trợ đầy đủ bởi một trong nhiều nguồn độc lập thì các citation đó là OR; nếu claim tổng hợp cần hai passage thì hai citation là AND. Pair precision chấm độc lập từng link theo phần đóng góp đã annotate: citation support khi source range hỗ trợ thành phần/điều kiện mà link đó được gán; citation sai/không liên quan là unsupported pair. Không yêu cầu một pair riêng lẻ chứng minh toàn bộ claim tổng hợp. Claim coverage mới kiểm tra toàn bộ evidence set: đủ mọi nguồn trong một nhóm AND, hoặc đủ một nhóm thay thế trong các nhóm OR.

**Ví dụ tính tay:** (a) Claim X có hai citation A/B và mỗi nguồn độc lập đủ hỗ trợ: 2 supported pairs / 2 assessed = pair precision 1.0; claim coverage 1/1. (b) Claim Y cite A đúng và Z sai: 1/2 = pair precision 0.5; nếu A một mình là evidence set đủ thì coverage 1/1. (c) Claim Z bắt buộc tổng hợp A AND B: cite cả A+B cho 2/2 và coverage 1/1; cite chỉ A cho 1/1 pair precision nhưng coverage 0/1 vì thiếu evidence bắt buộc. Đây là các trường hợp synthetic để khóa công thức.

**Metric rỗng và aggregation:** metric có mẫu số bằng 0 là `null/undefined`, không tự gán 1.0. Ghi số lượng đủ điều kiện và excluded cho từng metric. Ví dụ refusal không có claim/citation: faithfulness và citation precision/coverage là null; không có câu trả lời trên câu answerable thì required-fact completeness/correctness bằng 0 theo rubric, đồng thời tính là false refusal; từ chối đúng trên unanswerable được chấm ở confusion matrix/abstention, không thành câu trả lời “đạt 100%” ở claim metrics. Luôn báo answer/refusal coverage và subgroup counts cạnh metric conditional để lộ phần bị loại.

Trước chạy chính thức, chốt cả `micro` (cộng numerator/denominator trên toàn bộ query đủ điều kiện) và `macro` (tính từng query có mẫu số hợp lệ rồi lấy mean), cùng query IDs được tính mỗi loại; không gộp claim như độc lập cho CI. Với required-fact recall, báo macro trên answerable queries có facts bắt buộc và micro trên tổng required facts. Với pair precision/claim coverage, report micro và macro over eligible answers; riêng câu từ chối/empty vẫn nằm trong refusal/answer-coverage totals. Cách này không thưởng output rỗng nhưng giữ metric claim-level có ý nghĩa.

Citation faithfulness theo nghĩa quá trình dùng nguồn khó suy ra chỉ từ text/log; cần protocol thực nghiệm riêng (ví dụ thay/hoán đổi nguồn và quan sát ảnh hưởng) và không được gắn nhãn là đã đạt chỉ từ citation correctness.
## 4. Answerability và từ chối

Tách hai nhóm trước khi sinh/chấm:

- **Answerable:** gold evidence trong corpus đủ đáp ứng câu hỏi theo scope.
- **Unanswerable:** không có đủ evidence trong corpus, hoặc câu hỏi mơ hồ/ngoài phạm vi theo quy tắc đã định.

Trên answerable, đo false refusal rate (từ chối dù có đủ evidence), answer correctness/completeness/faithfulness. Trên unanswerable, đo unsupported-answer rate (bịa câu có vẻ chắc) và refusal recall. Báo confusion matrix: TP = từ chối đúng câu unanswerable; FP = từ chối nhầm câu answerable; FN = trả lời câu unanswerable; TN = trả lời câu answerable. Định nghĩa “refusal” trước, kể cả câu trả lời dè dặt hoặc trả lời một phần.

Một score threshold cho judge/answerability detector phải tune trên dev; report precision-recall hoặc risk-versus-coverage curve nếu có abstain threshold. Không chọn threshold trên test. Không đưa câu ngoài phạm vi vào metric retrieval relevance denominator theo quy ước M19/M21; nhưng vẫn dùng chúng để đánh giá abstention và scope handling.

## 5. Thiết kế thí nghiệm phân biệt lỗi

Với cùng query, generator, system prompt, output budget, decode settings và metric, so ít nhất:

A. **No-context:** generator nhận câu hỏi nhưng không nhận retrieval context; baseline xem model có trả lời bằng parametric knowledge.

B. **Retrieved-context RAG:** context thật từ pipeline. Đây là cấu hình cần đánh giá end-to-end.

C. **Oracle-context:** dùng evidence gold đã duyệt, cùng context budget/order policy; chẩn đoán trần generation khi retrieval không phải bottleneck.

D. **Context ablations nếu phù hợp:** chỉ context không liên quan, context bị bỏ evidence then chốt, hoặc context mâu thuẫn/thiếu; dùng để kiểm tra khả năng dựa vào nguồn, không trộn vào benchmark tự nhiên.

Interpretation: Retrieved thấp, Oracle cao gợi ý retrieval/context selection là nút thắt; cả hai thấp gợi ý generator/prompt hoặc câu hỏi/answer format; No-context cao nhưng retrieved thấp có thể do context nhiễu/position/cấu hình. Đây là chẩn đoán tương quan theo ablation; muốn kết luận nhân quả phải giữ các biến khác cố định và report paired differences.

Context size/order cần kiểm soát: nghiên cứu 2025 về long-form QA ghi nhận hiệu năng tăng đến khoảng 15 snippets rồi bão hòa/giảm trong miền của họ; con số này không phải mức tối ưu phổ quát. Mỗi project cần đo theo context budget và task của mình, vì thêm passage có thể tăng coverage nhưng cũng thêm nhiễu/chi phí.

## 6. Human review và LLM-as-judge

1. Tạo rubric có định nghĩa, ví dụ positive/negative và quy tắc cho claim điều kiện, số liệu, phủ định, đa nguồn, diễn đạt tương đương.
2. Người gán nhãn không biết model/system arm khi có thể; randomize thứ tự so sánh. Với mẫu trọng yếu/khó, có hai annotator độc lập rồi adjudicate.
3. Báo raw agreement và Cohen's kappa/Krippendorff's alpha phù hợp dạng nhãn; agreement thấp cần sửa rubric, không lấy trung bình che bất đồng.
4. LLM judge có thể chấm nhanh, nhưng phải calibrate trên bộ human-labeled sample tách biệt: confusion matrix/per-class precision-recall, correlation/rank agreement cho score, và breakdown theo answer type. Cố định judge model/revision/prompt/context order; nếu judge thấy model name hoặc answer order thì có nguy cơ bias.
5. Chạy blinded pairwise comparisons bổ sung rubric tuyệt đối nếu cần chọn giữa hai hệ; hoán đổi thứ tự A/B để kiểm tra position bias.
6. Nếu chỉ dùng automated judge chưa được validate bằng người, kết quả ghi “judge proxy”, không ghi như ground truth. CIs phải theo đơn vị query (paired bootstrap hoặc phương pháp phù hợp), không bootstrap claim như thể độc lập nếu các claim cùng một answer.

ARES kết hợp learned judges với human labels/PPI để ước lượng điểm và uncertainty trong thiết lập paper; không mặc định cần tái triển khai ARES đầy đủ cho đề tài. RAGAS/reference-free metrics có thể dùng như diagnostics, song song một tập human-labeled kiểm tra judge validity.

## 7. Dataset schema tối thiểu cho generation evaluation

Mỗi item nên khóa:

- `query_id`, `group_id`, `split`, `answerability`, reason/ambiguity;
- answerable: gold answer, required facts, acceptable alternatives/qualifiers, source IDs/ranges, AND/OR evidence-set semantics;
- unanswerable: lý do thiếu evidence và các near-miss nguồn dễ đánh lừa;
- retrieved context IDs/ranges/order/scores và context token count;
- system prompt/version, generator/provider/model revision, decode params, raw answer, citations;
- claim-level labels, completeness, correctness, citation links, annotator/adjudication;
- judge model/prompt/revision, metric implementation/version, latency/cost, run/config/data hashes.

Gold answers, labels và citation links không nằm trong prompt generation. Dedupe by query group trước split để tránh rò rỉ paraphrase vào test. Tách dev dùng tune prompt/threshold và test khóa trước evaluation cuối.

## 8. Protocol M22 đề xuất (chưa chạy)

- Chưa gọi LLM/API hoặc tải model; chưa có câu nào human-approved. Do đó không có quality score dự án.
- Trước thử nghiệm: đóng RV-01/RV-09/RV-10 tương ứng hoặc giới hạn tuyên bố đúng phần corpus đã được duyệt; định nghĩa answerability và qrels; chọn generator/model budget; khóa split/prompt/metric/hardware.
- Chạy dev trước để debug schema/prompt/judge; test chỉ chạy một lần sau khi protocol và config khóa.
- Lưu mỗi answer/rationale? Lưu raw answer và citations; không yêu cầu model tự khai “đã dùng nguồn nào” làm bằng chứng. Lưu claim annotations độc lập.
- So no-context/retrieved/oracle-context theo paired query. Báo correctness, completeness, faithfulness, citation precision/coverage, abstention matrix và latency/cost riêng, kèm subgroup counts và confidence interval.
- Validate judge bằng human-labeled slice và report disagreement. Nếu chưa đủ labels để ước lượng uncertainty, chỉ ghi descriptive sample, không tuyên bố statistically established gain.

## 9. Quyết định tạm thời

Generation evaluation kế tiếp sau M21; chưa thêm generator vào app hoặc UI. Console pipeline hiện có thể được nối khi data, model, license, budget và evaluation gates được duyệt. Đầu ra phải giữ provenance tới source ranges. Không chọn model qua leaderboard/general impression; kết luận chỉ trên tiếng Việt/corpus/task đã đánh giá.

## Tự kiểm tra

1. Câu đúng nhưng không có trong context có faithful không? Không; correctness và faithfulness là hai chiều.
2. Citation trỏ tài liệu đúng có đủ chứng minh nó hỗ trợ câu? Không; cần đúng đoạn/evidence và claim-citation link.
3. Có đủ retrieval metrics thì kết luận câu trả lời tốt chưa? Chưa; cần generation correctness/completeness/grounding/refusal.
4. Câu unanswerable bị từ chối đúng có nên tính retrieval Recall=0? Không; đánh giá refusal riêng, relevance retrieval null xử lý theo metric contract.
5. LLM judge cho 9/10 có thể làm gold không? Không nếu chưa calibration/human audit; đó là proxy.
6. Oracle-context trả lời tốt nhưng RAG retrieved trả kém gợi ý gì? Retrieval/context selection có thể là bottleneck; cần paired controls để tách nhiễu/order/prompt.

## Nguồn

- Saad-Falcon et al., [ARES: An Automated Evaluation Framework for RAG Systems, NAACL 2024](https://aclanthology.org/2024.naacl-long.20/).
- Es et al., [RAGAS: Automated Evaluation of RAG](https://arxiv.org/abs/2309.15217).
- Niu et al., [RAGTruth: A Hallucination Corpus for Developing Trustworthy RAG Models, ACL 2024](https://aclanthology.org/2024.acl-long.585/).
- Wallat et al., [Correctness is not Faithfulness in RAG Attributions](https://arxiv.org/abs/2412.18004).
- Sorodoc et al., [GaRAGe: A Benchmark with Grounding Annotations for RAG Evaluation, Findings ACL 2025](https://aclanthology.org/2025.findings-acl.875/).
- Vladika & Matthes, [On the Influence of Context Size and Model Choice in RAG Systems, Findings NAACL 2025](https://aclanthology.org/2025.findings-naacl.375/).
- Filice et al., [Generate but Verify: Answering with Faithfulness in RAG-based QA, IJCNLP-AACL 2025](https://aclanthology.org/2025.ijcnlp-long.56/).

## Trạng thái mốc

Đã tổng hợp phương pháp và thiết kế protocol; chưa có generation run hay judge calibration. AC-E01/E03 và AC-M06 vẫn chưa đạt nghiệm thu; 40 câu hiện chưa human-approved. RV-01/RV-09/RV-10 chặn tuyên bố chất lượng corpus; RV-07 còn mở cho theory/evaluation thực nghiệm.