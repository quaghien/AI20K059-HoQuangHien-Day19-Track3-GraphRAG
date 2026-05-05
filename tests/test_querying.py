import pytest
from unittest.mock import MagicMock, patch


def make_mock_openai_client(content="Test answer", tokens=50):
    client = MagicMock()
    message = MagicMock()
    message.content = content
    choice = MagicMock()
    choice.message = message
    usage = MagicMock()
    usage.total_tokens = tokens
    resp = MagicMock()
    resp.choices = [choice]
    resp.usage = usage
    client.chat.completions.create.return_value = resp
    return client


def make_mock_driver(paths=None):
    driver = MagicMock()
    session = MagicMock()
    driver.session.return_value.__enter__ = MagicMock(return_value=session)
    driver.session.return_value.__exit__ = MagicMock(return_value=False)
    session.run.return_value = iter(paths or [])
    return driver, session


@patch("src.querying.GraphDatabase")
def test_extract_entity_known(mock_gdb):
    from src.querying import GraphQuerier
    mock_gdb.driver.return_value = MagicMock()
    client = make_mock_openai_client()
    gq = GraphQuerier("bolt://localhost:7687", "neo4j", "pass", client)
    assert gq.extract_entity_from_question("Who founded OpenAI?") == "OpenAI"
    assert gq.extract_entity_from_question("What did Google acquire?") == "Google"


@patch("src.querying.GraphDatabase")
def test_extract_entity_unknown_returns_empty(mock_gdb):
    from src.querying import GraphQuerier
    mock_gdb.driver.return_value = MagicMock()
    gq = GraphQuerier("bolt://localhost:7687", "neo4j", "pass", make_mock_openai_client())
    result = gq.extract_entity_from_question("Who leads SomeUnknownCorp?")
    assert result == ""

@patch("src.querying.GraphDatabase")
def test_extract_entity_prefers_company_over_product(mock_gdb):
    from src.querying import GraphQuerier
    mock_gdb.driver.return_value = MagicMock()
    gq = GraphQuerier("bolt://localhost:7687", "neo4j", "pass", make_mock_openai_client())
    # "Microsoft invested in OpenAI" — Microsoft is company, matched before product names
    result = gq.extract_entity_from_question("What did the company that Microsoft invested in develop?")
    assert result == "Microsoft"


@patch("src.querying.GraphDatabase")
def test_multihop_query_returns_paths(mock_gdb):
    from src.querying import GraphQuerier
    row1 = {"source": "OpenAI", "relations": ["FOUNDED_BY"], "target": "Sam Altman"}
    row2 = {"source": "OpenAI", "relations": ["LOCATED_IN"], "target": "San Francisco"}
    driver, session = make_mock_driver([row1, row2])
    mock_gdb.driver.return_value = driver
    gq = GraphQuerier("bolt://localhost:7687", "neo4j", "pass", make_mock_openai_client())
    result = gq.multihop_query("OpenAI", hops=3)
    assert len(result) == 2
    assert result[0]["source"] == "OpenAI"


@patch("src.querying.GraphDatabase")
def test_multihop_query_empty_entity(mock_gdb):
    from src.querying import GraphQuerier
    mock_gdb.driver.return_value = MagicMock()
    gq = GraphQuerier("bolt://localhost:7687", "neo4j", "pass", make_mock_openai_client())
    result = gq.multihop_query("", hops=3)
    assert result == []


@patch("src.querying.GraphDatabase")
def test_textualize_single_path(mock_gdb):
    from src.querying import GraphQuerier
    mock_gdb.driver.return_value = MagicMock()
    gq = GraphQuerier("bolt://localhost:7687", "neo4j", "pass", make_mock_openai_client())
    paths = [{"source": "OpenAI", "relations": ["FOUNDED_BY"], "target": "Sam Altman"}]
    text = gq.textualize(paths)
    assert "OpenAI" in text
    assert "Sam Altman" in text


@patch("src.querying.GraphDatabase")
def test_textualize_empty(mock_gdb):
    from src.querying import GraphQuerier
    mock_gdb.driver.return_value = MagicMock()
    gq = GraphQuerier("bolt://localhost:7687", "neo4j", "pass", make_mock_openai_client())
    assert gq.textualize([]) == ""


@patch("src.querying.GraphDatabase")
def test_answer_question_no_context(mock_gdb):
    from src.querying import GraphQuerier
    driver, session = make_mock_driver([])
    mock_gdb.driver.return_value = driver
    gq = GraphQuerier("bolt://localhost:7687", "neo4j", "pass", make_mock_openai_client())
    result = gq.answer_question("Who founded OpenAI?")
    assert result["paths_found"] == 0
    assert "No relevant information" in result["answer"]
