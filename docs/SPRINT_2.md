# Sprint 2: Graph Construction (Neo4j)

## Mục tiêu
Đẩy toàn bộ triples từ Sprint 1 vào Neo4j, xây dựng đồ thị tri thức và trực quan hóa bằng Neo4j Browser.

---

## Checklist

### 2.1 Khởi động Neo4j bằng Docker
- [ ] Chạy lệnh Docker khởi động Neo4j container
  ```bash
  docker run --name neo4j-graphrag \
    -p 7474:7474 -p 7687:7687 \
    -e NEO4J_AUTH=neo4j/password123 \
    -d neo4j:latest
  ```
- [ ] Kiểm tra container chạy: `docker ps`
- [ ] Truy cập Neo4j Browser tại `http://localhost:7474`
- [ ] Màn hình "Connect to instance" hiện ra, điền:
  - **Protocol:** `neo4j://` (giữ nguyên)
  - **Connection URL:** `localhost:7687` (giữ nguyên)
  - **Database user:** `neo4j`
  - **Password:** `password123`
- [ ] Nhấn **Connect**

### 2.2 Module xây dựng đồ thị (`src/graph_builder.py`)
- [ ] Class `GraphBuilder` với `__init__(uri, user, password)`
  - [ ] Kết nối Neo4j driver, kiểm tra connectivity
  - [ ] Method `close()` đóng kết nối
- [ ] Method `clear_graph()`
  - [ ] Xóa toàn bộ nodes và relationships: `MATCH (n) DETACH DELETE n`
- [ ] Method `build_graph(triples: list[dict])`
  - [ ] Loop qua từng triple `(subject, relation, object)`
  - [ ] Dùng `MERGE` để tạo/cập nhật node subject
  - [ ] Dùng `MERGE` để tạo/cập nhật node object
  - [ ] Dùng `MERGE` để tạo relationship giữa 2 nodes
  - [ ] Batch insert (mỗi batch 50 triples) để tránh timeout
- [ ] Method `get_stats() -> dict`
  - [ ] Đếm số nodes: `MATCH (n) RETURN count(n)`
  - [ ] Đếm số relationships: `MATCH ()-[r]->() RETURN count(r)`
  - [ ] Return `{"nodes": int, "relationships": int}`
- [ ] Method `get_neighbors(entity: str, hops: int = 1) -> list[dict]`
  - [ ] Cypher query lấy neighbors trong phạm vi `hops`
  - [ ] Return list các triples tìm được

### 2.3 Cypher queries quan trọng
- [ ] Query MERGE node:
  ```cypher
  MERGE (n:Entity {name: $name})
  RETURN n
  ```
- [ ] Query MERGE relationship:
  ```cypher
  MATCH (a:Entity {name: $subject})
  MATCH (b:Entity {name: $object})
  MERGE (a)-[r:RELATION {type: $relation}]->(b)
  RETURN r
  ```
- [ ] Query 3-hop neighbors (dùng f-string vì Cypher không nhận parameter cho số hop):
  ```cypher
  MATCH path = (start:Entity {name: $entity})-[*1..3]-(neighbor)
  RETURN start.name AS source,
         [r IN relationships(path) | r.type] AS relations,
         neighbor.name AS target
  LIMIT 100
  ```

### 2.4 Deduplication (khử trùng lặp)
- [ ] Kiểm tra `MERGE` hoạt động đúng: insert cùng triple 2 lần chỉ tạo 1 relationship
- [ ] Normalize entity names: trim whitespace, title case
- [ ] Bỏ qua triples có subject hoặc object rỗng

### 2.5 Unit tests (`tests/test_graph_builder.py`)
- [ ] Test `build_graph` với mock Neo4j driver
  - [ ] Kiểm tra số lần gọi MERGE đúng với số triples
- [ ] Test `clear_graph` gọi đúng Cypher DELETE
- [ ] Test `get_stats` trả về dict với keys đúng
- [ ] Test deduplication: 2 triples giống nhau → chỉ 1 MERGE call cho relationship
- [ ] Test xử lý triple có entity rỗng (bỏ qua, không crash)
- [ ] Tất cả tests PASS: `pytest tests/test_graph_builder.py -v`

### 2.6 Trực quan hóa Neo4j Browser
- [ ] Chạy `python main.py --sprint 2` để đẩy dữ liệu vào Neo4j
- [ ] Mở Neo4j Browser, chạy: `MATCH (n)-[r]->(m) RETURN n, r, m LIMIT 100`
- [ ] Chụp ảnh màn hình đồ thị, lưu vào `screenshots/graph_overview.png`
- [ ] Chạy query tìm OpenAI và các nodes liên quan, chụp ảnh thêm

---

## Cypher mẫu để khám phá đồ thị

```cypher
-- Xem toàn bộ đồ thị (tối đa 100 nodes)
MATCH (n)-[r]->(m) RETURN n, r, m LIMIT 100

-- Tìm tất cả quan hệ của OpenAI
MATCH (n {name: "OpenAI"})-[r]-(m) RETURN n, r, m

-- Đếm nodes theo loại quan hệ
MATCH ()-[r]->() RETURN r.type, count(r) ORDER BY count(r) DESC

-- Tìm các công ty được Microsoft đầu tư
MATCH (ms {name: "Microsoft"})-[r {type: "INVESTED_IN"}]->(target)
RETURN target.name
```

---

## Files sẽ tạo trong Sprint này

```
src/graph_builder.py
tests/test_graph_builder.py
screenshots/graph_overview.png     (chụp tay từ Browser)
```

---

## Tiêu chí hoàn thành Sprint 2

- [ ] Neo4j Docker container chạy ổn định
- [x] Đồ thị có 101 nodes và 141 relationships (đã đạt)
- [ ] Không có node trùng lặp (MERGE hoạt động đúng)
- [x] Có ảnh chụp đồ thị: `screenshots/graph_overview.png`
- [x] Tất cả unit tests PASS (5/5)
