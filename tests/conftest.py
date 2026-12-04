from __future__ import annotations

import random
from itertools import combinations

import pytest

from transversa import Hypergraph


def brute_minimal_transversals(h: Hypergraph) -> set[frozenset]:
    out = set()
    for k in range(h.n_vertices + 1):
        for c in combinations(h.vertices, k):
            if h.is_minimal_transversal(c):
                out.add(frozenset(c))
    return out


def brute_transversal_counts(h: Hypergraph) -> list[int]:
    counts = [0] * (h.n_vertices + 1)
    for k in range(h.n_vertices + 1):
        counts[k] = sum(1 for c in combinations(h.vertices, k) if h.is_transversal(c))
    while counts and counts[-1] == 0:
        counts.pop()
    return counts


def random_small_hypergraph(rng: random.Random, max_vertices: int = 8, max_edges: int = 7):
    n = rng.randint(0, max_vertices)
    m = rng.randint(0, max_edges)
    p = rng.choice([0.2, 0.35, 0.5, 0.7])
    edges = [{v for v in range(n) if rng.random() < p} for _ in range(m)]
    return Hypergraph(edges, vertices=range(n))


def random_graph(rng: random.Random, n: int, p: float) -> dict[int, set[int]]:
    adj: dict[int, set[int]] = {v: set() for v in range(n)}
    for u, w in combinations(range(n), 2):
        if rng.random() < p:
            adj[u].add(w)
            adj[w].add(u)
    return adj


@pytest.fixture
def rng() -> random.Random:
    return random.Random(20261204)


@pytest.fixture
def helpers():
    from types import SimpleNamespace

    return SimpleNamespace(
        brute_minimal_transversals=brute_minimal_transversals,
        brute_transversal_counts=brute_transversal_counts,
        random_small_hypergraph=random_small_hypergraph,
        random_graph=random_graph,
    )
