"""Recognition of chordal graphs with certificates.

A graph is chordal when every cycle of length at least four has a chord.
Equivalently it has a *perfect elimination ordering*: an ordering of the
vertices in which the later neighbours of every vertex form a clique. Maximum
cardinality search (Tarjan and Yannakakis, 1984) produces such an ordering
whenever one exists. The negative certificate is a *hole*, a chordless cycle
of length at least four.
"""

from __future__ import annotations

from collections.abc import Hashable, Mapping, Sequence, Set
from dataclasses import dataclass

from transversa.exceptions import CertificateError
from transversa.graphs._adapt import GraphLike, as_adjacency
from transversa.recognition._common import check_chordless_cycle
from transversa.recognition._cycles import find_induced_cycle

__all__ = ["ChordalityResult", "is_chordal"]


@dataclass(frozen=True)
class ChordalityResult:
    """Outcome of :func:`is_chordal`.

    Attributes
    ----------
    chordal : bool
        Whether the graph is chordal.
    elimination_order : tuple or None
        A perfect elimination ordering when chordal.
    hole : tuple or None
        A chordless cycle of length at least four when not chordal.
    """

    chordal: bool
    elimination_order: tuple[Hashable, ...] | None = None
    hole: tuple[Hashable, ...] | None = None

    def __bool__(self) -> bool:
        return self.chordal

    def verify(self, graph: GraphLike) -> None:
        """Check the certificate against ``graph``.

        Raises
        ------
        CertificateError
            If the certificate does not prove the stated answer.
        """
        adj = as_adjacency(graph)
        if not self.chordal:
            if self.hole is None:
                raise CertificateError("a negative answer needs a hole")
            check_chordless_cycle(adj, self.hole, 4)
            return
        if self.elimination_order is None:
            raise CertificateError("a positive answer needs an elimination ordering")
        _check_ordering(adj, self.elimination_order)
        if not _is_perfect_elimination(adj, self.elimination_order):
            raise CertificateError("the ordering is not a perfect elimination ordering")


def _check_ordering(adj: Mapping[Hashable, Set[Hashable]], order: Sequence[Hashable]) -> None:
    if len(order) != len(adj) or set(order) != set(adj):
        raise CertificateError("the ordering must list every vertex exactly once")


def _is_perfect_elimination(
    adj: Mapping[Hashable, Set[Hashable]], order: Sequence[Hashable]
) -> bool:
    position = {v: i for i, v in enumerate(order)}
    for v in order:
        later = [w for w in adj[v] if position[w] > position[v]]
        if not later:
            continue
        parent = min(later, key=position.__getitem__)
        for w in later:
            if w != parent and w not in adj[parent]:
                return False
    return True


def _maximum_cardinality_search(adj: Mapping[Hashable, Set[Hashable]]) -> list[Hashable]:
    weight = dict.fromkeys(adj, 0)
    numbered: set[Hashable] = set()
    visit: list[Hashable] = []
    for _ in range(len(adj)):
        v = max((u for u in adj if u not in numbered), key=weight.__getitem__)
        numbered.add(v)
        visit.append(v)
        for w in adj[v]:
            if w not in numbered:
                weight[w] += 1
    return visit[::-1]


def is_chordal(graph: GraphLike) -> ChordalityResult:
    """Decide chordality and return a verifiable certificate.

    Parameters
    ----------
    graph : networkx.Graph or mapping
        An undirected graph.

    Returns
    -------
    ChordalityResult
        A perfect elimination ordering, or a hole.

    Examples
    --------
    >>> import networkx as nx
    >>> bool(is_chordal(nx.complete_graph(4)))
    True
    >>> result = is_chordal(nx.cycle_graph(5))
    >>> result.chordal, len(result.hole)
    (False, 5)
    """
    adj = as_adjacency(graph)
    order = _maximum_cardinality_search(adj)
    if _is_perfect_elimination(adj, order):
        return ChordalityResult(chordal=True, elimination_order=tuple(order))
    hole = find_induced_cycle(adj)
    if hole is None:  # pragma: no cover - contradicts the theorem
        raise RuntimeError("no hole found although the graph is not chordal")
    return ChordalityResult(chordal=False, hole=tuple(hole))
