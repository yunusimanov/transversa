"""Domination in graphs and the hypergraphs associated with a graph.

Every function accepts an undirected NetworkX graph or a mapping from each
vertex to an iterable of its neighbours.
"""

from transversa.graphs.domination import (
    domination_number,
    domination_polynomial,
    is_dominating_set,
    minimal_dominating_sets,
    minimal_total_dominating_sets,
    minimum_dominating_set,
    total_domination_polynomial,
    vertex_cover_polynomial,
)
from transversa.graphs.hypergraphs import (
    closed_neighborhood_hypergraph,
    edge_hypergraph,
    open_neighborhood_hypergraph,
)

__all__ = [
    "closed_neighborhood_hypergraph",
    "domination_number",
    "domination_polynomial",
    "edge_hypergraph",
    "is_dominating_set",
    "minimal_dominating_sets",
    "minimal_total_dominating_sets",
    "minimum_dominating_set",
    "open_neighborhood_hypergraph",
    "total_domination_polynomial",
    "vertex_cover_polynomial",
]
