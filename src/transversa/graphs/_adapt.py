"""Conversion of graph-like inputs to adjacency dictionaries."""

from __future__ import annotations

from collections.abc import Hashable, Iterable, Mapping
from typing import Any

from transversa.exceptions import ValidationError

__all__ = ["Adjacency", "GraphLike", "as_adjacency"]

Adjacency = dict[Hashable, set[Hashable]]
GraphLike = Any
"""A NetworkX ``Graph`` or a mapping from each vertex to its neighbours."""


def as_adjacency(graph: GraphLike) -> Adjacency:
    """Return a symmetric adjacency dictionary without self-loops.

    Accepts an undirected NetworkX graph (anything with an ``adj`` mapping)
    or a mapping from vertices to iterables of neighbours. Missing reverse
    entries are added, so ``{1: [2]}`` is the graph with the single edge 12.
    The vertex order of the input is preserved.
    """
    if hasattr(graph, "is_directed") and callable(graph.is_directed) and graph.is_directed():
        raise ValidationError("directed graphs are not supported; pass an undirected graph")
    if hasattr(graph, "is_multigraph") and callable(graph.is_multigraph) and graph.is_multigraph():
        raise ValidationError("multigraphs are not supported; pass a simple graph")
    source = graph.adj if hasattr(graph, "adj") else graph
    if not isinstance(source, Mapping):
        raise ValidationError(
            "a graph must be a NetworkX graph or a mapping from vertices to neighbours"
        )
    adjacency: Adjacency = {}
    for u in source:
        adjacency.setdefault(u, set())
    for u, neighbours in source.items():
        if isinstance(neighbours, (str, bytes)) or not isinstance(neighbours, Iterable):
            raise ValidationError(f"the neighbours of {u!r} must be an iterable of vertices")
        for w in neighbours:
            if w == u:
                continue
            adjacency.setdefault(w, set())
            adjacency[u].add(w)
            adjacency[w].add(u)
    return adjacency
