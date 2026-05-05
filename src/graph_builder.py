from neo4j import GraphDatabase


class GraphBuilder:
    def __init__(self, uri: str, user: str, password: str):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self.driver.verify_connectivity()

    def close(self):
        self.driver.close()

    def clear_graph(self):
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")

    def build_graph(self, triples: list[dict]):
        valid = [
            t for t in triples
            if t.get("subject", "").strip() and t.get("object", "").strip() and t.get("relation", "").strip()
        ]
        batch_size = 50
        for i in range(0, len(valid), batch_size):
            batch = valid[i:i + batch_size]
            with self.driver.session() as session:
                session.execute_write(self._merge_batch, batch)
        print(f"Graph built: {len(valid)} triples inserted (skipped {len(triples) - len(valid)} invalid)")

    @staticmethod
    def _merge_batch(tx, batch: list[dict]):
        for triple in batch:
            subject = triple["subject"].strip()
            relation = triple["relation"].strip().upper().replace(" ", "_")
            obj = triple["object"].strip()
            tx.run(
                """
                MERGE (a:Entity {name: $subject})
                MERGE (b:Entity {name: $object})
                MERGE (a)-[r:RELATION {type: $relation}]->(b)
                """,
                subject=subject,
                object=obj,
                relation=relation,
            )

    def get_stats(self) -> dict:
        with self.driver.session() as session:
            nodes = session.run("MATCH (n) RETURN count(n) AS count").single()["count"]
            rels = session.run("MATCH ()-[r]->() RETURN count(r) AS count").single()["count"]
        return {"nodes": nodes, "relationships": rels}

    def get_neighbors(self, entity: str, hops: int = 1) -> list[dict]:
        with self.driver.session() as session:
            cypher = f"""
                MATCH path = (start:Entity {{name: $entity}})-[*1..{hops}]-(neighbor)
                RETURN start.name AS source,
                       [r IN relationships(path) | r.type] AS relations,
                       neighbor.name AS target
                LIMIT 100
                """
            result = session.run(cypher, entity=entity)
            return [{"source": r["source"], "relations": r["relations"], "target": r["target"]} for r in result]
