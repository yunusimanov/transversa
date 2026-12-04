from __future__ import annotations

import pytest

import transversa
from transversa import is_chordal, is_dual, minimal_transversals
from transversa.datasets import (
    complete_uniform_hypergraph,
    fano_plane,
    matching_hypergraph,
    random_hypergraph,
    sun_graph,
    threshold_dual_pair,
)
from transversa.exceptions import ValidationError


def test_generators():
    assert matching_hypergraph(0).n_edges == 0
    assert complete_uniform_hypergraph(5, 2).n_edges == 10
    assert all(len(line) == 3 for line in fano_plane())
    assert set(minimal_transversals(fano_plane())) == set(fano_plane().edges)
    f, g = threshold_dual_pair(7)
    assert is_dual(f, g)
    h = random_hypergraph(10, 8, 0.3, seed=1)
    assert h == random_hypergraph(10, 8, 0.3, seed=1)
    assert all(h.edges)
    sun = sun_graph(4)
    assert len(sun) == 8
    assert is_chordal(sun)


@pytest.mark.parametrize(
    "call",
    [
        lambda: matching_hypergraph(-1),
        lambda: matching_hypergraph(True),
        lambda: sun_graph(2),
        lambda: threshold_dual_pair(1),
        lambda: random_hypergraph(0, 3),
        lambda: random_hypergraph(3, 3, 0.0),
    ],
)
def test_invalid_arguments(call):
    with pytest.raises(ValidationError):
        call()


def test_public_api_is_complete():
    for name in transversa.__all__:
        assert hasattr(transversa, name), name
    assert transversa.__version__ == "0.1.0"
