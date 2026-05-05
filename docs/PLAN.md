# GraphRAG với Tech Company Corpus — Kế hoạch tổng quát

## Thông tin dự án

| Mục | Chi tiết |
|---|---|
| Sinh viên | HoQuangHien — AI20K059 |
| Track | Track 3: GraphRAG |
| LLM | OpenAI `gpt-5.4-mini` |
| Graph DB | Neo4j (Docker) |
| Vector DB | ChromaDB (Flat RAG để so sánh) |
| Ngôn ngữ | Python 3.10+ |

---

## Mục tiêu

1. Trích xuất thực thể và quan hệ từ "Tech Company Corpus" thành các bộ ba (Triples).
2. Xây dựng đồ thị tri thức trong Neo4j, trực quan hóa bằng Neo4j Browser.
3. Truy vấn đa bước (Multi-hop, 2-hop) qua Cypher để trả lời câu hỏi phức tạp.
4. So sánh GraphRAG vs Flat RAG trên 20 câu hỏi benchmark.
5. Phân tích chi phí: token usage, thời gian xử lý.

---

## Cấu trúc thư mục

```
├── data/
│   ├── tech_corpus.txt          # 20 đoạn văn về các công ty công nghệ
│   ├── triples.json             # 155 triples đã trích xuất (generated)
│   ├── evaluation_results.json  # Kết quả 20 câu benchmark (generated)
│   └── cost_analysis.json       # Phân tích chi phí (generated)
├── src/
│   ├── extraction.py            # Bước 1: Trích xuất triples từ LLM
│   ├── graph_builder.py         # Bước 2: Đẩy triples vào Neo4j
│   ├── querying.py              # Bước 3: Multi-hop query
│   ├── flat_rag.py              # Bước 4a: Flat RAG với ChromaDB
│   └── evaluation.py            # Bước 4b: Đánh giá 20 câu hỏi
├── tests/
│   ├── test_extraction.py
│   ├── test_graph_builder.py
│   └── test_querying.py
├── screenshots/                 # Ảnh chụp đồ thị từ Neo4j Browser
├── main.py                      # Chạy toàn bộ pipeline
├── requirements.txt
├── .env.example
├── PLAN.md                      # File này
├── SPRINT_1.md
├── SPRINT_2.md
├── SPRINT_3.md
└── SPRINT_4.md
```

---

## Tổng quan 4 Sprint

| Sprint | Tên | Nội dung chính | Deliverable |
|---|---|---|---|
| Sprint 1 | Data & Extraction | Corpus + LLM trích xuất triples | `data/`, `src/extraction.py`, tests |
| Sprint 2 | Graph Construction | Đẩy triples vào Neo4j, trực quan hóa | `src/graph_builder.py`, ảnh chụp Neo4j |
| Sprint 3 | Multi-hop Querying | Cypher 2-hop, textualization, LLM answer | `src/querying.py` |
| Sprint 4 | Evaluation | Flat RAG, 20 câu benchmark, bảng so sánh | `src/flat_rag.py`, `src/evaluation.py` |

---

## Stack kỹ thuật

```
OpenAI API (gpt-5.4-mini)
    ├── Entity & Relation Extraction (Indexing)
    └── Question Answering (cả GraphRAG và Flat RAG)

Neo4j (Docker)
    ├── Graph storage (MERGE nodes + relationships)
    ├── Cypher multi-hop query
    └── Neo4j Browser visualization

ChromaDB
    └── Vector store cho Flat RAG

Python libs: openai, neo4j, chromadb, python-dotenv, pytest
```

---

## Các loại quan hệ (Relation Types)

| Relation | Ví dụ |
|---|---|
| `FOUNDED_BY` | (OpenAI, FOUNDED_BY, Sam Altman) |
| `CEO_OF` | (Sam Altman, CEO_OF, OpenAI) |
| `ACQUIRED` | (Google, ACQUIRED, DeepMind) |
| `DEVELOPED` | (OpenAI, DEVELOPED, ChatGPT) |
| `PARTNERED_WITH` | (Microsoft, PARTNERED_WITH, OpenAI) |
| `INVESTED_IN` | (Microsoft, INVESTED_IN, OpenAI) |
| `LOCATED_IN` | (OpenAI, LOCATED_IN, San Francisco) |
| `FOUNDED_IN` | (Apple, FOUNDED_IN, 1976) |
| `EMPLOYED_BY` | (Sam Altman, EMPLOYED_BY, OpenAI) |
| `COMPETED_WITH` | (OpenAI, COMPETED_WITH, Anthropic) |

---

## Docker command để khởi động Neo4j

```bash
docker run \
  --name neo4j-graphrag \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password123 \
  -d neo4j:latest
```

Truy cập Neo4j Browser: http://localhost:7474

---

## Tiến độ thực tế

| Sprint | Trạng thái | Kết quả |
|---|---|---|
| Sprint 1 | ✅ Hoàn thành | 155 triples từ 20 đoạn, 5/5 tests PASS |
| Sprint 2 | ✅ Hoàn thành | 101 nodes, 141 relationships, ảnh Neo4j Browser |
| Sprint 3 | ✅ Hoàn thành | 2-hop query, 8/8 tests PASS, pure keyword matching |
| Sprint 4 | ✅ Hoàn thành | GraphRAG 10/20 thắng (+35%), $0.0154 vs $0.0090, REPORT.md |

---

## Deliverables nộp bài

- [x] Mã nguồn đầy đủ (`src/`, `tests/`, `main.py`)
- [x] Ảnh chụp đồ thị tri thức: `screenshots/graph_overview.png`
- [x] Bảng so sánh 20 câu hỏi benchmark (Flat RAG vs GraphRAG) — GraphRAG 10/20 wins (+35%)
- [x] Phân tích chi phí token và thời gian — GraphRAG $0.0154 vs FlatRAG $0.0090
