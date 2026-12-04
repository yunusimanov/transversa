from __future__ import annotations

from fractions import Fraction

from transversa import (
    Hypergraph,
    Polynomial,
    minimal_transversal_polynomial,
    transversal_polynomial,
)
from transversa.exceptions import ValidationError


def test_polynomial_arithmetic_and_printing():
    p = Polynomial([1, -2, 0, 3, 0, 0])
    assert p.coefficients == (1, -2, 0, 3)
    assert p.degree == 3
    assert p.lowest_degree == 0
    assert p.coefficient(3) == 3
    assert p.coefficient(10) == 0
    assert p.coefficient(-1) == 0
    assert str(p) == "3x^3 - 2x + 1"
    assert str(Polynomial([0, -1])) == "-x"
    assert str(Polynomial([])) == "0"
    assert Polynomial([]).degree == -1
    assert Polynomial([]).lowest_degree is None
    assert p(2) == 21
    assert p(Fraction(1, 2)) == Fraction(3, 8)
    assert repr(p) == "Polynomial([1, -2, 0, 3])"
    assert Polynomial([1, 1]) * Polynomial([1, 1]) == Polynomial([1, 2, 1])
    assert Polynomial([1]) + Polynomial([0, 1]) == Polynomial([1, 1])
    assert Polynomial([1, 1]) * Polynomial([]) == Polynomial([])


def test_transversal_polynomial_matches_brute_force(rng, helpers):
    for _ in range(250):
        h = helpers.random_small_hypergraph(rng)
        assert list(transversal_polynomial(h).coefficients) == helpers.brute_transversal_counts(h)


def test_minimal_transversal_polynomial(rng, helpers):

    for _ in range(50):
        h = helpers.random_small_hypergraph(rng)
        counts = [0] * (h.n_vertices + 1)
        for t in helpers.brute_minimal_transversals(h):
            counts[len(t)] += 1
        assert minimal_transversal_polynomial(h) == Polynomial(counts)


def test_special_cases():
    assert transversal_polynomial(Hypergraph([set()], vertices=[1])) == Polynomial([])
    assert transversal_polynomial(Hypergraph()) == Polynomial([1])
    try:
        transversal_polynomial([{1}])  # type: ignore[arg-type]
    except ValidationError:
        pass
    else:  # pragma: no cover
        raise AssertionError("expected ValidationError")


def test_larger_instance_counts_all_subsets():
    # With a single edge {0} on 40 vertices, transversals are the sets with 0.
    h = Hypergraph([{0}], vertices=range(40))
    assert transversal_polynomial(h)(1) == 2**39
