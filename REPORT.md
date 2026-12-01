# Báo cáo Lab Day 17 — Agent Knowledge Base

**Họ tên:** Trần Thị Nhài · **MSSV:** 2A202603911 · **Provider / model:** `LLM_PROVIDER=openai` (gateway llmgate.app), `MODEL_STRONG=claude-sonnet-5-5`, `MODEL_FAST=gpt-6-luna`

## 0. Đọc repo

1. *Vì sao benchmark công bằng? Token của thread song song cộng vào đâu?* Mọi hệ thống dùng chung `llm.chat()` (cùng model, `max_tokens`) và chung `generate()` + `ANSWER_SYSTEM`; chỉ ngữ cảnh khác. Cache hit vẫn tính latency gốc; `run_one()` reset bộ đếm nên token judge không bị tính. Token của worker trong `pmap` được `_merge()` cộng vào bộ đếm của thread gọi.
2. *Metadata; `prev/next`, `links`, `symbols` dùng ở đâu?* `url, title, section, prev, next, links, symbols` (+ `slug` từ tên file): breadcrumb (P2), `follow_links` (P3), near-duplicate khác section (P4), cạnh `IN_SECTION/NEXT/LINKS_TO/MENTIONS/MEMBER_OF` (P5). *Đã sửa `read_page` lấy slug bằng `Path.stem` cho Windows.*
3. *Loại câu hỏi; flat thua ở đâu?* single_hop 13, multi_hop 4, cross_component 3, aggregation 2, unanswerable 2, conflict 1. Dự đoán flat thua ở conflict (top-6 chỉ lấy một phía), multi_hop/cross_component (cần ≥ 2 trang, cặp timeline js/react chiếm chỗ) và aggregation (chunk chỉ chứa một phần).

## 1. Khám phá corpus

| Section | Số trang | Section | Số trang |
|---|---|---|---|
| timeline-js | 24 | best-practices | 7 |
| timeline-react | 21 | integrations | 6 |
| examples | 13 | about | 5 |
| features | 12 | graph-nexus | 3 |
| installing | 10 | site | 1 |
| basics | 8 | **Tổng** | **110** |

Dài nhất `timeline-js-api` 41 246 ký tự, ngắn nhất `examples-teammessages` 105 (trung vị 2 836). 17 cặp gần trùng (Jaccard shingle-5 ≥ 0,5), 16 cặp khác section — đều `timeline-js-*` ↔ `timeline-react-*`. Top symbol: `Chart.load` (12 trang), `Chart.layout` (10), `Chart.foreground` (8); chỉ 34/110 trang có symbol.

Chunk-level retrieval khó vì: **trùng lặp** (45/110 trang là timeline js/react, Jaccard 0,52–0,98 → hai bản chiếm chỗ nhau trong top-k, khó phân biệt q14); **thông tin rải nhiều trang** ("map mode" ở 16 trang, "combo" 15, "PDF" 12); **mâu thuẫn** (`features-pdf-export` "built into Nexus… nothing extra to install" vs `about-security`, `third-party-libraries` "requires PDFKit"); **độ dài lệch** (trang API bị cắt nhiều chunk, trang `examples-*` gần rỗng).

## 2. Chunking, BM25, flat RAG

BM25 top-6 trên 23 câu có gold (không gọi LLM). Ô: tỉ lệ gold lấy được · `r` = hạng gold đầu tiên. Hai cột cuối là ablation của `heading`.

| Câu (loại) | Gold page | `fixed` | `heading` | − breadcrumb | − camelCase |
|---|---|---|---|---|---|
| q01 (single_hop) | integrations-webgl | đủ r1 | đủ r1 | đủ r1 | đủ r1 |
| q06 (multi_hop) | self-links, graph-centrality | đủ r2 | đủ r1 | đủ r1 | đủ r1 |
| q07 (aggregation) | graph-centrality | đủ r1 | đủ r2 | đủ r3 | đủ r1 |
| q10 (cross_component) | 3d-view, map-mode | 50% r3 | 50% r1 | 50% r5 | đủ r2 |
| q11 (conflict) | pdf-export, security, third-party-libraries | 67% r2 | đủ r1 | đủ r1 | đủ r1 |
| q13 (single_hop) | timeline-js-migration | đủ r2 | đủ r1 | đủ r1 | đủ r1 |
| q18 (multi_hop) | deprecation-process, installing-upgrading | 50% r2 | 50% r4 | 50% r3 | 50% r4 |
| **23 câu**: hit@6 · đủ gold · recall · số trang/top-6 | | 23 · 19 · 0,92 · 3,7 | 23 · 20 · 0,93 · 3,4 | 23 · 20 · 0,93 · 3,8 | 23 · 21 · 0,96 · 3,3 |

Breadcrumb đưa tiêu đề trang và H2/H3 vào chính văn bản chunk, nên chunk ngắn vẫn mang tên tính năng để BM25 khớp (q11: chunk `PDF Export > Introduction` chỉ có ở `heading`, câu duy nhất heading lấy thêm gold 2/3 → 3/3; bỏ breadcrumb thì q10 tụt r1 → r5). Tokenizer tách camelCase/dotted (`GraphNexus.webGLSupport` → `web`, `gl`, `support`) để câu hỏi từ thường khớp tên API; tuy nhiên bản *không* tách lại nhỉnh hơn (đủ gold 21 vs 20, recall 0,96 vs 0,93), có thể vì tách camelCase làm trang API nhiều symbol sinh token chung chung (`chart`, `view`, `map`) chen vào top-6. Chỉ chênh một câu nên chưa kết luận chắc.

## 3. Agentic loop

`max_steps=4`, judge `gpt-6-luna`, thử 10 câu (q01 q06 q09 q10 q11 q14 q17 q18 q23 q24).

| Câu | Số bước | Chuỗi hành động | Dừng vì |
|---|---|---|---|
| q01 (dừng ngay bước 1) | 1 | search(q) → answer | `answer` (sufficient=True) |
| (phải `follow_links`) | – | không xuất hiện trong 10 câu: judge chỉ chọn `search`/`answer` | – |
| q24 (unanswerable) | 3 | search(q) → 3× search gần trùng ("…license price/pricing/cost…") | `stuck`, sufficient=False; trả lời "The documentation does not cover this." |

Trong 10 câu thử, 9/9 câu có gold dừng ở bước 1, kể cả khi thiếu gold (q09, q10, q11, q18); q11 agentic lấy 2/3 gold so với flat 3/3 (search ban đầu k=4 < 6). Trên đủ 25 câu benchmark (trace đọc lại từ cache): 20/23 câu có gold dừng ở bước 1; `follow_links` 0 lần, `open_page` 1 lần (q02: `open_page(integrations-webgl)` → search → answer, 3 bước); q07 dùng 3 lần search rồi answer (4 bước — đây là câu agentic hơn flat, 1 vs 0,5); q24, q25 đều dừng `stuck`.

Chi phí (10 câu thử, agentic / flat): 2,2 / 1,0 lời gọi LLM · token vào 2 432 / 1 796 (~1,35×) · token ra 322 / 195 · ngữ cảnh đưa generator 653 / 974 token · 0,0051 / 0,0055 USD/câu; benchmark 25 câu: 2,4 lời gọi/câu. Tiền gần ngang vì judge chạy model fast rẻ; thời gian LLM 42,7 / 3,5 s chủ yếu do `gpt-6-luna` trên gateway chậm. Vì judge thường dừng sớm, agentic gần như là flat cộng một lời gọi judge, chỉ lợi khi judge chịu tìm thêm (q07).

## 4. Compiled wiki

110 trang → 22 bài (mọi bài có mục Conflicts, 11–78 trích dẫn `[slug]`/bài); 16 trang near-duplicate bị loại khỏi facts.

- **CONFLICT** (`data/wiki/export.md`): *"PDF export requires no additional dependency" [graph-nexus-features-pdf-export] vs "PDF export uses PDFKit and can also use SVG-to-PDFKit" [graph-nexus-integrations-third-party-libraries]*. **Kiểm tra trang gốc: đúng** — `pdf-export`: *"The PDF writer is built into Nexus, so there is nothing extra to install"*; `third-party-libraries`: *"PDF export uses PDFKit…"*; `about-security`: *"requires importing PDFKit… as third-party plugins"*.
- **Lint**: 9 dòng CONFLICT, chỉ ~2/9 thật — PDF và có thể obfuscation (`about-security` "obfuscated and minified" vs `timeline-js-obfuscation-requirements` "readable ES-module source"); recall 1/1 trên mâu thuẫn đã biết. Báo thừa do lint bắt cả chữ "conflicts" thường, fact nguyên tử mất điều kiện (lõi vs tính năng tuỳ chọn), model coi "khác" là "mâu thuẫn" (2 dòng timeline lấy hai vế từ cùng trang) → CONFLICT do LLM sinh chỉ là gợi ý cần kiểm tra tay.
- **Chi phí index**: 122 lời gọi (100 fast + 22 strong; 10 trang đã có ghi chú từ lần chạy thử), 315 796 / 87 049 token, **0,86 USD** (giá niêm yết).

## 5. Knowledge graph

**1 006 node, 3 973 cạnh**, 837 triple LLM. Index: 110 lời gọi strong, 514 890 / 59 720 token, **1,63 USD**.

| Loại node / quan hệ | Số lượng | Lớp |
|---|---|---|
| Node Page 110 · Section 11 · Symbol 266 · Object 11 | 398 | deterministic |
| Node Feature 144 · Option 136 · Value 106 · Method 73 · Library 44 · Component 40 · Event 35 · Mode 30 | 608 | llm |
| MENTIONS 434 · LINKS_TO 347 · MEMBER_OF 256 · IN_SECTION 110 · NEXT 95 | 1 242 | deterministic |
| CONFIGURED_BY 205 · REQUIRES 182 · PART_OF 172 · DEFAULT_IS 104 · ALTERNATIVE_TO 69 · IGNORES 41 · INCOMPATIBLE_WITH 32 · REPLACED_BY 32 | 837 | llm |
| MENTIONED_IN 1 134 · RELATED 760 | 1 894 | derived |

- Triple bị loại: 2/839 sai ontology (0,2%: `IGNORED`, `USES`), 0% sai evidence; nhưng 152/837 (18%) chỉ qua `evidence_ok` nhờ khớp ≥ 70% từ.
- 3 triple hữu ích: `degrees -[IGNORES]-> selfLinks` (*"The degrees function doesn't count self links"* — trả lời thẳng q06); `map mode -[INCOMPATIBLE_WITH]-> combo().open` (*"You can't open combos in map mode"* — q09); `3D view -[CONFIGURED_BY]-> view3d` (nối tính năng với đúng option API).
- Triple sai lọt lưới: `Markers -[CONFIGURED_BY]-> markers` [timeline-react-markers], evidence *"Pass markers through the Timeline `markers` prop."* — sau `canon()` hai đầu cùng một node → cạnh tự nối (graph có 4 cạnh kiểu này). Lọt vì bộ lọc chỉ kiểm tra relation thuộc ontology và câu trích có trên trang, không kiểm tra câu trích có ủng hộ quan hệ, không loại head = tail.

## 6. GraphRAG

| Câu | gold top-6 flat | graph cut-off 40: node / cạnh · gold | không cut-off: node / cạnh · gold |
|---|---|---|---|
| q11 (conflict) | 3/3 | 152 / 346 · 3/3 | 282 / 789 · 3/3 |
| q10 (cross_component) | 1/2 | 282 / 661 · 2/2 | 668 / 2 002 · 2/2 |
| q13 (single_hop) | 1/1 | 226 / 553 · **0/1** | 286 / 670 · 0/1 |

- **q11**: seeds `ent:pdf export`, `ent:nexus` + 3 trang BM25 (`third-party-libraries`, `about-security`, `architecture`); subgraph 152 node chứa đủ 3 gold. 6 trang đưa generator: **pdf-export**, chart-export, installing-…-webpack, installing-graph-nexus-and-typescript, **about-security**, **third-party-libraries** (3/3 gold). Top-6 của flat: **third-party-libraries**, **about-security**, architecture, graph-nexus, chart-export, **pdf-export** (cũng 3/3) — graph thay 2 trang tổng quát (architecture, graph-nexus) bằng 2 trang cài đặt (webpack, typescript), vì fact đứng đầu là `PDF export -[PART_OF]-> Nexus` từ các trang cài đặt ("includes extra dependencies for map mode and PDF export"). 40/40 fact là cạnh llm nhưng không fact nào mang phía "built in, nothing extra to install"; câu trả lời *"Yes, but only if you use PDF export…"* chọn một phía, không nêu mâu thuẫn (flat cũng vậy).
- **Bỏ hub cut-off**: subgraph tăng 1,3–2,4× nhưng với q11, q10 ngữ cảnh đưa generator và câu trả lời giống hệt; q13 đổi vài trang, vẫn 0/1. → Cut-off chủ yếu giảm nhiễu và kích thước subgraph; ngữ cảnh cuối ổn định nhờ xếp hạng fact + `MAX_FACTS`.
- **q13**: BM25 đã seed đúng `timeline-js-migration` nhưng `textualize` xếp trang theo số fact nên đánh rơi nó; triple đảo chiều `lens -[REPLACED_BY]-> closed groups` lọt vào ngữ cảnh và câu trả lời nói sai rằng tài liệu không liệt kê API bị xoá. Graph giúp q10 (triple `map mode -[INCOMPATIBLE_WITH]-> view3d` đứng đầu, 2/2 gold vs flat 1/2) nhưng hại q13.
- Đã sửa `seeds` (bỏ nhãn ngắn nằm trong nhãn dài đã khớp, theo Hint 1): subgraph trung bình 265 → 245 node, q13 405 → 226; gold tìm được không đổi (27/34).

## 7. Benchmark

6 hệ thống × 25 câu, 0 lỗi (`out/benchmark.md`). *Cost/q đo được của wiki/graph/hybrid bị gateway thổi phồng — xem câu 3.*

| system | accuracy | gold-page recall | latency (s) | LLM calls | tokens in / out | cost / q (USD) | errors |
|---|---|---|---|---|---|---|---|
| closed_book | 14% | 0% | 6.41 | 1.0 | 224 / 479 | 0.0052 | 0 |
| flat | 90% | 93% | 3.96 | 1.0 | 1772 / 200 | 0.0055 | 0 |
| agentic | 94% | 92% | 132.47 | 2.4 | 3636 / 326 | 0.0062 | 0 |
| wiki | 90% | 91% | 351.27 | 1.0 | 6561 / 83 | 0.0139 | 0 |
| graph | 84% | 83% | 309.79 | 1.0 | 7418 / 150 | 0.0163 | 0 |
| hybrid | 92% | 98% | 350.60 | 1.0 | 7927 / 114 | 0.0170 | 0 |

| type | flat | agentic | wiki | graph | hybrid |
|---|---|---|---|---|---|
| single_hop (13) | 96% | **100%** | 92% | 88% | 96% |
| multi_hop (4) | 88% | 88% | **100%** | 88% | 88% |
| cross_component (3) | 83% | 83% | 67% | 67% | **100%** |
| aggregation (2) | 75% | **100%** | 75% | 75% | 75% |
| conflict (1) | 50% | 50% | **100%** | 50% | 50% |
| unanswerable (2) | 100% | 100% | 100% | 100% | 100% |

Nhóm multi_hop + cross_component + conflict (8 câu): flat 81%, agentic 81%, wiki 88%, graph 75% (−6), hybrid 88% (+6) — dưới ngưỡng +15.

1. **Thắng theo loại câu:** mỗi loại một hệ thống thắng, không ai thắng toàn diện; dự đoán ở mục 0 đúng một phần. Đúng ở *conflict* — chỉ wiki được 1 ở q11 nhờ dòng `CONFLICT:` biên dịch sẵn (các hệ thống khác 0,5, chọn một phía); *cross_component* — hybrid 100% (q14: hybrid 1 vs flat 0,5; graph đơn thuần 0 ở q13/q14 vì đánh rơi trang seed, hybrid bù bằng chunk BM25), nhưng điểm 0,5 của flat q14 có thể do judge khắt khe như ca agentic q14 ở câu 4; *aggregation* — agentic 100% (q07: chạy 4 bước, đọc 5 trang, đủ các độ đo centrality; flat 0,5). Sai một phần ở *multi_hop*: flat 88% ngang agentic/graph/hybrid, chỉ wiki hơn một câu (q18, có ý "major release khoảng mỗi năm"). Mọi chênh lệch chỉ 1 câu/loại.
2. **Recall và accuracy:** recall = 1 mà điểm < 1 ở flat q07, q11, q14, q22 và agentic q14 (thiếu một ý, hoặc q11 chọn một phía); recall 0,5 mà vẫn 1 điểm ở q09, q10 (một trang gold đã đủ). Ca rõ nhất: **wiki q09** recall 1 nhưng 0 điểm (*"The documentation does not cover this."*) — recall của wiki đếm slug được *trích* trong bài wiki, nên fact "open combos bị đóng khi sang map mode" mất lúc biên dịch mà recall vẫn đủ; ngược lại wiki q11 = 1 nhờ dòng `CONFLICT:` dù các hệ thống khác cùng recall 1 chỉ 0,5. → Recall là điều kiện cần nhưng không đủ: có đúng trang chưa chắc generator dùng đúng và đủ ý (và với wiki, recall còn không đảm bảo fact còn giữ được).
3. **Hoà vốn:** N\* = chi phí index ÷ (cost/q flat − cost/q hệ thống). Lưu ý: wiki/graph/hybrid chạy lúc gateway nghẽn và bị tính thêm ~4K token vào/lời gọi so với flat (token vào − context thật: flat ~820, wiki ~4 700, graph ~4 900, hybrid ~5 300), nên cost/q đo được bị thổi phồng. Dùng `context_tokens` (không phụ thuộc gateway): ngữ cảnh wiki 1 851, graph 2 483, hybrid 2 642 so với flat 953 token (≈ 1,9–2,8×); sau khi trừ phần dư, cost/q ước tính wiki ≈ 0,0061, graph/hybrid ≈ 0,0081 so với flat 0,0055 USD. Mỗi câu vẫn đắt hơn flat → mẫu số âm → **không bao giờ hoà vốn về tiền**, dù index chỉ 0,86 (wiki) / 1,63 USD (graph). Index chỉ đáng vì việc flat không làm được: wiki phát hiện mâu thuẫn ngay lúc index (q11), không phải vì tiết kiệm token lúc hỏi.
4. **Kiểm tra tay 5 câu:** đồng ý với judge **4/5** (agentic q02 = 1, flat q12 = 1, flat q18 = 0,5, flat q25 = 1 qua shortcut). Lệch ở agentic q14: judge 0,5, tôi chấm 1 — câu trả lời đủ hai ý, còn danh sách API bị xoá mà judge gọi là "unverified" thực ra có trên `timeline-react-migration` (dòng 34–36). Judge cùng model với generator có thể tự ưu tiên câu trả lời của mình hoặc câu dài (Zheng 2023; Panickssery 2024); ở 5 câu này không thấy — ngược lại judge hơi khắt khe. Mẫu 5 câu nên 80% chỉ để tham khảo.
5. **Bootstrap 95% CI (so với flat):** agentic +4 [+0, +10], hybrid +2 [−4, +8], wiki +0 [−12, +10], graph −6 [−16, +2] — đều chứa 0; chỉ closed_book −76 [−88, −66] có ý nghĩa. → Với 25 câu, chưa đủ bằng chứng hệ thống RAG nào hơn flat; chỉ khẳng định được retrieval nào cũng vượt xa closed-book. Một câu = 4 điểm %, nên phân biệt chênh lệch vài điểm % cần bộ câu cỡ hàng trăm.

**Giới hạn:** 25 câu (conflict chỉ 1 câu), một lần chạy, generator không cố định đầu ra; judge cùng model với generator, kiểm tra tay 5 câu; giá niêm yết (models.dev, 01/12/2026), không phải giá gateway; gateway làm nhiễu **latency** (250–1 150 s/lời gọi, lỗi 503, chạy lại benchmark 2 lần) và **token** (chèn thêm ~4K token/lời gọi trong giai đoạn nghẽn, nên các hệ thống chạy ở thời điểm khác nhau bị tính khác nhau) → so sánh nên dựa vào số lời gọi và `context_tokens`; recall của wiki đo slug được trích, không phải trang thật sự đọc.

## 8. Khuyến nghị

> *"Với một bộ tài liệu SDK thật của công ty, tôi sẽ chọn **flat RAG (heading chunks + BM25) làm mặc định, cộng wiki compile chạy định kỳ như công cụ lint mâu thuẫn tài liệu** vì flat đạt 90% với 1 lời gọi và ngữ cảnh nhỏ nhất, không hệ thống nào hơn nó có ý nghĩa thống kê, còn wiki/graph cần ngữ cảnh lớn gấp ~1,9–2,8 lần mỗi câu cộng chi phí index nên không bao giờ hoà vốn."*

Tài liệu SDK dùng đúng tên API trong câu hỏi nên BM25 + breadcrumb đã lấy ít nhất một trang gold cho 23/23 câu (mục 2). Giá trị riêng của wiki là phát hiện mâu thuẫn lúc index (q11) — dùng để báo người viết tài liệu sửa, nhưng phải kiểm tra tay vì chỉ ~2/9 dòng CONFLICT là thật (mục 4). Không dùng graph làm mặc định: triple đảo chiều lọt bộ lọc evidence và làm sai q13 (mục 5–6). Sẽ xem lại nếu bộ câu hỏi thật có nhiều câu cross_component (hybrid 100%) hoặc benchmark lớn hơn cho thấy khác biệt có ý nghĩa.

## 9. Bonus 

### 9.1 Global summaries (GraphRAG global search) — `kb/global_rag.py`

Louvain (`networkx`, seed 0) trên đồ thị trang–trang của cạnh `RELATED` → **7 cộng đồng** (32, 18, 16, 14, 5, 2, 2 trang; phủ 89/110 trang — 21 trang không có cạnh RELATED). Mỗi cộng đồng: facts của các trang (`page_notes.json`, ≤ 8 fact/trang) → model strong viết một "community report" (chủ đề, key facts giữ đủ danh sách, mâu thuẫn). Trả lời: BM25 chọn top-3 report → `generate()` dùng chung. Index: **7 lời gọi, 47 198 / 11 427 token, 0,21 USD** (wiki 0,86, graph 1,63).

| Câu | flat | agentic | wiki | graph | hybrid | **global** | ngữ cảnh global (token) |
|---|---|---|---|---|---|---|---|
| q07 (aggregation) | 0,5 | 1,0 | 0,5 | 0,5 | 0,5 | **1,0** | 5 318 |
| q21 (aggregation) | 1,0 | 1,0 | 1,0 | 1,0 | 1,0 | **0,0** | 4 180 |
| q11 (conflict) | 0,5 | 0,5 | 1,0 | 0,5 | 0,5 | **0,5** | 4 669 |

- **q07 thắng:** cộng đồng C5 chỉ có 2 trang (`graph-centrality`, `examples-centrality`), report liệt kê đủ 5 độ đo và độ đo nào xét hướng cạnh → global là hệ thống thứ hai (sau agentic) đạt 1.
- **q21 thua:** trang `integrations-webgl` thuộc cộng đồng lớn C1 (18 trang); ghi chú của trang có danh sách ngôn ngữ (*"Bangla/Bengali, Burmese, Gujarati, Hindi…"*) nhưng report C1 làm mất danh sách đó dù prompt yêu cầu giữ đủ liệt kê → câu trả lời "The documentation does not cover this.".
- **q11:** top-3 có cả C2 (chứa PDFKit) và C6 (chứa "built in") nhưng generator vẫn chọn một phía (*"No… built into Nexus"*) — ngược với các hệ thống khác (chọn PDFKit).
- Nhận xét: global search hợp với câu hỏi về một chủ đề gọn trong một cộng đồng nhỏ (q07), nhưng tóm tắt cộng đồng lớn làm mất chi tiết liệt kê (q21); trên 2 câu aggregation được 50% so với flat 75%, agentic 100%. Chỉ 2–3 câu nên chỉ mang tính minh hoạ.
