"""Hypergraphs associated with a graph."""

from __future__ import annotations

from transversa.graphs._adapt import GraphLike, as_adjacency
from transversa.hypergraph import Hypergraph

__all__ = [
    "closed_neighborhood_hypergraph",
    "edge_hypergraph",
    "open_neighborhood_hypergraph",
]


def closed_neighborhood_hypergraph(graph: GraphLike) -> Hypergraph:
    """Return the hypergraph whose edges are the closed neighbourhoods ``N[v]``.

    Edge ``i`` is the closed neighbourhood of the ``i``-th vertex. Its
    transversals are exactly the dominating sets of the graph.

    Examples
    --------
    >>> h = closed_neighborhood_hypergraph({1: [2], 2: [3], 3: []})
    >>> [sorted(e) for e in h.edges]
    [[1, 2], [1, 2, 3], [2, 3]]
    """
    adj = as_adjacency(graph)
    return Hypergraph([{v, *adj[v]} for v in adj], vertices=adj)


def open_neighborhood_hypergraph(graph: GraphLike) -> Hypergraph:
    """Return the hypergraph whose edges are the open neighbourhoods ``N(v)``.

    Its transversals are the total dominating sets of the graph. An isolated
    vertex gives an empty edge, so such a graph has no total dominating set.
    """
    adj = as_adjacency(graph)
    return Hypergraph([set(adj[v]) for v in adj], vertices=adj)


def edge_hypergraph(graph: GraphLike) -> Hypergraph:
    """Return the graph itself as a 2-uniform hypergraph.

    Its transversals are the vertex covers of the graph and its minimal
    transversals are the complements of the maximal independent sets.
    """
    adj = as_adjacency(graph)
    order = {v: i for i, v in enumerate(adj)}
    edges = [{u, w} for u in adj for w in adj[u] if order[u] < order[w]]
    return Hypergraph(edges, vertices=adj)
