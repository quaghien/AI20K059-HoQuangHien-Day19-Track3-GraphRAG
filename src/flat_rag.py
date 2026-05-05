import chromadb
from openai import OpenAI


class FlatRAG:
    def __init__(self, openai_client: OpenAI, collection_name: str = "tech_corpus"):
        self.client = openai_client
        self.chroma = chromadb.Client()
        self.collection = self.chroma.get_or_create_collection(collection_name)

    def _embed(self, texts: list[str]) -> list[list[float]]:
        response = self.client.embeddings.create(
            model="text-embedding-3-small",
            input=texts,
        )
        return [item.embedding for item in response.data]

    def index_corpus(self, corpus_text: str):
        paragraphs = [p.strip() for p in corpus_text.split("\n\n") if p.strip()]
        embeddings = self._embed(paragraphs)
        self.collection.upsert(
            ids=[f"chunk_{i}" for i in range(len(paragraphs))],
            documents=paragraphs,
            embeddings=embeddings,
        )
        print(f"Indexed {len(paragraphs)} chunks into ChromaDB")

    def retrieve(self, question: str, top_k: int = 3) -> list[str]:
        embedding = self._embed([question])[0]
        results = self.collection.query(
            query_embeddings=[embedding],
            n_results=top_k,
        )
        return results["documents"][0] if results["documents"] else []

    def answer_question(self, question: str) -> dict:
        chunks = self.retrieve(question)
        context = "\n\n".join(chunks)
        response = self.client.chat.completions.create(
            model="gpt-5.4-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant. Answer the question using ONLY the provided context. If the context doesn't contain enough information, say so clearly. Be concise."},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
            ],
            temperature=0,
        )
        answer = response.choices[0].message.content.strip()
        tokens = response.usage.total_tokens if response.usage else 0
        return {
            "question": question,
            "context": context,
            "answer": answer,
            "chunks_retrieved": len(chunks),
            "tokens_used": tokens,
        }
