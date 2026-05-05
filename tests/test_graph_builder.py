import pytest
from unittest.mock import MagicMock, patch, call


def make_mock_driver():
    driver = MagicMock()
    driver.verify_connectivity.return_value = None
    session = MagicMock()
    driver.session.return_value.__enter__ = MagicMock(return_value=session)
    driver.session.return_value.__exit__ = MagicMock(return_value=False)
    return driver, session


@patch("src.graph_builder.GraphDatabase")
def test_build_graph_calls_merge(mock_gdb):
    from src.graph_builder import GraphBuilder
    driver, session = make_mock_driver()
    mock_gdb.driver.return_value = driver

    gb = GraphBuilder("bolt://localhost:7687", "neo4j", "password")
    triples = [
        {"subject": "OpenAI", "relation": "FOUNDED_BY", "object": "Sam Altman"},
        {"subject": "OpenAI", "relation": "LOCATED_IN", "object": "San Francisco"},
    ]
    gb.build_graph(triples)
    assert session.execute_write.called


@patch("src.graph_builder.GraphDatabase")
def test_clear_graph_runs_delete(mock_gdb):
    from src.graph_builder import GraphBuilder
    driver, session = make_mock_driver()
    mock_gdb.driver.return_value = driver

    gb = GraphBuilder("bolt://localhost:7687", "neo4j", "password")
    gb.clear_graph()
    session.run.assert_called_once_with("MATCH (n) DETACH DELETE n")


@patch("src.graph_builder.GraphDatabase")
def test_get_stats_returns_dict(mock_gdb):
    from src.graph_builder import GraphBuilder
    driver, session = make_mock_driver()
    mock_gdb.driver.return_value = driver

    node_result = MagicMock()
    node_result.single.return_value = {"count": 10}
    rel_result = MagicMock()
    rel_result.single.return_value = {"count": 15}
    session.run.side_effect = [node_result, rel_result]

    gb = GraphBuilder("bolt://localhost:7687", "neo4j", "password")
    stats = gb.get_stats()
    assert "nodes" in stats
    assert "relationships" in stats
    assert stats["nodes"] == 10
    assert stats["relationships"] == 15


@patch("src.graph_builder.GraphDatabase")
def test_build_graph_skips_empty_entities(mock_gdb):
    from src.graph_builder import GraphBuilder
    driver, session = make_mock_driver()
    mock_gdb.driver.return_value = driver

    gb = GraphBuilder("bolt://localhost:7687", "neo4j", "password")
    triples = [
        {"subject": "", "relation": "FOUNDED_BY", "object": "Sam Altman"},
        {"subject": "OpenAI", "relation": "FOUNDED_BY", "object": ""},
        {"subject": "OpenAI", "relation": "LOCATED_IN", "object": "San Francisco"},
    ]
    gb.build_graph(triples)
    # only 1 valid triple → execute_write called once
    assert session.execute_write.call_count == 1


@patch("src.graph_builder.GraphDatabase")
def test_build_graph_deduplication(mock_gdb):
    from src.graph_builder import GraphBuilder
    driver, session = make_mock_driver()
    mock_gdb.driver.return_value = driver

    gb = GraphBuilder("bolt://localhost:7687", "neo4j", "password")
    triple = {"subject": "OpenAI", "relation": "FOUNDED_BY", "object": "Sam Altman"}
    gb.build_graph([triple, triple])
    # both go in one batch → execute_write called once
    assert session.execute_write.call_count == 1
