"""Recognition of beta-acyclic hypergraphs with certificates.

A *beta-cycle* of a hypergraph is a sequence ``x1, E1, x2, E2, ..., xk, Ek``
with ``k >= 3`` distinct vertices and distinct edges such that each ``xi``
lies in ``E(i-1)`` and ``Ei`` (with ``E0 = Ek``) and in no other edge of the
sequence. A hypergraph is *beta-acyclic* when it has no beta-cycle.
Equivalently its incidence graph is chordal bipartite, its incidence matrix
is totally balanced, and every partial hypergraph is alpha-acyclic.

A vertex is a *nest point* when the edges containing it are totally ordered
by inclusion. A hypergraph is beta-acyclic exactly when its vertices can be
removed one by one so that each removed vertex is a nest point of what
remains (Duris, 2012); this *beta-elimination order* is the positive
certificate. A beta-cycle is the negative certificate. Both are checked by
:meth:`BetaAcyclicityResult.verify` without trusting the algorithm.
"""

from __future__ import annotations

from collections.abc import Hashable
from dataclasses import dataclass
from itertools import pairwise

from transversa._bits import bits_of
from transversa.exceptions import CertificateError, ValidationError
from transversa.hypergraph import Hypergraph
from transversa.recognition._cycles import find_induced_cycle

__all__ = ["BetaAcyclicityResult", "BetaCycle", "is_beta_acyclic"]


@dataclass(frozen=True)
class BetaCycle:
    """A beta-cycle ``x1, E1, ..., xk, Ek`` of a hypergraph.

    Attributes
    ----------
    vertices : tuple
        ``(x1, ..., xk)``.
    edge_indices : tuple of int
        Positions of ``E1, ..., Ek`` in :attr:`Hypergraph.edges`.
    edges : tuple of frozenset
        ``(E1, ..., Ek)``.
    """

    vertices: tuple[Hashable, ...]
    edge_indices: tuple[int, ...]
    edges: tuple[frozenset[Hashable], ...]

    def __len__(self) -> int:
        return len(self.vertices)

    def verify(self, hypergraph: Hypergraph) -> None:
        """Raise :class:`CertificateError` unless this is a beta-cycle of ``hypergraph``."""
        k = len(self.vertices)
        if k < 3 or len(self.edge_indices) != k or len(self.edges) != k:
            raise CertificateError("a beta-cycle needs at least three vertices and edges")
        if len(set(self.vertices)) != k or len(set(self.edge_indices)) != k:
            raise CertificateError("a beta-cycle uses distinct vertices and distinct edges")
        for idx, edge in zip(self.edge_indices, self.edges, strict=True):
            if not 0 <= idx < hypergraph.n_edges or hypergraph.edges[idx] != edge:
                raise CertificateError(f"edge {idx} does not match the hypergraph")
        for i, x in enumerate(self.vertices):
            for j, edge in enumerate(self.edges):
                should_contain = j in (i, (i - 1) % k)
                if (x in edge) != should_contain:
                    raise CertificateError(
                        f"vertex {x!r} {'must' if should_contain else 'must not'} lie in edge "
                        f"{self.edge_indices[j]}"
                    )


@dataclass(frozen=True)
class BetaAcyclicityResult:
    """Outcome of :func:`is_beta_acyclic`.

    Attributes
    ----------
    acyclic : bool
        Whether the hypergraph is beta-acyclic.
    elimination_order : tuple or None
        A beta-elimination order (every vertex, each a nest point of the
        hypergraph induced by the later ones) when acyclic.
    cycle : BetaCycle or None
        A beta-cycle when not acyclic.
    """

    acyclic: bool
    elimination_order: tuple[Hashable, ...] | None = None
    cycle: BetaCycle | None = None

    def __bool__(self) -> bool:
        return self.acyclic

    def verify(self, hypergraph: Hypergraph) -> None:
        """Check the certificate against ``hypergraph``.

        Raises
        ------
        CertificateError
            If the certificate does not prove the stated answer.
        """
        if not self.acyclic:
            if self.cycle is None:
                raise CertificateError("a negative answer needs a beta-cycle")
            self.cycle.verify(hypergraph)
            return
        order = self.elimination_order
        if (
            order is None
            or len(order) != hypergraph.n_vertices
            or set(order) != set(hypergraph.vertices)
        ):
            raise CertificateError("the elimination order must list every vertex once")
        masks = list(hypergraph._masks)
        for v in order:
            bit = hypergraph._mask([v])
            if not _is_nest_point(masks, bit):
                raise CertificateError(f"{v!r} is not a nest point when it is eliminated")
            masks = [m & ~bit for m in masks]


def _is_nest_point(masks: list[int], bit: int) -> bool:
    containing = sorted({m for m in masks if m & bit}, key=lambda m: m.bit_count())
    return all(a & b == a for a, b in pairwise(containing))


def _incidence_adjacency(hypergraph: Hypergraph) -> dict[int, set[int]]:
    """Incidence graph with vertex ``i`` as node ``i`` and edge ``j`` as ``n + j``."""
    n = hypergraph.n_vertices
    adj: dict[int, set[int]] = {i: set() for i in range(n + hypergraph.n_edges)}
    for j, m in enumerate(hypergraph._masks):
        for i in bits_of(m):
            adj[i].add(n + j)
            adj[n + j].add(i)
    return adj


def is_beta_acyclic(hypergraph: Hypergraph) -> BetaAcyclicityResult:
    """Decide beta-acyclicity and return a verifiable certificate.

    Nest points are eliminated greedily, which is correct because
    beta-acyclicity is preserved under vertex deletion and every non-empty
    beta-acyclic hypergraph has a nest point. If the elimination gets stuck,
    a beta-cycle is extracted from a chordless cycle of length at least six
    in the incidence graph.

    Examples
    --------
    >>> result = is_beta_acyclic(Hypergraph([{1, 2, 3}, {2, 3}, {3, 4}]))
    >>> result.acyclic, result.elimination_order
    (True, (1, 2, 3, 4))
    >>> triangle = Hypergraph([{1, 2}, {2, 3}, {1, 3}])
    >>> cycle = is_beta_acyclic(triangle).cycle
    >>> len(cycle)
    3

    A hypergraph can be alpha-acyclic without being beta-acyclic: adding
    the edge ``{1, 2, 3}`` covers the triangle but does not remove the
    beta-cycle.

    >>> bool(is_beta_acyclic(Hypergraph([{1, 2}, {2, 3}, {1, 3}, {1, 2, 3}])))
    False
    """
    if not isinstance(hypergraph, Hypergraph):
        raise ValidationError(f"expected a Hypergraph, got {type(hypergraph).__name__}")
    masks = list(hypergraph._masks)
    remaining = list(range(hypergraph.n_vertices))
    order: list[int] = []
    while remaining:
        for v in remaining:
            if _is_nest_point(masks, 1 << v):
                break
        else:
            break
        order.append(v)
        remaining.remove(v)
        masks = [m & ~(1 << v) for m in masks]
    if not remaining:
        return BetaAcyclicityResult(
            acyclic=True, elimination_order=tuple(hypergraph.vertices[i] for i in order)
        )

    n = hypergraph.n_vertices
    nodes = find_induced_cycle(_incidence_adjacency(hypergraph), bipartite_long=True)
    if nodes is None:  # pragma: no cover - contradicts the theorem
        raise RuntimeError("no beta-cycle found although the elimination got stuck")
    start = next(i for i, node in enumerate(nodes) if node < n)
    nodes = nodes[start:] + nodes[:start]
    vertex_nodes = nodes[0::2]
    edge_nodes = [x - n for x in nodes[1::2]]
    cycle = BetaCycle(
        vertices=tuple(hypergraph.vertices[i] for i in vertex_nodes),
        edge_indices=tuple(edge_nodes),
        edges=tuple(hypergraph.edges[j] for j in edge_nodes),
    )
    return BetaAcyclicityResult(acyclic=False, cycle=cycle)
