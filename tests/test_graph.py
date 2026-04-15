import pytest

from src.graph.agent import build_graph


def test_graph_builds_without_error():
    graph = build_graph()
    assert graph is not None
