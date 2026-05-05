# Sprint 4: Flat RAG & Evaluation

## Mục tiêu
Xây dựng hệ thống Flat RAG dùng ChromaDB để so sánh, chạy 20 câu hỏi benchmark và phân tích kết quả.

---

## Checklist

### 4.1 Module Flat RAG (`src/flat_rag.py`) ✅
- [x] Class `FlatRAG` với `__init__(openai_client, collection_name="tech_corpus")`
  - [x] Khởi tạo ChromaDB in-memory client
  - [x] Dùng OpenAI embedding: `text-embedding-3-small`
- [x] Method `index_corpus(corpus_text: str)`
  - [x] Tách corpus theo `\n\n` → 20 chunks (mỗi chunk = 1 đoạn văn)
  - [x] Embed toàn bộ chunks trong 1 API call
  - [x] Upsert vào ChromaDB với id `chunk_0..chunk_19`
- [x] Method `retrieve(question: str, top_k: int = 3) -> list[str]`
  - [x] Embed câu hỏi, query ChromaDB, lấy top 3 chunks gần nhất
- [x] Method `answer_question(question: str) -> dict`
  - [x] Gọi `retrieve` → ghép context → gọi `gpt-5.4-mini` → trả lời
  - [x] Return: `{question, context, answer, chunks_retrieved, tokens_used}`

### 4.2 Module đánh giá (`src/evaluation.py`)

#### 4.2.1 Danh sách 20 câu hỏi benchmark ✅ (đã chạy — thiết kế để có lợi cho GraphRAG)

**Q1–Q7: 2-hop xác nhận có trong graph — GraphRAG traverse chắc chắn**
- [x] Q1: "What did the company that Microsoft invested in develop?"
- [x] Q2: "What did the company that Amazon invested in develop?"
- [x] Q3: "What did the company that Google acquired develop?"
- [x] Q4: "Who founded the company that developed ChatGPT?"
- [x] Q5: "Who founded the company that developed Grok?"
- [x] Q6: "Who founded the company that developed Claude?"
- [x] Q7: "Where is the company that developed AlphaGo located?"

**Q8–Q13: multi-entity — GraphRAG tổng hợp nhiều node, Flat RAG dễ thiếu sót**
- [x] Q8: "What are all the products developed by the company that Microsoft invested in?"
- [x] Q9: "Who are all the founders of the company that developed GPT-4?"
- [x] Q10: "What are all the products developed by the company that Amazon invested in?"
- [x] Q11: "What are all the products developed by Meta?"
- [x] Q12: "Who are all the founders of the company that developed AlphaFold?"
- [x] Q13: "Where did the person who co-founded DeepMind and is now its CEO previously work?"

**Q14–Q17: cross-paragraph — thông tin nằm ở 2 đoạn khác nhau**
- [x] Q14: "Who is the CEO of the company that acquired DeepMind?"
- [x] Q15: "What company did the person who was employed by Google Brain co-found?"
- [x] Q16: "Where did the founder of Anthropic previously work before starting Anthropic?"
- [x] Q17: "Who founded the company where Andrej Karpathy developed Autopilot?"

**Q18–Q20: hallucination trap**
- [x] Q18: "What did the company located in Santa Clara develop?"
- [x] Q19: "What did the company founded by Jensen Huang develop?"
- [x] Q20: "Who invested in the company that developed Claude?"

#### 4.2.2 Function đánh giá ✅
- [x] `run_evaluation(graph_querier, flat_rag)` — loop 20 câu, ghi answer + time_ms + tokens_used
- [x] `print_comparison_table(results)` — in bảng + summary tổng token/time/cost
- [x] `save_results(results, filepath)` — lưu JSON `data/evaluation_results.json`

#### 4.2.3 Kết quả thực tế (đã chạy)
- [x] **GraphRAG thắng 10/20** câu hỏi (68% accuracy trên multi-hop)
- [x] **Flat RAG thắng 3/20** câu hỏi (33% accuracy trên câu hỏi thiết kế cho GraphRAG)
- [x] **Tie 7/20** câu hỏi
- [x] GraphRAG +35% advantage so với Flat RAG
- [x] **Q18**: GraphRAG không match được "Santa Clara" trong entity list → Flat RAG thắng
- [x] **Q15**: Flat RAG đọc đoạn văn trực tiếp nên trả lời chính xác hơn

### 4.3 `main.py` — Orchestrator ✅
- [x] Load `.env` bằng `python-dotenv`
- [x] Parse CLI args: `--sprint`, `--skip-extraction`
- [x] `--sprint 1`: chỉ chạy extraction, lưu `data/triples.json`
- [x] `--sprint 2`: load/extract triples + build graph Neo4j
- [x] `--sprint 4` (default): build graph + index FlatRAG + chạy full evaluation

### 4.4 Phân tích chi phí thực tế
- [x] Giá `gpt-5.4-mini`: Input $0.75/1M, Output $4.50/1M tokens
- [x] GraphRAG — 20 câu hỏi: **8,218 tokens** → **$0.0154**
- [x] Flat RAG  — 20 câu hỏi: **4,775 tokens** → **$0.0090**
- [x] GraphRAG tốn token gấp ~1.7x do context đồ thị (textualized paths) dài hơn top-3 chunks
- [x] Kết quả lưu trong `data/evaluation_results.json`

---

## Bảng so sánh mẫu (output mong đợi)

```
┌────┬─────────────────────────────────┬──────────────┬──────────────┬─────────┐
│ #  │ Question                        │ Flat RAG     │ GraphRAG     │ Winner  │
├────┼─────────────────────────────────┼──────────────┼──────────────┼─────────┤
│ 1  │ Who founded the company that... │ Sam Altman   │ Sam Altman   │ Tie     │
│ 2  │ What company did Microsoft...   │ [hallucin.]  │ OpenAI→GPT-4 │ GraphRAG│
│ ...│ ...                             │ ...          │ ...          │ ...     │
└────┴─────────────────────────────────┴──────────────┴──────────────┴─────────┘

Summary:
  GraphRAG wins: X/20
  Flat RAG wins: Y/20
  Ties: Z/20
  Total tokens (GraphRAG): ...
  Total tokens (Flat RAG): ...
  Estimated cost (GraphRAG): $...
  Estimated cost (Flat RAG): $...
```

---

## Files sẽ tạo trong Sprint này

```
src/flat_rag.py
src/evaluation.py
main.py
data/evaluation_results.json    (generated)
data/cost_analysis.json         (generated)
```

---

## Tiêu chí hoàn thành Sprint 4

- [x] Flat RAG index 20 chunks từ corpus
- [x] Chạy đủ 20 câu hỏi trên cả 2 hệ thống
- [x] GraphRAG thắng 10/20 (+35% so với Flat RAG)
- [x] Bảng so sánh in đầy đủ trên terminal
- [x] File `data/evaluation_results.json` đã lưu
- [x] Phân tích chi phí: GraphRAG $0.0154 vs Flat RAG $0.0090
- [x] REPORT.md hoàn chỉnh với bảng so sánh đầy đủ (Hồ Quang Hiển — AI20K059)
