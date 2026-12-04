from __future__ import annotations

import pytest

from transversa import DualityResult, Hypergraph, is_dual
from transversa.datasets import fano_plane, matching_hypergraph, threshold_dual_pair
from transversa.enumeration.fk import fk_witness
from transversa.exceptions import CertificateError, ValidationError


def test_random_dual_pairs_and_perturbations(rng, helpers):
    for _ in range(200):
        h = helpers.random_small_hypergraph(rng)
        tr = sorted(helpers.brute_minimal_transversals(h), key=sorted)
        g = Hypergraph(tr, vertices=h.vertices)
        result = is_dual(h, g)
        assert result.dual
        result.verify(h, g)
        if tr:
            dropped = Hypergraph(tr[1:], vertices=h.vertices)
            negative = is_dual(h, dropped)
            assert not negative
            assert negative.missing is not None
            assert negative.missing in helpers.brute_minimal_transversals(h)
            negative.verify(h, dropped)
            doubled = Hypergraph([*tr, tr[0]], vertices=h.vertices)
            repeated = is_dual(h, doubled)
            assert repeated.extra == tr[0]
            repeated.verify(h, doubled)
            if h.n_vertices > len(tr[0]):
                bigger = set(tr[0]) | (set(h.vertices) - set(tr[0]))
                with_extra = Hypergraph([*tr[1:], bigger], vertices=h.vertices)
                extra = is_dual(h, with_extra)
                assert extra.extra == frozenset(bigger)
                extra.verify(h, with_extra)


def test_known_dual_pairs():
    assert is_dual(fano_plane(), fano_plane())
    f, g = threshold_dual_pair(9)
    assert is_dual(f, g)
    m = matching_hypergraph(4)
    assert is_dual(m, m.dual())
    assert is_dual(m.dual(), m)


def test_vertices_outside_f():
    f = Hypergraph([{1, 2}])
    g = Hypergraph([{1}, {2}, {3}])
    result = is_dual(f, g)
    assert result.extra == frozenset({3})
    result.verify(f, g)


def test_certificate_tampering_is_detected():
    f = Hypergraph([{1, 2}, {2, 3}])
    g = Hypergraph([{2}, {1, 3}])
    with pytest.raises(CertificateError):
        DualityResult(dual=True).verify(f, Hypergraph([{2}]))
    with pytest.raises(CertificateError):
        DualityResult(dual=False, missing=frozenset({2})).verify(f, g)
    with pytest.raises(CertificateError):
        DualityResult(dual=False, extra=frozenset({2})).verify(f, g)
    with pytest.raises(CertificateError):
        DualityResult(dual=False, extra=frozenset({1})).verify(f, g)
    with pytest.raises(CertificateError):
        DualityResult(dual=False).verify(f, g)


def test_invalid_input():
    with pytest.raises(ValidationError):
        is_dual([{1}], Hypergraph())  # type: ignore[arg-type]


def test_fk_rejects_non_intersecting_families():
    with pytest.raises(ValueError, match="meet"):
        fk_witness([0b1, 0b10], [0], 0b11)


def test_low_volume_branch_finds_witness():
    # Two large disjoint-ish families with tiny volume force the
    # derandomized branch of the Fredman-Khachiyan recursion.
    f = Hypergraph([set(range(0, 6)), set(range(6, 12))])
    result = is_dual(f, Hypergraph([{0, 6}], vertices=range(12)))
    assert not result
    result.verify(f, Hypergraph([{0, 6}], vertices=range(12)))
