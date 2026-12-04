from __future__ import annotations

import networkx as nx
import pytest

from transversa import Hypergraph, is_beta_acyclic
from transversa.convert import from_incidence_graph, from_networkx, to_incidence_graph, to_networkx
from transversa.exceptions import ValidationError


def test_incidence_round_trip():
    h = Hypergraph([{1, 2}, {2, 3, 4}, {1, 2}], vertices=[0])
    g = to_incidence_graph(h)
    assert nx.is_bipartite(g)
    assert g.nodes[("edge", 1)]["members"] == frozenset({2, 3, 4})
    assert g.nodes[0]["bipartite"] == 0
    back = from_incidence_graph(g)
    assert back == h


def test_beta_acyclic_iff_incidence_graph_has_no_long_hole(rng, helpers):
    for _ in range(100):
        h = helpers.random_small_hypergraph(rng, max_vertices=6, max_edges=5)
        g = to_incidence_graph(h)
        long_hole = any(len(c) >= 6 for c in nx.chordless_cycles(g))
        assert is_beta_acyclic(h).acyclic == (not long_hole)


def test_graph_conversion():
    g = nx.path_graph(4)
    g.add_node("lonely")
    h = from_networkx(g)
    assert h.n_vertices == 5
    assert h.n_edges == 3
    back = to_networkx(h)
    assert nx.utils.graphs_equal(back, g)


def test_errors():
    with pytest.raises(ValidationError, match="two vertices"):
        to_networkx(Hypergraph([{1, 2, 3}]))
    with pytest.raises(ValidationError, match="collides"):
        to_incidence_graph(Hypergraph([{("edge", 0), 1}]))
    bad = nx.Graph()
    bad.add_node("e1", bipartite=1)
    bad.add_node("e2", bipartite=1)
    bad.add_edge("e1", "e2")
    with pytest.raises(ValidationError, match="hyperedge nodes"):
        from_incidence_graph(bad)
