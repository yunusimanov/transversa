from __future__ import annotations

from itertools import combinations

import networkx as nx
import pytest

from transversa import (
    closed_neighborhood_hypergraph,
    domination_number,
    domination_polynomial,
    edge_hypergraph,
    is_dominating_set,
    minimal_dominating_sets,
    minimal_total_dominating_sets,
    minimum_dominating_set,
    open_neighborhood_hypergraph,
    total_domination_polynomial,
    vertex_cover_polynomial,
)
from transversa.exceptions import ValidationError


def brute_minimal_dominating(g: nx.Graph) -> set[frozenset]:
    nodes = list(g)
    result = set()
    for k in range(len(nodes) + 1):
        for c in combinations(nodes, k):
            s = set(c)
            if nx.is_dominating_set(g, s) and all(not nx.is_dominating_set(g, s - {v}) for v in s):
                result.add(frozenset(c))
    return result


def test_minimal_dominating_sets_match_networkx(rng, helpers):
    for _ in range(60):
        n = rng.randint(1, 8)
        g = nx.Graph(helpers.random_graph(rng, n, rng.choice([0.2, 0.4, 0.6])))
        expected = brute_minimal_dominating(g)
        for algorithm in ("mmcs", "berge", "fk"):
            assert set(minimal_dominating_sets(g, algorithm)) == expected
        gamma = min(len(d) for d in expected)
        assert domination_number(g) == gamma
        assert nx.is_dominating_set(g, minimum_dominating_set(g))
        poly = domination_polynomial(g)
        assert poly.lowest_degree == gamma
        for k in range(n + 1):
            count = sum(1 for c in combinations(g, k) if nx.is_dominating_set(g, c))
            assert poly.coefficient(k) == count


@pytest.mark.parametrize(
    ("graph", "expected"),
    [
        (nx.path_graph(1), "x"),
        (nx.path_graph(2), "x^2 + 2x"),
        (nx.path_graph(3), "x^3 + 3x^2 + x"),
        (nx.cycle_graph(4), "x^4 + 4x^3 + 6x^2"),
        (nx.complete_graph(3), "x^3 + 3x^2 + 3x"),
        (nx.star_graph(3), "x^4 + 4x^3 + 3x^2 + x"),
    ],
)
def test_known_domination_polynomials(graph, expected):
    assert str(domination_polynomial(graph)) == expected


def test_complete_graph_polynomial_is_power_minus_one():
    p = domination_polynomial(nx.complete_graph(6))
    assert p(1) == 2**6 - 1
    assert p.coefficients == (0, 6, 15, 20, 15, 6, 1)


def test_total_domination_and_vertex_cover():
    assert str(total_domination_polynomial(nx.cycle_graph(4))) == "x^4 + 4x^3 + 4x^2"
    assert str(total_domination_polynomial(nx.empty_graph(2))) == "0"
    assert list(minimal_total_dominating_sets(nx.empty_graph(1))) == []
    tds = set(minimal_total_dominating_sets(nx.path_graph(4)))
    assert tds == {frozenset({1, 2})}
    # Vertex covers of P4 by size: 0, 0, 3, 4, 1.
    assert vertex_cover_polynomial(nx.path_graph(4)).coefficients == (0, 0, 3, 4, 1)


def test_dictionary_input_and_isolated_vertices():
    adj = {"a": ["b"], "c": []}
    assert closed_neighborhood_hypergraph(adj).vertices == ("a", "c", "b")
    sets = set(minimal_dominating_sets(adj))
    assert sets == {frozenset({"a", "c"}), frozenset({"b", "c"})}
    assert is_dominating_set(adj, {"a", "c"})
    assert not is_dominating_set(adj, {"a"})
    assert edge_hypergraph(adj).edges == (frozenset({"a", "b"}),)
    assert open_neighborhood_hypergraph(adj).edges[1] == frozenset()


def test_self_loops_are_ignored():
    g = nx.Graph([(0, 0), (0, 1)])
    assert domination_number(g) == 1


def test_empty_graph():
    assert minimum_dominating_set({}) == frozenset()
    assert domination_number({}) == 0
    assert str(domination_polynomial({})) == "1"


def test_rejects_bad_graphs():
    with pytest.raises(ValidationError, match="directed"):
        domination_number(nx.DiGraph([(0, 1)]))
    with pytest.raises(ValidationError, match="multigraph"):
        domination_number(nx.MultiGraph([(0, 1)]))
    with pytest.raises(ValidationError, match="mapping"):
        domination_number([(0, 1)])
    with pytest.raises(ValidationError, match="neighbours"):
        domination_number({0: 1})
