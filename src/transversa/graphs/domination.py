"""Dominating sets of graphs through the transversal hypergraph.

A set ``D`` dominates a graph when every vertex is in ``D`` or adjacent to
it, that is, when ``D`` meets every closed neighbourhood ``N[v]``. The minimal
dominating sets of a graph are therefore the minimal transversals of its
closed neighbourhood hypergraph, and enumerating them is exactly as hard as
general hypergraph dualization (Kante, Limouzy, Mary and Nourine, 2014).
"""

from __future__ import annotations

from collections.abc import Hashable, Iterable, Iterator

from transversa.enumeration.api import Algorithm, minimal_transversals, minimum_transversal
from transversa.graphs._adapt import GraphLike
from transversa.graphs.hypergraphs import (
    closed_neighborhood_hypergraph,
    edge_hypergraph,
    open_neighborhood_hypergraph,
)
from transversa.polynomials import Polynomial, transversal_polynomial

__all__ = [
    "domination_number",
    "domination_polynomial",
    "is_dominating_set",
    "minimal_dominating_sets",
    "minimal_total_dominating_sets",
    "minimum_dominating_set",
    "total_domination_polynomial",
    "vertex_cover_polynomial",
]


def is_dominating_set(graph: GraphLike, vertices: Iterable[Hashable]) -> bool:
    """Return whether ``vertices`` dominates the graph.

    Examples
    --------
    >>> path = {1: [2], 2: [3], 3: [4], 4: []}
    >>> is_dominating_set(path, {2, 3}), is_dominating_set(path, {1, 2})
    (True, False)
    """
    return closed_neighborhood_hypergraph(graph).is_transversal(vertices)


def minimal_dominating_sets(
    graph: GraphLike,
    algorithm: Algorithm = "mmcs",
    *,
    max_size: int | None = None,
    limit: int | None = None,
) -> Iterator[frozenset[Hashable]]:
    """Enumerate the inclusion-minimal dominating sets of a graph.

    Parameters
    ----------
    graph : networkx.Graph or mapping
        An undirected graph.
    algorithm, max_size, limit
        As in :func:`transversa.minimal_transversals`.

    Examples
    --------
    >>> import networkx as nx
    >>> sorted(sorted(d) for d in minimal_dominating_sets(nx.path_graph(4)))
    [[0, 2], [0, 3], [1, 2], [1, 3]]
    """
    h = closed_neighborhood_hypergraph(graph)
    return minimal_transversals(h, algorithm, max_size=max_size, limit=limit)


def minimal_total_dominating_sets(
    graph: GraphLike,
    algorithm: Algorithm = "mmcs",
    *,
    max_size: int | None = None,
    limit: int | None = None,
) -> Iterator[frozenset[Hashable]]:
    """Enumerate the minimal total dominating sets of a graph.

    A total dominating set contains a neighbour of every vertex, including
    the vertices in the set. A graph with an isolated vertex has none.
    """
    h = open_neighborhood_hypergraph(graph)
    return minimal_transversals(h, algorithm, max_size=max_size, limit=limit)


def minimum_dominating_set(graph: GraphLike) -> frozenset[Hashable]:
    """Return one dominating set of minimum size.

    Examples
    --------
    >>> import networkx as nx
    >>> len(minimum_dominating_set(nx.cycle_graph(7)))
    3
    """
    result = minimum_transversal(closed_neighborhood_hypergraph(graph))
    return frozenset() if result is None else result


def domination_number(graph: GraphLike) -> int:
    """Return the domination number ``gamma(G)``.

    Examples
    --------
    >>> import networkx as nx
    >>> domination_number(nx.petersen_graph())
    3
    """
    return len(minimum_dominating_set(graph))


def domination_polynomial(graph: GraphLike) -> Polynomial:
    """Return the domination polynomial ``D(G; x) = sum_k d(G, k) x^k``.

    ``d(G, k)`` is the number of dominating sets with ``k`` vertices. The
    lowest degree is the domination number and ``D(G; 1)`` counts all
    dominating sets.

    Examples
    --------
    >>> import networkx as nx
    >>> str(domination_polynomial(nx.path_graph(3)))
    'x^3 + 3x^2 + x'
    >>> str(domination_polynomial(nx.cycle_graph(4)))
    'x^4 + 4x^3 + 6x^2'
    """
    return transversal_polynomial(closed_neighborhood_hypergraph(graph))


def total_domination_polynomial(graph: GraphLike) -> Polynomial:
    """Return the total domination polynomial of a graph.

    It is zero when the graph has an isolated vertex.

    Examples
    --------
    >>> import networkx as nx
    >>> str(total_domination_polynomial(nx.path_graph(3)))
    'x^3 + 2x^2'
    """
    return transversal_polynomial(open_neighborhood_hypergraph(graph))


def vertex_cover_polynomial(graph: GraphLike) -> Polynomial:
    """Return the vertex cover polynomial ``sum_k c(G, k) x^k``.

    ``c(G, k)`` is the number of ``k``-element vertex covers. By
    complementation it encodes the independence polynomial:
    ``c(G, k) = i(G, n - k)``.

    Examples
    --------
    >>> import networkx as nx
    >>> str(vertex_cover_polynomial(nx.path_graph(3)))
    'x^3 + 3x^2 + x'
    """
    return transversal_polynomial(edge_hypergraph(graph))
