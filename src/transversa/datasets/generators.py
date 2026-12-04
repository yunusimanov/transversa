"""Hypergraphs and graphs with known structure, for tests and examples."""

from __future__ import annotations

import random
from itertools import combinations

from transversa.exceptions import ValidationError
from transversa.hypergraph import Hypergraph

__all__ = [
    "complete_uniform_hypergraph",
    "fano_plane",
    "matching_hypergraph",
    "random_hypergraph",
    "sun_graph",
    "threshold_dual_pair",
]


def _check_count(name: str, value: int, minimum: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValidationError(f"{name} must be an integer of at least {minimum}, got {value!r}")


def matching_hypergraph(k: int) -> Hypergraph:
    """Return ``k`` disjoint edges ``{(i, 0), (i, 1)}``.

    Its transversal hypergraph has ``2^k`` edges, the standard example of an
    output that is exponentially larger than the input.

    Examples
    --------
    >>> from transversa import minimal_transversals
    >>> sum(1 for _ in minimal_transversals(matching_hypergraph(5)))
    32
    """
    _check_count("k", k, 0)
    return Hypergraph([{(i, 0), (i, 1)} for i in range(k)])


def complete_uniform_hypergraph(n: int, k: int) -> Hypergraph:
    """Return all ``k``-subsets of ``range(n)``.

    For ``1 <= k <= n`` its transversal hypergraph is the complete
    ``(n - k + 1)``-uniform hypergraph.
    """
    _check_count("n", n, 0)
    _check_count("k", k, 0)
    return Hypergraph(combinations(range(n), k), vertices=range(n))


def fano_plane() -> Hypergraph:
    """Return the Fano plane: seven points and seven lines of three points.

    The Fano plane is self-transversal: its minimal transversals are exactly
    its lines.

    Examples
    --------
    >>> from transversa import is_dual
    >>> bool(is_dual(fano_plane(), fano_plane()))
    True
    """
    lines = [(0, 1, 2), (0, 3, 4), (0, 5, 6), (1, 3, 5), (1, 4, 6), (2, 3, 6), (2, 4, 5)]
    return Hypergraph(lines, vertices=range(7))


def threshold_dual_pair(n: int) -> tuple[Hypergraph, Hypergraph]:
    """Return ``(F, Tr(F))`` for ``F`` the edges ``{i, j}`` with ``i + j >= n``.

    ``F`` is the family of minimal true points of a threshold function on
    ``range(1, n)``, a classical source of dual pairs for testing duality
    algorithms. The second hypergraph is computed with MMCS.
    """
    _check_count("n", n, 2)
    vertices = list(range(1, n))
    f = Hypergraph([(i, j) for i, j in combinations(vertices, 2) if i + j >= n], vertices=vertices)
    return f, f.dual()


def random_hypergraph(
    n_vertices: int,
    n_edges: int,
    edge_probability: float = 0.3,
    *,
    seed: int | None = None,
) -> Hypergraph:
    """Return a random hypergraph with independent vertex memberships.

    Each edge contains each vertex independently with probability
    ``edge_probability``; empty edges are redrawn.
    """
    _check_count("n_vertices", n_vertices, 1)
    _check_count("n_edges", n_edges, 0)
    if not 0.0 < edge_probability <= 1.0:
        raise ValidationError("edge_probability must lie in (0, 1]")
    rng = random.Random(seed)
    edges = []
    for _ in range(n_edges):
        edge: set[int] = set()
        while not edge:
            edge = {v for v in range(n_vertices) if rng.random() < edge_probability}
        edges.append(edge)
    return Hypergraph(edges, vertices=range(n_vertices))


def sun_graph(k: int) -> dict[str, set[str]]:
    """Return the ``k``-sun as an adjacency dictionary.

    The ``k``-sun has a clique ``c0, ..., c(k-1)`` and an independent set
    ``s0, ..., s(k-1)`` where ``si`` is adjacent to ``ci`` and ``c(i+1)``.
    Suns are chordal but not strongly chordal, and a chordal graph is
    strongly chordal exactly when it contains no sun as an induced subgraph.
    """
    _check_count("k", k, 3)
    adj: dict[str, set[str]] = {f"c{i}": set() for i in range(k)}
    adj.update({f"s{i}": set() for i in range(k)})
    for i in range(k):
        for j in range(i + 1, k):
            adj[f"c{i}"].add(f"c{j}")
            adj[f"c{j}"].add(f"c{i}")
        for c in (f"c{i}", f"c{(i + 1) % k}"):
            adj[f"s{i}"].add(c)
            adj[c].add(f"s{i}")
    return adj
