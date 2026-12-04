"""Recognition of strongly chordal graphs with certificates.

A graph is strongly chordal when it is chordal and every even cycle of
length at least six has an *odd chord*, one that splits the cycle into two
odd paths. Strongly chordal graphs include trees, interval graphs, block
graphs and directed path graphs, and are exactly the graphs on which many
domination problems become polynomial.

Farber (1983) gave two characterizations used here:

* A vertex ``v`` is *simple* when the closed neighbourhoods of the vertices
  in ``N[v]`` are totally ordered by inclusion. A graph is strongly chordal
  exactly when its vertices can be eliminated one by one, each simple in the
  graph induced by the remaining ones. Such a *simple elimination ordering*
  is the positive certificate.
* A graph is strongly chordal exactly when its closed neighbourhood
  hypergraph is totally balanced, that is, beta-acyclic. A beta-cycle of
  ``N[.]`` is therefore a negative certificate. When the graph is not even
  chordal, a hole is returned instead, which is easier to inspect.

The textbook forbidden subgraphs are the holes and the *suns*; a beta-cycle
of the neighbourhood hypergraph certifies the same fact and is checkable in
linear time.
"""

from __future__ import annotations

from collections.abc import Hashable, Mapping, Sequence, Set
from dataclasses import dataclass
from itertools import pairwise

from transversa.exceptions import CertificateError
from transversa.graphs._adapt import GraphLike, as_adjacency
from transversa.graphs.hypergraphs import closed_neighborhood_hypergraph
from transversa.recognition._common import check_chordless_cycle
from transversa.recognition.beta import BetaCycle, is_beta_acyclic
from transversa.recognition.chordal import is_chordal

__all__ = ["StronglyChordalResult", "is_strongly_chordal"]


@dataclass(frozen=True)
class StronglyChordalResult:
    """Outcome of :func:`is_strongly_chordal`.

    Attributes
    ----------
    strongly_chordal : bool
        Whether the graph is strongly chordal.
    elimination_order : tuple or None
        A simple elimination ordering when strongly chordal.
    hole : tuple or None
        A chordless cycle of length at least four when the graph is not
        chordal.
    neighborhood_cycle : BetaCycle or None
        When the graph is chordal but not strongly chordal: a beta-cycle of
        the closed neighbourhood hypergraph. Edge ``i`` of that hypergraph is
        ``N[v]`` for the ``i``-th vertex ``v`` of the graph, so the
        attribute :attr:`centers` names the vertices whose neighbourhoods
        form the cycle.
    """

    strongly_chordal: bool
    elimination_order: tuple[Hashable, ...] | None = None
    hole: tuple[Hashable, ...] | None = None
    neighborhood_cycle: BetaCycle | None = None
    centers: tuple[Hashable, ...] | None = None

    def __bool__(self) -> bool:
        return self.strongly_chordal

    def verify(self, graph: GraphLike) -> None:
        """Check the certificate against ``graph``.

        Raises
        ------
        CertificateError
            If the certificate does not prove the stated answer.
        """
        adj = as_adjacency(graph)
        if self.strongly_chordal:
            order = self.elimination_order
            if order is None or len(order) != len(adj) or set(order) != set(adj):
                raise CertificateError("the ordering must list every vertex exactly once")
            remaining = set(adj)
            for v in order:
                if not _is_simple(adj, v, remaining):
                    raise CertificateError(f"{v!r} is not simple when it is eliminated")
                remaining.discard(v)
            return
        if self.hole is not None:
            check_chordless_cycle(adj, self.hole, 4)
            return
        if self.neighborhood_cycle is None:
            raise CertificateError("a negative answer needs a hole or a neighbourhood cycle")
        self.neighborhood_cycle.verify(closed_neighborhood_hypergraph(adj))


def _is_simple(
    adj: Mapping[Hashable, Set[Hashable]], v: Hashable, remaining: Set[Hashable]
) -> bool:
    closed = [frozenset(({u} | adj[u]) & remaining) for u in ({v} | adj[v]) & remaining]
    closed.sort(key=len)
    return all(a <= b for a, b in pairwise(closed))


def _simple_elimination(adj: Mapping[Hashable, Set[Hashable]]) -> Sequence[Hashable] | None:
    remaining = set(adj)
    order: list[Hashable] = []
    while remaining:
        for v in adj:
            if v in remaining and _is_simple(adj, v, remaining):
                break
        else:
            return None
        order.append(v)
        remaining.discard(v)
    return order


def is_strongly_chordal(graph: GraphLike) -> StronglyChordalResult:
    """Decide whether a graph is strongly chordal, with a certificate.

    Simple vertices are eliminated greedily. This is correct because the
    class is hereditary and every strongly chordal graph has a simple vertex,
    so the greedy procedure can only get stuck on a graph outside the class.

    Examples
    --------
    >>> import networkx as nx
    >>> bool(is_strongly_chordal(nx.balanced_tree(2, 3)))
    True

    The 3-sun is chordal but not strongly chordal:

    >>> from transversa.datasets import sun_graph
    >>> result = is_strongly_chordal(sun_graph(3))
    >>> result.strongly_chordal, result.hole is None, len(result.neighborhood_cycle)
    (False, True, 3)
    """
    adj = as_adjacency(graph)
    order = _simple_elimination(adj)
    if order is not None:
        return StronglyChordalResult(strongly_chordal=True, elimination_order=tuple(order))
    chordality = is_chordal(adj)
    if not chordality:
        return StronglyChordalResult(strongly_chordal=False, hole=chordality.hole)
    beta = is_beta_acyclic(closed_neighborhood_hypergraph(adj))
    if beta.cycle is None:  # pragma: no cover - contradicts Farber's theorem
        raise RuntimeError("no neighbourhood beta-cycle found for a non strongly chordal graph")
    vertices = list(adj)
    return StronglyChordalResult(
        strongly_chordal=False,
        neighborhood_cycle=beta.cycle,
        centers=tuple(vertices[i] for i in beta.cycle.edge_indices),
    )
