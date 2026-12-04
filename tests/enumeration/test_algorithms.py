from __future__ import annotations

import pytest

from transversa import (
    Hypergraph,
    enumeration_profile,
    minimal_transversals,
    minimum_transversal,
    transversal_hypergraph,
    transversal_number,
)
from transversa.datasets import complete_uniform_hypergraph, matching_hypergraph
from transversa.exceptions import ValidationError

ALGORITHMS = ["mmcs", "berge", "fk"]


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_agrees_with_brute_force(rng, algorithm, helpers):
    for _ in range(250):
        h = helpers.random_small_hypergraph(rng)
        result = list(minimal_transversals(h, algorithm))
        assert len(result) == len(set(result))
        assert set(result) == helpers.brute_minimal_transversals(h)


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_trivial_hypergraphs(algorithm):
    assert list(minimal_transversals(Hypergraph(), algorithm)) == [frozenset()]
    assert list(minimal_transversals(Hypergraph([set()]), algorithm)) == []
    assert list(minimal_transversals(Hypergraph([{1}, set()]), algorithm)) == []
    assert list(minimal_transversals(Hypergraph([{1}]), algorithm)) == [frozenset({1})]


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_matching_has_exponential_dual(algorithm):
    assert sum(1 for _ in minimal_transversals(matching_hypergraph(6), algorithm)) == 64


@pytest.mark.parametrize(("n", "k"), [(5, 2), (6, 3), (6, 1), (4, 4)])
def test_complete_uniform_dual(n, k):
    dual = transversal_hypergraph(complete_uniform_hypergraph(n, k))
    assert dual == complete_uniform_hypergraph(n, n - k + 1)


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_max_size_and_limit(rng, algorithm, helpers):
    for _ in range(60):
        h = helpers.random_small_hypergraph(rng)
        full = helpers.brute_minimal_transversals(h)
        for bound in range(4):
            small = set(minimal_transversals(h, algorithm, max_size=bound))
            assert small == {t for t in full if len(t) <= bound}
        assert len(list(minimal_transversals(h, algorithm, limit=2))) == min(2, len(full))
        assert list(minimal_transversals(h, algorithm, limit=0)) == []


def test_minimum_transversal(rng, helpers):
    for _ in range(100):
        h = helpers.random_small_hypergraph(rng)
        full = helpers.brute_minimal_transversals(h)
        best = minimum_transversal(h)
        if not full:
            assert best is None
            assert transversal_number(h) is None
        else:
            assert best in full
            assert len(best) == min(len(t) for t in full)
            assert transversal_number(h) == len(best)


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_profile(algorithm):
    profile = enumeration_profile(Hypergraph([{1, 2}, {2, 3}, {3, 4}]), algorithm)
    assert profile.count == 3
    assert profile.size_counts == {2: 3}
    assert profile.min_size == profile.max_size == 2
    assert profile.elapsed >= profile.max_delay >= 0
    assert profile.algorithm == algorithm
    empty = enumeration_profile(Hypergraph([set()]), algorithm)
    assert empty.count == 0
    assert empty.min_size is None
    assert empty.max_size is None


def test_invalid_arguments():
    h = Hypergraph([{1, 2}])
    with pytest.raises(ValidationError, match="algorithm"):
        list(minimal_transversals(h, "magic"))  # type: ignore[arg-type]
    with pytest.raises(ValidationError, match="limit"):
        list(minimal_transversals(h, limit=-1))
    with pytest.raises(ValidationError, match="max_size"):
        list(minimal_transversals(h, max_size=True))
    with pytest.raises(ValidationError, match="Hypergraph"):
        list(minimal_transversals([{1, 2}]))  # type: ignore[arg-type]
    with pytest.raises(ValidationError, match="Hypergraph"):
        minimum_transversal([{1, 2}])  # type: ignore[arg-type]


@pytest.mark.slow
def test_larger_random_instances_agree():
    from transversa.datasets import random_hypergraph

    for seed in range(5):
        h = random_hypergraph(18, 25, 0.25, seed=seed)
        reference = set(minimal_transversals(h, "mmcs"))
        assert set(minimal_transversals(h, "berge")) == reference
        assert set(minimal_transversals(h, "fk")) == reference
