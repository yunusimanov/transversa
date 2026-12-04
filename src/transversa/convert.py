"""Conversion between transversa hypergraphs and NetworkX graphs.

NetworkX is an optional dependency, installed with
``pip install "transversa[networkx]"``. All graph functions in transversa
also accept NetworkX graphs directly.
"""

from __future__ import annotations

from typing import Any

from transversa.exceptions import ValidationError
from transversa.graphs._adapt import GraphLike, as_adjacency
from transversa.graphs.hypergraphs import edge_hypergraph
from transversa.hypergraph import Hypergraph

__all__ = ["from_incidence_graph", "from_networkx", "to_incidence_graph", "to_networkx"]


def _networkx() -> Any:
    try:
        import networkx
    except ImportError as exc:  # pragma: no cover - depends on the environment
        raise ImportError(
            'this function needs NetworkX; install it with pip install "transversa[networkx]"'
        ) from exc
    return networkx


def to_incidence_graph(hypergraph: Hypergraph) -> Any:
    """Return the bipartite incidence graph as a ``networkx.Graph``.

    Vertex nodes keep their labels and get the attribute ``bipartite=0``.
    Edge ``j`` becomes the node ``("edge", j)`` with ``bipartite=1`` and the
    attribute ``members`` holding the edge as a frozenset. The hypergraph is
    beta-acyclic exactly when this graph is chordal bipartite.

    Examples
    --------
    >>> g = to_incidence_graph(Hypergraph([{1, 2}, {2, 3}]))
    >>> sorted(g.neighbors(("edge", 0)))
    [1, 2]
    """
    nx = _networkx()
    graph = nx.Graph()
    for v in hypergraph.vertices:
        if isinstance(v, tuple) and len(v) == 2 and v[0] == "edge":
            raise ValidationError(f"vertex label {v!r} collides with the edge node names")
        graph.add_node(v, bipartite=0)
    for j, edge in enumerate(hypergraph.edges):
        graph.add_node(("edge", j), bipartite=1, members=edge)
        graph.add_edges_from((("edge", j), v) for v in edge)
    return graph


def from_incidence_graph(graph: Any) -> Hypergraph:
    """Rebuild a hypergraph from a bipartite incidence graph.

    Nodes with the attribute ``bipartite=1`` become edges and all other
    nodes become vertices, which is the convention of NetworkX's bipartite
    module and of :func:`to_incidence_graph`.
    """
    adj = as_adjacency(graph)
    side = dict(graph.nodes(data="bipartite", default=0))
    vertices = [v for v in adj if side.get(v, 0) != 1]
    edges = [adj[e] for e in adj if side.get(e, 0) == 1]
    for e in edges:
        if any(side.get(v, 0) == 1 for v in e):
            raise ValidationError("the incidence graph has an edge between two hyperedge nodes")
    return Hypergraph(edges, vertices=vertices)


def from_networkx(graph: GraphLike) -> Hypergraph:
    """Return a graph as a 2-uniform hypergraph, keeping isolated vertices.

    Examples
    --------
    >>> import networkx as nx
    >>> from_networkx(nx.path_graph(3))
    Hypergraph(n_vertices=3, n_edges=2)
    """
    return edge_hypergraph(graph)


def to_networkx(hypergraph: Hypergraph) -> Any:
    """Return a 2-uniform hypergraph as a ``networkx.Graph``.

    Raises
    ------
    ValidationError
        If some edge does not have exactly two vertices. Use
        :func:`to_incidence_graph` for general hypergraphs.
    """
    nx = _networkx()
    if any(len(e) != 2 for e in hypergraph.edges):
        raise ValidationError(
            "only hypergraphs whose edges have two vertices are graphs; "
            "use to_incidence_graph for the general case"
        )
    graph = nx.Graph()
    graph.add_nodes_from(hypergraph.vertices)
    graph.add_edges_from(tuple(e) for e in hypergraph.edges)
    return graph
