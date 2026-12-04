from __future__ import annotations

from itertools import combinations

import pytest

from transversa import BetaAcyclicityResult, BetaCycle, Hypergraph, is_beta_acyclic
from transversa.exceptions import CertificateError, ValidationError


def gyo_alpha_acyclic(edges: list[frozenset]) -> bool:
    """Graham-Yu-Ozsoyoglu reduction, an independent alpha-acyclicity test."""
    edges = [set(e) for e in edges if e]
    changed = True
    while changed and edges:
        changed = False
        counts: dict = {}
        for e in edges:
            for v in e:
                counts[v] = counts.get(v, 0) + 1
        for e in edges:
            lonely = {v for v in e if counts[v] == 1}
            if lonely:
                e -= lonely
                changed = True
        edges = [e for e in edges if e]
        for i, e in enumerate(edges):
            if any(j != i and e <= f for j, f in enumerate(edges)):
                edges.pop(i)
                changed = True
                break
    return not edges


def brute_beta_acyclic(h: Hypergraph) -> bool:
    edges = list(h.edges)
    return all(
        gyo_alpha_acyclic([edges[i] for i in subset])
        for k in range(len(edges) + 1)
        for subset in combinations(range(len(edges)), k)
    )


def test_agrees_with_partial_alpha_acyclicity(rng, helpers):
    for _ in range(300):
        h = helpers.random_small_hypergraph(rng, max_vertices=7, max_edges=6)
        result = is_beta_acyclic(h)
        assert result.acyclic == brute_beta_acyclic(h)
        result.verify(h)


def test_examples():
    path = Hypergraph([{1, 2}, {2, 3}, {3, 4}])
    assert is_beta_acyclic(path)
    triangle = Hypergraph([{1, 2}, {2, 3}, {1, 3}])
    result = is_beta_acyclic(triangle)
    assert not result
    assert len(result.cycle) == 3
    assert set(result.cycle.vertices) == {1, 2, 3}
    covered = Hypergraph([{1, 2}, {2, 3}, {1, 3}, {1, 2, 3}])
    assert not is_beta_acyclic(covered)
    nested = Hypergraph([{1}, {1, 2}, {1, 2, 3}, {4}], vertices=[0])
    assert is_beta_acyclic(nested)
    assert is_beta_acyclic(Hypergraph())


def test_long_cycle():
    k = 7
    h = Hypergraph([{i, (i + 1) % k} for i in range(k)])
    result = is_beta_acyclic(h)
    assert len(result.cycle) == k
    result.verify(h)


def test_tampered_certificates():
    h = Hypergraph([{1, 2}, {2, 3}, {1, 3}])
    good = is_beta_acyclic(h).cycle
    assert good is not None
    with pytest.raises(CertificateError, match="beta-cycle"):
        BetaAcyclicityResult(acyclic=False).verify(h)
    with pytest.raises(CertificateError, match="every vertex"):
        BetaAcyclicityResult(acyclic=True, elimination_order=(1, 2)).verify(h)
    with pytest.raises(CertificateError, match="nest point"):
        BetaAcyclicityResult(acyclic=True, elimination_order=(1, 2, 3)).verify(h)
    with pytest.raises(CertificateError, match="at least three"):
        BetaCycle(good.vertices[:2], good.edge_indices[:2], good.edges[:2]).verify(h)
    with pytest.raises(CertificateError, match="distinct"):
        BetaCycle((1, 1, 2), good.edge_indices, good.edges).verify(h)
    with pytest.raises(CertificateError, match="does not match"):
        BetaCycle(good.vertices, (0, 1, 7), good.edges).verify(h)
    rotated = BetaCycle(good.vertices[1:] + good.vertices[:1], good.edge_indices, good.edges)
    with pytest.raises(CertificateError, match="must"):
        rotated.verify(h)


def test_invalid_input():
    with pytest.raises(ValidationError):
        is_beta_acyclic([{1, 2}])  # type: ignore[arg-type]
