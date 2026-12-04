from __future__ import annotations

import networkx as nx
import pytest

from transversa import (
    StronglyChordalResult,
    closed_neighborhood_hypergraph,
    is_beta_acyclic,
    is_strongly_chordal,
)
from transversa.datasets import sun_graph
from transversa.exceptions import CertificateError


@pytest.mark.parametrize("k", [3, 4, 5, 6])
def test_suns_are_not_strongly_chordal(k):
    sun = sun_graph(k)
    result = is_strongly_chordal(sun)
    assert not result
    assert result.hole is None
    assert result.neighborhood_cycle is not None
    assert result.centers is not None
    result.verify(sun)


@pytest.mark.parametrize(
    "graph",
    [
        nx.balanced_tree(3, 3),
        nx.path_graph(7),
        nx.complete_graph(6),
        nx.star_graph(5),
        nx.empty_graph(4),
        nx.Graph(),
        # An interval graph.
        nx.Graph([(0, 1), (0, 2), (1, 2), (2, 3), (3, 4), (2, 4), (4, 5)]),
    ],
)
def test_strongly_chordal_families(graph):
    result = is_strongly_chordal(graph)
    assert result
    result.verify(graph)


def test_non_chordal_graph_returns_hole():
    result = is_strongly_chordal(nx.cycle_graph(6))
    assert not result
    assert len(result.hole) == 6
    result.verify(nx.cycle_graph(6))


def test_agrees_with_totally_balanced_neighbourhoods(rng, helpers):
    # Farber: strongly chordal iff the closed neighbourhood hypergraph is
    # beta-acyclic. The recognition itself uses simple elimination, so this
    # compares two independent procedures.
    seen = {True: 0, False: 0}
    for _ in range(400):
        n = rng.randint(1, 9)
        adj = helpers.random_graph(rng, n, rng.choice([0.3, 0.5, 0.7, 0.9]))
        result = is_strongly_chordal(adj)
        assert (
            result.strongly_chordal == is_beta_acyclic(closed_neighborhood_hypergraph(adj)).acyclic
        )
        result.verify(adj)
        seen[result.strongly_chordal] += 1
    assert min(seen.values()) > 20


def test_tampered_certificates():
    sun = sun_graph(3)
    with pytest.raises(CertificateError, match="hole or"):
        StronglyChordalResult(strongly_chordal=False).verify(sun)
    with pytest.raises(CertificateError, match="every vertex"):
        StronglyChordalResult(strongly_chordal=True, elimination_order=("c0",)).verify(sun)
    with pytest.raises(CertificateError, match="not simple"):
        StronglyChordalResult(strongly_chordal=True, elimination_order=tuple(sun)).verify(sun)
    with pytest.raises(CertificateError):
        StronglyChordalResult(strongly_chordal=False, hole=("c0", "c1", "c2", "s0")).verify(sun)
