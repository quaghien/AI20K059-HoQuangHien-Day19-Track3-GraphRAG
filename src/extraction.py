import json
import os
from openai import OpenAI

SYSTEM_PROMPT = """You are a knowledge graph extraction assistant.
Extract all entities and relationships from the given text.
Return ONLY a JSON array of triples with this exact format:
[{"subject": "EntityA", "relation": "RELATION_TYPE", "object": "EntityB"}]

Allowed relation types:
FOUNDED_BY, CEO_OF, ACQUIRED, DEVELOPED, PARTNERED_WITH,
INVESTED_IN, LOCATED_IN, FOUNDED_IN, EMPLOYED_BY, COMPETED_WITH

Rules:
- Entity names: use proper nouns, capitalize correctly
- Relations: UPPERCASE_WITH_UNDERSCORE only
- Return ONLY the JSON array, no explanation, no markdown"""


def extract_triples(text: str, client: OpenAI) -> list[dict]:
    try:
        response = client.chat.completions.create(
            model="gpt-5.4-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
            temperature=0,
        )
        content = response.choices[0].message.content.strip()
        triples = json.loads(content)
        if not isinstance(triples, list):
            return []
        return [t for t in triples if isinstance(t, dict) and "subject" in t and "relation" in t and "object" in t]
    except (json.JSONDecodeError, Exception):
        return []


def load_corpus(filepath: str) -> list[str]:
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    paragraphs = content.split("\n\n")
    return [p.strip() for p in paragraphs if p.strip()]


def extract_all(filepath: str, client: OpenAI) -> list[dict]:
    paragraphs = load_corpus(filepath)
    all_triples = []
    for i, paragraph in enumerate(paragraphs, 1):
        triples = extract_triples(paragraph, client)
        print(f"Paragraph {i}/{len(paragraphs)}: {len(triples)} triples extracted")
        all_triples.extend(triples)
    print(f"\nTotal triples extracted: {len(all_triples)}")
    output_path = os.path.join(os.path.dirname(filepath), "triples.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_triples, f, indent=2, ensure_ascii=False)
    print(f"Saved to {output_path}")
    return all_triples
