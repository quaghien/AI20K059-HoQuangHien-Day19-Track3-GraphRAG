from openai import OpenAI
from neo4j import GraphDatabase

# Companies and people matched first (higher priority)
PRIORITY_ENTITIES = [
    "OpenAI", "Google", "Microsoft", "Apple", "Meta", "Amazon", "Tesla",
    "NVIDIA", "Anthropic", "DeepMind", "xAI", "YouTube", "LinkedIn",
    "GitHub", "Instagram", "WhatsApp", "Twitter", "AWS", "Azure",
    "Alphabet", "Hugging Face", "Mistral", "Cohere",
    "Sam Altman", "Elon Musk", "Sundar Pichai", "Satya Nadella",
    "Jeff Bezos", "Mark Zuckerberg", "Jensen Huang", "Tim Cook",
    "Dario Amodei", "Daniela Amodei", "Demis Hassabis",
    "Greg Brockman", "Ilya Sutskever", "Andrej Karpathy",
]

# Products matched only if no company/person found
PRODUCT_ENTITIES = [
    "ChatGPT", "GPT-4", "GPT-3", "Claude", "Gemini", "Grok", "DALL-E",
    "LLaMA", "AlphaGo", "AlphaFold", "Copilot", "Alexa", "Siri",
    "PyTorch", "TensorFlow", "CUDA", "Bard",
]

ANSWER_SYSTEM_PROMPT = """You are a helpful assistant. Answer the question using ONLY the provided context from a knowledge graph.
If the context doesn't contain enough information, say so clearly. Be concise."""


class GraphQuerier:
    def __init__(self, neo4j_uri: str, neo4j_user: str, neo4j_password: str, openai_client: OpenAI):
        self.driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_password))
        self.client = openai_client

    def close(self):
        self.driver.close()

    def extract_entity_from_question(self, question: str) -> str:
        q = question.lower()
        for entity in sorted(PRIORITY_ENTITIES, key=len, reverse=True):
            if entity.lower() in q:
                return entity
        for entity in sorted(PRODUCT_ENTITIES, key=len, reverse=True):
            if entity.lower() in q:
                return entity
        return ""

    def multihop_query(self, entity: str, hops: int = 3) -> list[dict]:
        if not entity:
            return []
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

    def textualize(self, paths: list[dict]) -> str:
        if not paths:
            return ""
        seen = set()
        sentences = []
        for path in paths:
            key = (path["source"], tuple(path["relations"]), path["target"])
            if key in seen:
                continue
            seen.add(key)
            rel_chain = " -> ".join(path["relations"])
            sentences.append(f"{path['source']} [{rel_chain}] {path['target']}.")
        context = "\n".join(sentences)
        return context[:2000]

    def answer_question(self, question: str) -> dict:
        entity = self.extract_entity_from_question(question)
        paths = self.multihop_query(entity, hops=2)
        context = self.textualize(paths)

        if not context:
            return {
                "question": question,
                "entity": entity,
                "context": "",
                "answer": "No relevant information found in the knowledge graph.",
                "paths_found": 0,
                "tokens_used": 0,
            }

        response = self.client.chat.completions.create(
            model="gpt-5.4-mini",
            messages=[
                {"role": "system", "content": ANSWER_SYSTEM_PROMPT},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
            ],
            temperature=0,
        )
        answer = response.choices[0].message.content.strip()
        tokens = response.usage.total_tokens if response.usage else 0

        return {
            "question": question,
            "entity": entity,
            "context": context,
            "answer": answer,
            "paths_found": len(paths),
            "tokens_used": tokens,
        }
