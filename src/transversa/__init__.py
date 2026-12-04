"""transversa: hypergraph dualization, domination and certified recognition."""

from transversa._version import __version__
from transversa.enumeration import (
    DualityResult,
    EnumerationProfile,
    enumeration_profile,
    is_dual,
    minimal_transversals,
    minimum_transversal,
    transversal_hypergraph,
    transversal_number,
)
from transversa.graphs import (
    closed_neighborhood_hypergraph,
    domination_number,
    domination_polynomial,
    edge_hypergraph,
    is_dominating_set,
    minimal_dominating_sets,
    minimal_total_dominating_sets,
    minimum_dominating_set,
    open_neighborhood_hypergraph,
    total_domination_polynomial,
    vertex_cover_polynomial,
)
from transversa.hypergraph import Hypergraph
from transversa.polynomials import (
    Polynomial,
    minimal_transversal_polynomial,
    transversal_polynomial,
)
from transversa.recognition import (
    BetaAcyclicityResult,
    BetaCycle,
    ChordalityResult,
    StronglyChordalResult,
    is_beta_acyclic,
    is_chordal,
    is_strongly_chordal,
)

__all__ = [
    "BetaAcyclicityResult",
    "BetaCycle",
    "ChordalityResult",
    "DualityResult",
    "EnumerationProfile",
    "Hypergraph",
    "Polynomial",
    "StronglyChordalResult",
    "__version__",
    "closed_neighborhood_hypergraph",
    "domination_number",
    "domination_polynomial",
    "edge_hypergraph",
    "enumeration_profile",
    "is_beta_acyclic",
    "is_chordal",
    "is_dominating_set",
    "is_dual",
    "is_strongly_chordal",
    "minimal_dominating_sets",
    "minimal_total_dominating_sets",
    "minimal_transversal_polynomial",
    "minimal_transversals",
    "minimum_dominating_set",
    "minimum_transversal",
    "open_neighborhood_hypergraph",
    "total_domination_polynomial",
    "transversal_hypergraph",
    "transversal_number",
    "transversal_polynomial",
    "vertex_cover_polynomial",
]
