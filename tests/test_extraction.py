import json
import pytest
from unittest.mock import MagicMock
from src.extraction import extract_triples, load_corpus, extract_all


def make_mock_client(content: str) -> MagicMock:
    client = MagicMock()
    message = MagicMock()
    message.content = content
    choice = MagicMock()
    choice.message = message
    client.chat.completions.create.return_value.choices = [choice]
    return client


def test_extract_triples_valid_json():
    triples = [
        {"subject": "OpenAI", "relation": "FOUNDED_BY", "object": "Sam Altman"},
        {"subject": "OpenAI", "relation": "LOCATED_IN", "object": "San Francisco"},
    ]
    client = make_mock_client(json.dumps(triples))
    result = extract_triples("OpenAI was founded by Sam Altman in San Francisco.", client)
    assert result == triples


def test_extract_triples_invalid_json():
    client = make_mock_client("This is not JSON at all")
    result = extract_triples("Some text.", client)
    assert result == []


def test_load_corpus_splits_paragraphs(tmp_path):
    corpus_file = tmp_path / "corpus.txt"
    corpus_file.write_text("Para one.\n\nPara two.\n\nPara three.")
    result = load_corpus(str(corpus_file))
    assert len(result) == 3
    assert result[0] == "Para one."
    assert result[1] == "Para two."
    assert result[2] == "Para three."


def test_load_corpus_filters_empty(tmp_path):
    corpus_file = tmp_path / "corpus.txt"
    corpus_file.write_text("Para one.\n\n\n\nPara two.\n\n")
    result = load_corpus(str(corpus_file))
    assert all(p != "" for p in result)
    assert len(result) == 2


def test_extract_all_aggregates_triples(tmp_path, mocker):
    corpus_file = tmp_path / "corpus.txt"
    corpus_file.write_text("Para one.\n\nPara two.\n\nPara three.")
    fake_triples = [
        {"subject": "A", "relation": "FOUNDED_BY", "object": "B"},
        {"subject": "C", "relation": "CEO_OF", "object": "D"},
    ]
    mocker.patch("src.extraction.extract_triples", return_value=fake_triples)
    client = MagicMock()
    result = extract_all(str(corpus_file), client)
    assert len(result) == 6
