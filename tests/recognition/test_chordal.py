from __future__ import annotations

import networkx as nx
import pytest

from transversa import ChordalityResult, is_chordal
from transversa.exceptions import CertificateError


def test_agrees_with_networkx(rng, helpers):
    for _ in range(300):
        n = rng.randint(0, 10)
        adj = helpers.random_graph(rng, n, rng.choice([0.2, 0.4, 0.6, 0.8]))
        result = is_chordal(adj)
        assert result.chordal == nx.is_chordal(nx.Graph(adj))
        result.verify(adj)


@pytest.mark.parametrize("k", [4, 5, 8])
def test_cycles_give_full_hole(k):
    result = is_chordal(nx.cycle_graph(k))
    assert not result
    assert sorted(result.hole) == list(range(k))


def test_chordal_families():
    for g in (nx.complete_graph(5), nx.balanced_tree(2, 3), nx.empty_graph(3)):
        result = is_chordal(g)
        assert result
        result.verify(g)


def test_tampered_certificates():
    g = nx.cycle_graph(4)
    with pytest.raises(CertificateError):
        ChordalityResult(chordal=False).verify(g)
    with pytest.raises(CertificateError, match="chord"):
        ChordalityResult(chordal=False, hole=(0, 1, 2, 3)).verify(nx.complete_graph(4))
    with pytest.raises(CertificateError, match="not adjacent"):
        ChordalityResult(chordal=False, hole=(0, 2, 1, 3)).verify(g)
    with pytest.raises(CertificateError, match="length"):
        ChordalityResult(chordal=False, hole=(0, 1, 2)).verify(g)
    with pytest.raises(CertificateError, match="repeats"):
        ChordalityResult(chordal=False, hole=(0, 1, 0, 1)).verify(g)
    with pytest.raises(CertificateError, match="not a vertex"):
        ChordalityResult(chordal=False, hole=(0, 1, 2, 9)).verify(g)
    with pytest.raises(CertificateError, match="perfect"):
        ChordalityResult(chordal=True, elimination_order=(0, 1, 2, 3)).verify(g)
    with pytest.raises(CertificateError, match="every vertex"):
        ChordalityResult(chordal=True, elimination_order=(0, 1)).verify(g)
    with pytest.raises(CertificateError, match="ordering"):
        ChordalityResult(chordal=True).verify(g)
