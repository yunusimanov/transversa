"""The :class:`Hypergraph` data structure."""

from __future__ import annotations

from collections import Counter
from collections.abc import Hashable, Iterable, Iterator
from os import PathLike
from pathlib import Path
from typing import TYPE_CHECKING

from transversa._bits import bits_of, popcount
from transversa.exceptions import ValidationError

if TYPE_CHECKING:
    from transversa.enumeration.api import Algorithm

__all__ = ["Hypergraph"]


def minimize_masks(masks: Iterable[int]) -> list[int]:
    """Return the inclusion-minimal members of a family of bit masks.

    Duplicates are removed. The result is sorted by size and then by value,
    which makes every algorithm that consumes it deterministic.
    """
    kept: list[int] = []
    for mask in sorted(set(masks), key=lambda m: (popcount(m), m)):
        if not any(k & mask == k for k in kept):
            kept.append(mask)
    return kept


class Hypergraph:
    """A finite hypergraph: a vertex set together with a family of edges.

    Parameters
    ----------
    edges : iterable of iterables of hashable
        The edges. Each edge is any iterable of vertices and is stored as a
        ``frozenset``. Repeated edges are kept, so the edge family is a
        multiset; :meth:`minimize` removes repetitions and non-minimal edges.
    vertices : iterable of hashable, optional
        Additional vertices. Vertices that lie in no edge are allowed and are
        relevant, for example, for the transversal polynomial. The vertex order
        is the order of ``vertices`` followed by the order of first appearance
        in ``edges``; it determines the order in which results are produced.

    Examples
    --------
    >>> h = Hypergraph([{1, 2}, {2, 3}, {3, 4}])
    >>> h
    Hypergraph(n_vertices=4, n_edges=3)
    >>> h.is_transversal({2, 3})
    True
    >>> sorted(sorted(t) for t in h.dual())
    [[1, 3], [2, 3], [2, 4]]
    """

    __slots__ = ("_edges", "_index", "_masks", "_vertices")

    def __init__(
        self,
        edges: Iterable[Iterable[Hashable]] = (),
        vertices: Iterable[Hashable] | None = None,
    ) -> None:
        if isinstance(edges, (str, bytes)):
            raise ValidationError("edges must be an iterable of iterables, not a string")
        order: dict[Hashable, int] = {}
        if vertices is not None:
            if isinstance(vertices, (str, bytes)):
                raise ValidationError("vertices must be an iterable, not a string")
            for v in vertices:
                order.setdefault(v, len(order))
        edge_list: list[frozenset[Hashable]] = []
        for edge in edges:
            if isinstance(edge, (str, bytes)):
                raise ValidationError(
                    f"edge {edge!r} is a string; pass an iterable of vertices such as a set"
                )
            try:
                items = (
                    sorted_if_possible(frozenset(edge))
                    if isinstance(edge, (set, frozenset))
                    else list(edge)
                )
                fs = frozenset(items)
            except TypeError as exc:
                raise ValidationError(f"edge {edge!r} is not an iterable of hashables") from exc
            for v in items:
                order.setdefault(v, len(order))
            edge_list.append(fs)
        self._vertices: tuple[Hashable, ...] = tuple(order)
        self._index: dict[Hashable, int] = order
        self._edges: tuple[frozenset[Hashable], ...] = tuple(edge_list)
        self._masks: tuple[int, ...] = tuple(self._mask_unchecked(e) for e in edge_list)

    # ------------------------------------------------------------------
    # Construction helpers
    # ------------------------------------------------------------------
    @classmethod
    def _from_masks(cls, vertices: tuple[Hashable, ...], masks: Iterable[int]) -> Hypergraph:
        """Build a hypergraph over ``vertices`` from edge bit masks."""
        h = cls.__new__(cls)
        h._vertices = vertices
        h._index = {v: i for i, v in enumerate(vertices)}
        mask_tuple = tuple(masks)
        h._masks = mask_tuple
        h._edges = tuple(frozenset(vertices[i] for i in bits_of(m)) for m in mask_tuple)
        return h

    def _mask_unchecked(self, vertices: Iterable[Hashable]) -> int:
        mask = 0
        for v in vertices:
            mask |= 1 << self._index[v]
        return mask

    def _mask(self, vertices: Iterable[Hashable]) -> int:
        """Return the bit mask of a vertex set, rejecting unknown vertices."""
        if isinstance(vertices, (str, bytes)):
            raise ValidationError("a vertex set must be an iterable of vertices, not a string")
        mask = 0
        for v in vertices:
            try:
                mask |= 1 << self._index[v]
            except KeyError:
                raise ValidationError(f"{v!r} is not a vertex of the hypergraph") from None
            except TypeError as exc:
                raise ValidationError(f"{v!r} is not hashable") from exc
        return mask

    def _set(self, mask: int) -> frozenset[Hashable]:
        return frozenset(self._vertices[i] for i in bits_of(mask))

    # ------------------------------------------------------------------
    # Basic properties
    # ------------------------------------------------------------------
    @property
    def vertices(self) -> tuple[Hashable, ...]:
        """The vertices, in the order used by all algorithms."""
        return self._vertices

    @property
    def edges(self) -> tuple[frozenset[Hashable], ...]:
        """The edges, in insertion order, including repetitions."""
        return self._edges

    @property
    def n_vertices(self) -> int:
        """Number of vertices."""
        return len(self._vertices)

    @property
    def n_edges(self) -> int:
        """Number of edges, counting repetitions."""
        return len(self._edges)

    @property
    def rank(self) -> int:
        """Size of the largest edge, or 0 for a hypergraph without edges."""
        return max((len(e) for e in self._edges), default=0)

    def is_simple(self) -> bool:
        """Return whether no edge is contained in, or equal to, another edge.

        Simple hypergraphs are also called Sperner families or clutters. The
        transversal hypergraph of any hypergraph is simple.
        """
        return len(minimize_masks(self._masks)) == len(self._masks)

    def degree(self, vertex: Hashable) -> int:
        """Return the number of edges that contain ``vertex``."""
        bit = self._mask([vertex])
        return sum(1 for m in self._masks if m & bit)

    def incident_edges(self, vertex: Hashable) -> list[frozenset[Hashable]]:
        """Return the edges that contain ``vertex``."""
        bit = self._mask([vertex])
        return [e for e, m in zip(self._edges, self._masks, strict=True) if m & bit]

    # ------------------------------------------------------------------
    # Transversals
    # ------------------------------------------------------------------
    def is_transversal(self, vertices: Iterable[Hashable]) -> bool:
        """Return whether ``vertices`` meets every edge.

        A transversal is also called a hitting set or a vertex cover of the
        hypergraph.
        """
        mask = self._mask(vertices)
        return all(m & mask for m in self._masks)

    def is_minimal_transversal(self, vertices: Iterable[Hashable]) -> bool:
        """Return whether ``vertices`` is an inclusion-minimal transversal.

        A transversal is minimal if every vertex in it is the only vertex of
        the set in at least one edge (its private edge).
        """
        mask = self._mask(vertices)
        if not all(m & mask for m in self._masks):
            return False
        return all(any(m & mask == 1 << i for m in self._masks) for i in bits_of(mask))

    def minimize(self) -> Hypergraph:
        """Return ``min(H)``: the inclusion-minimal edges, without repetitions.

        The vertex set is unchanged. ``H`` and ``min(H)`` have the same
        transversals.

        Examples
        --------
        >>> h = Hypergraph([{1, 2}, {1, 2, 3}, {3}, {1, 2}])
        >>> sorted(sorted(e) for e in h.minimize())
        [[1, 2], [3]]
        """
        return Hypergraph._from_masks(self._vertices, minimize_masks(self._masks))

    def dual(self, algorithm: Algorithm = "mmcs") -> Hypergraph:
        """Return the transversal hypergraph ``Tr(H)``.

        Its edges are the minimal transversals of ``H``. For a simple
        hypergraph, ``Tr(Tr(H)) = H``.

        Parameters
        ----------
        algorithm : {"mmcs", "berge", "fk"}
            Enumeration algorithm; see
            :func:`transversa.minimal_transversals`.
        """
        from transversa.enumeration.api import _transversal_masks

        return Hypergraph._from_masks(
            self._vertices, list(_transversal_masks(self, algorithm=algorithm))
        )

    # ------------------------------------------------------------------
    # Input and output
    # ------------------------------------------------------------------
    @classmethod
    def from_text(cls, text: str) -> Hypergraph:
        r"""Parse a hypergraph from text with one edge per line.

        Vertices on a line are separated by whitespace or commas. Everything
        after ``#`` is a comment and blank lines are ignored. A line that
        contains only ``{}`` denotes the empty edge. Vertex labels are kept
        as strings.

        Examples
        --------
        >>> h = Hypergraph.from_text("a b\nb c  # second edge\n")
        >>> h.vertices
        ('a', 'b', 'c')
        """
        edges: list[list[str]] = []
        for raw in text.splitlines():
            line = raw.split("#", 1)[0].replace(",", " ").strip()
            if not line:
                continue
            edges.append([] if line == "{}" else line.split())
        return cls(edges)

    @classmethod
    def read(cls, path: str | PathLike[str]) -> Hypergraph:
        """Read a hypergraph from a text file in the format of :meth:`from_text`."""
        return cls.from_text(Path(path).read_text(encoding="utf-8"))

    def to_text(self) -> str:
        """Return the hypergraph in the text format of :meth:`from_text`.

        Vertices are written with ``str`` and listed in vertex order, so labels
        must not contain whitespace, commas or ``#``. Vertices that lie in no
        edge are not represented.
        """
        lines = []
        for m in self._masks:
            lines.append(" ".join(str(self._vertices[i]) for i in bits_of(m)) if m else "{}")
        return "\n".join(lines) + ("\n" if lines else "")

    def write(self, path: str | PathLike[str]) -> None:
        """Write the hypergraph to a text file in the format of :meth:`to_text`."""
        Path(path).write_text(self.to_text(), encoding="utf-8")

    # ------------------------------------------------------------------
    # Python protocol
    # ------------------------------------------------------------------
    def __len__(self) -> int:
        return len(self._edges)

    def __iter__(self) -> Iterator[frozenset[Hashable]]:
        return iter(self._edges)

    def __contains__(self, edge: object) -> bool:
        if isinstance(edge, (str, bytes)) or not isinstance(edge, Iterable):
            return False
        try:
            return frozenset(edge) in set(self._edges)
        except TypeError:
            return False

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Hypergraph):
            return NotImplemented
        return set(self._vertices) == set(other._vertices) and Counter(self._edges) == Counter(
            other._edges
        )

    def __hash__(self) -> int:
        return hash((frozenset(self._vertices), frozenset(Counter(self._edges).items())))

    def __repr__(self) -> str:
        return f"Hypergraph(n_vertices={self.n_vertices}, n_edges={self.n_edges})"


def sorted_if_possible(items: frozenset[Hashable]) -> list[Hashable]:
    """Return the items sorted when they are comparable, else in set order.

    Sets carry no order, so vertices that first appear inside a ``set`` are
    added in sorted order whenever possible. This makes the vertex order, and
    with it every result, independent of hash randomization.
    """
    try:
        return sorted(items)  # type: ignore[type-var]
    except TypeError:
        return sorted(items, key=repr)
