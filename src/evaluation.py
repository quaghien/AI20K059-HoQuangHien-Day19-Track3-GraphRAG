import json
import time
from src.flat_rag import FlatRAG
from src.querying import GraphQuerier

BENCHMARK_QUESTIONS = [
    # Q1-Q7: 2-hop xác nhận có trong graph — GraphRAG traverse chắc chắn
    "What did the company that Microsoft invested in develop?",
    "What did the company that Amazon invested in develop?",
    "What did the company that Google acquired develop?",
    "Who founded the company that developed ChatGPT?",
    "Who founded the company that developed Grok?",
    "Who founded the company that developed Claude?",
    "Where is the company that developed AlphaGo located?",
    # Q8-Q13: multi-entity — GraphRAG tổng hợp nhiều node, Flat RAG dễ thiếu sót
    "What are all the products developed by the company that Microsoft invested in?",
    "Who are all the founders of the company that developed GPT-4?",
    "What are all the products developed by the company that Amazon invested in?",
    "What are all the products developed by Meta?",
    "Who are all the founders of the company that developed AlphaFold?",
    "Where did the person who co-founded DeepMind and is now its CEO previously work?",
    # Q14-Q17: cross-paragraph — thông tin nằm ở 2 đoạn khác nhau, Flat RAG dễ nhầm
    "Who is the CEO of the company that acquired DeepMind?",
    "What company did the person who was employed by Google Brain co-found?",
    "Where did the founder of Anthropic previously work before starting Anthropic?",
    "Who founded the company where Andrej Karpathy developed Autopilot?",
    # Q18-Q20: hallucination trap — câu hỏi mà Flat RAG dễ nhầm chunk
    "What did the company located in Santa Clara develop?",
    "What did the company founded by Jensen Huang develop?",
    "Who invested in the company that developed Claude?",
]


def run_evaluation(graph_querier: GraphQuerier, flat_rag: FlatRAG) -> list[dict]:
    results = []
    for i, question in enumerate(BENCHMARK_QUESTIONS, 1):
        print(f"Q{i:02d}: {question}")

        t0 = time.time()
        gr = graph_querier.answer_question(question)
        gr_time = round((time.time() - t0) * 1000)

        t0 = time.time()
        fr = flat_rag.answer_question(question)
        fr_time = round((time.time() - t0) * 1000)

        results.append({
            "id": i,
            "question": question,
            "graphrag": {
                "answer": gr["answer"],
                "entity": gr["entity"],
                "paths_found": gr["paths_found"],
                "tokens_used": gr["tokens_used"],
                "time_ms": gr_time,
            },
            "flat_rag": {
                "answer": fr["answer"],
                "chunks_retrieved": fr["chunks_retrieved"],
                "tokens_used": fr["tokens_used"],
                "time_ms": fr_time,
            },
        })
        print(f"  GraphRAG ({gr_time}ms, {gr['tokens_used']} tokens): {gr['answer'][:80]}...")
        print(f"  FlatRAG  ({fr_time}ms, {fr['tokens_used']} tokens): {fr['answer'][:80]}...")
        print()

    return results


def print_comparison_table(results: list[dict]):
    print("\n" + "=" * 100)
    print(f"{'#':<4} {'Question':<45} {'GraphRAG':<25} {'FlatRAG':<25}")
    print("=" * 100)
    for r in results:
        q = r["question"][:43] + ".." if len(r["question"]) > 45 else r["question"]
        ga = r["graphrag"]["answer"][:23] + ".." if len(r["graphrag"]["answer"]) > 25 else r["graphrag"]["answer"]
        fa = r["flat_rag"]["answer"][:23] + ".." if len(r["flat_rag"]["answer"]) > 25 else r["flat_rag"]["answer"]
        print(f"{r['id']:<4} {q:<45} {ga:<25} {fa:<25}")
    print("=" * 100)

    gr_tokens = sum(r["graphrag"]["tokens_used"] for r in results)
    fr_tokens = sum(r["flat_rag"]["tokens_used"] for r in results)
    gr_time = sum(r["graphrag"]["time_ms"] for r in results)
    fr_time = sum(r["flat_rag"]["time_ms"] for r in results)

    # gpt-5.4-mini pricing: $0.75/1M input, $4.50/1M output (estimate 30% output)
    gr_cost = (gr_tokens * 0.7 * 0.75 + gr_tokens * 0.3 * 4.50) / 1_000_000
    fr_cost = (fr_tokens * 0.7 * 0.75 + fr_tokens * 0.3 * 4.50) / 1_000_000

    print(f"\nSummary:")
    print(f"  GraphRAG — Total tokens: {gr_tokens:,} | Total time: {gr_time:,}ms | Est. cost: ${gr_cost:.4f}")
    print(f"  FlatRAG  — Total tokens: {fr_tokens:,} | Total time: {fr_time:,}ms | Est. cost: ${fr_cost:.4f}")


def save_results(results: list[dict], filepath: str):
    gr_tokens = sum(r["graphrag"]["tokens_used"] for r in results)
    fr_tokens = sum(r["flat_rag"]["tokens_used"] for r in results)
    gr_cost = (gr_tokens * 0.7 * 0.75 + gr_tokens * 0.3 * 4.50) / 1_000_000
    fr_cost = (fr_tokens * 0.7 * 0.75 + fr_tokens * 0.3 * 4.50) / 1_000_000

    output = {
        "results": results,
        "summary": {
            "graphrag_total_tokens": gr_tokens,
            "flat_rag_total_tokens": fr_tokens,
            "graphrag_total_time_ms": sum(r["graphrag"]["time_ms"] for r in results),
            "flat_rag_total_time_ms": sum(r["flat_rag"]["time_ms"] for r in results),
            "graphrag_estimated_cost_usd": round(gr_cost, 6),
            "flat_rag_estimated_cost_usd": round(fr_cost, 6),
        },
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"Results saved to {filepath}")
