import os
import json
import argparse
from dotenv import load_dotenv
from openai import OpenAI
from src.extraction import extract_all
from src.graph_builder import GraphBuilder
from src.querying import GraphQuerier
from src.flat_rag import FlatRAG
from src.evaluation import run_evaluation, print_comparison_table, save_results

load_dotenv()


def get_clients():
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    gb = GraphBuilder(
        uri=os.getenv("NEO4J_URI", "bolt://localhost:7687"),
        user=os.getenv("NEO4J_USER", "neo4j"),
        password=os.getenv("NEO4J_PASSWORD", ""),
    )
    return client, gb


def run_sprint1(client):
    print("=== Sprint 1: Extracting triples ===")
    triples = extract_all("data/tech_corpus.txt", client)
    return triples


def run_sprint2(client, gb, skip_extraction=False):
    if skip_extraction and os.path.exists("data/triples.json"):
        print("=== Sprint 2: Loading cached triples ===")
        with open("data/triples.json") as f:
            triples = json.load(f)
    else:
        triples = run_sprint1(client)

    print("\n=== Sprint 2: Building graph in Neo4j ===")
    gb.clear_graph()
    gb.build_graph(triples)
    stats = gb.get_stats()
    print(f"Graph stats: {stats['nodes']} nodes, {stats['relationships']} relationships")
    return triples


def run_sprint4(client, gb, skip_extraction=False):
    run_sprint2(client, gb, skip_extraction=skip_extraction)

    print("\n=== Sprint 4: Indexing corpus into FlatRAG ===")
    flat_rag = FlatRAG(client)
    with open("data/tech_corpus.txt", encoding="utf-8") as f:
        corpus = f.read()
    flat_rag.index_corpus(corpus)

    print("\n=== Sprint 4: Running evaluation (20 questions) ===")
    querier = GraphQuerier(
        neo4j_uri=os.getenv("NEO4J_URI", "bolt://localhost:7687"),
        neo4j_user=os.getenv("NEO4J_USER", "neo4j"),
        neo4j_password=os.getenv("NEO4J_PASSWORD", ""),
        openai_client=client,
    )
    results = run_evaluation(querier, flat_rag)
    print_comparison_table(results)
    save_results(results, "data/evaluation_results.json")
    querier.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sprint", type=int, default=4)
    parser.add_argument("--skip-extraction", action="store_true")
    args = parser.parse_args()

    client, gb = get_clients()

    if args.sprint == 1:
        run_sprint1(client)
    elif args.sprint == 2:
        run_sprint2(client, gb, skip_extraction=args.skip_extraction)
    elif args.sprint >= 4:
        run_sprint4(client, gb, skip_extraction=args.skip_extraction)

    gb.close()


if __name__ == "__main__":
    main()
