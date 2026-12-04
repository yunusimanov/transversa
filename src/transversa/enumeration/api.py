"""Public interface for minimal transversals and duality."""

from __future__ import annotations

import time
from collections import Counter
from collections.abc import Hashable, Iterator
from dataclasses import dataclass, field
from typing import Literal

from transversa._bits import popcount
from transversa.enumeration.berge import berge_masks
from transversa.enumeration.fk import fk_masks, fk_witness, shrink_transversal
from transversa.enumeration.mmcs import mmcs_masks
from transversa.exceptions import CertificateError, ValidationError
from transversa.hypergraph import Hypergraph, minimize_masks

__all__ = [
    "Algorithm",
    "DualityResult",
    "EnumerationProfile",
    "enumeration_profile",
    "is_dual",
    "minimal_transversals",
    "minimum_transversal",
    "transversal_hypergraph",
    "transversal_number",
]

Algorithm = Literal["mmcs", "berge", "fk"]
_ALGORITHMS = ("mmcs", "berge", "fk")


def _check_limit(name: str, value: int | None) -> None:
    if value is not None and (isinstance(value, bool) or not isinstance(value, int) or value < 0):
        raise ValidationError(f"{name} must be a non-negative integer or None, got {value!r}")


def _transversal_masks(
    hypergraph: Hypergraph, algorithm: str = "mmcs", max_size: int | None = None
) -> Iterator[int]:
    if not isinstance(hypergraph, Hypergraph):
        raise ValidationError(f"expected a Hypergraph, got {type(hypergraph).__name__}")
    if algorithm not in _ALGORITHMS:
        raise ValidationError(f"algorithm must be one of {_ALGORITHMS}, got {algorithm!r}")
    _check_limit("max_size", max_size)
    masks = hypergraph._masks
    n = hypergraph.n_vertices
    if algorithm == "mmcs":
        yield from mmcs_masks(masks, n, max_size=max_size)
        return
    source = berge_masks(masks) if algorithm == "berge" else fk_masks(masks, n)
    for t in source:
        if max_size is None or popcount(t) <= max_size:
            yield t


def minimal_transversals(
    hypergraph: Hypergraph,
    algorithm: Algorithm = "mmcs",
    *,
    max_size: int | None = None,
    limit: int | None = None,
) -> Iterator[frozenset[Hashable]]:
    """Enumerate the minimal transversals (minimal hitting sets) of a hypergraph.

    A transversal is a set of vertices that meets every edge. The minimal
    ones are the edges of the transversal hypergraph ``Tr(H)``. Results are
    produced lazily, so the first transversals are available long before the
    enumeration ends.

    Parameters
    ----------
    hypergraph : Hypergraph
        The input. Repeated or non-minimal edges are allowed.
    algorithm : {"mmcs", "berge", "fk"}
        ``"mmcs"`` (default) is the depth-first algorithm of Murakami and
        Uno, the fastest in practice, with memory linear in the input.
        ``"fk"`` generates each new transversal with a Fredman-Khachiyan
        duality test and therefore has a proven quasi-polynomial delay.
        ``"berge"`` is Berge's sequential method, a simple reference.
    max_size : int, optional
        Only transversals with at most this many vertices are produced. With
        ``"mmcs"`` the search is pruned, which can be much faster than
        filtering.
    limit : int, optional
        Stop after this many transversals.

    Yields
    ------
    frozenset
        Each minimal transversal exactly once.

    Examples
    --------
    >>> h = Hypergraph([{"a", "b"}, {"b", "c"}, {"c", "d"}])
    >>> sorted(sorted(t) for t in minimal_transversals(h))
    [['a', 'c'], ['b', 'c'], ['b', 'd']]
    >>> sorted(sorted(t) for t in minimal_transversals(h, "fk"))
    [['a', 'c'], ['b', 'c'], ['b', 'd']]
    """
    _check_limit("limit", limit)
    for produced, mask in enumerate(_transversal_masks(hypergraph, algorithm, max_size)):
        if limit is not None and produced >= limit:
            return
        yield hypergraph._set(mask)


def transversal_hypergraph(hypergraph: Hypergraph, algorithm: Algorithm = "mmcs") -> Hypergraph:
    """Return ``Tr(H)``, the hypergraph of minimal transversals.

    This is the same as :meth:`Hypergraph.dual`. The vertex set is kept.

    Examples
    --------
    >>> h = Hypergraph([{1, 2}, {3, 4}])
    >>> sorted(sorted(e) for e in transversal_hypergraph(h))
    [[1, 3], [1, 4], [2, 3], [2, 4]]
    """
    return hypergraph.dual(algorithm)


def transversal_number(hypergraph: Hypergraph) -> int | None:
    """Return the transversal number ``tau(H)``: the size of a smallest transversal.

    Returns ``None`` when the hypergraph has an empty edge, since then no
    transversal exists.

    Examples
    --------
    >>> transversal_number(Hypergraph([{1, 2}, {2, 3}, {3, 4}]))
    2
    """
    t = minimum_transversal(hypergraph)
    return None if t is None else len(t)


def minimum_transversal(hypergraph: Hypergraph) -> frozenset[Hashable] | None:
    """Return one transversal of minimum size, or ``None`` if none exists.

    The search runs MMCS with increasing size bounds, so it stops as soon as
    the optimum size is reached. The problem is NP-hard in general.

    Examples
    --------
    >>> sorted(minimum_transversal(Hypergraph([{1, 2}, {2, 3}, {3, 4}])))
    [1, 3]
    """
    if not isinstance(hypergraph, Hypergraph):
        raise ValidationError(f"expected a Hypergraph, got {type(hypergraph).__name__}")
    masks = minimize_masks(hypergraph._masks)
    if 0 in masks:
        return None
    for size in range(hypergraph.n_vertices + 1):
        for mask in mmcs_masks(masks, hypergraph.n_vertices, max_size=size):
            return hypergraph._set(mask)
    return None  # pragma: no cover - a transversal of size n always exists


@dataclass(frozen=True)
class DualityResult:
    """Outcome of :func:`is_dual` with a certificate for a negative answer.

    Attributes
    ----------
    dual : bool
        Whether ``G`` is the transversal hypergraph of ``F``.
    missing : frozenset or None
        A minimal transversal of ``F`` that is not an edge of ``G``.
    extra : frozenset or None
        An edge of ``G`` that is not a minimal transversal of ``F``, or that
        occurs more than once in ``G``.
    """

    dual: bool
    missing: frozenset[Hashable] | None = None
    extra: frozenset[Hashable] | None = None

    def __bool__(self) -> bool:
        return self.dual

    def verify(self, f: Hypergraph, g: Hypergraph) -> None:
        """Check the certificate against the two hypergraphs.

        Raises
        ------
        CertificateError
            If the certificate does not prove the stated answer. A positive
            answer is checked by recomputing ``Tr(F)`` with MMCS.
        """
        union = Hypergraph(list(f.edges), vertices=[*f.vertices, *g.vertices])
        if self.dual:
            expected = Counter(minimal_transversals(union))
            if expected != Counter(g.edges):
                raise CertificateError("G is not the transversal hypergraph of F")
            return
        if self.missing is not None:
            if not union.is_minimal_transversal(self.missing) or self.missing in g:
                raise CertificateError("missing set is not a minimal transversal outside G")
            return
        if self.extra is not None:
            if self.extra not in g:
                raise CertificateError("extra set is not an edge of G")
            repeated = Counter(g.edges)[self.extra] > 1
            if repeated or not union.is_minimal_transversal(self.extra):
                return
            raise CertificateError("extra set is a minimal transversal of F occurring once in G")
        raise CertificateError("a negative answer needs a missing or an extra set")


def is_dual(f: Hypergraph, g: Hypergraph) -> DualityResult:
    """Decide whether ``G`` is the transversal hypergraph of ``F``.

    The decision uses the Fredman-Khachiyan algorithm, which runs in
    quasi-polynomial time in the combined size of ``F`` and ``G``. This is the
    central open problem of hypergraph dualization: no polynomial algorithm is
    known, and the problem is not known to be hard.

    Parameters
    ----------
    f, g : Hypergraph
        The two hypergraphs. Their vertex sets are merged. ``F`` may contain
        repeated or non-minimal edges; ``G`` must equal ``Tr(F)`` exactly,
        so a repeated edge in ``G`` makes the answer negative.

    Returns
    -------
    DualityResult
        Truthy when dual. When not, ``missing`` holds a minimal transversal
        of ``F`` absent from ``G``, or ``extra`` an edge of ``G`` that is not
        a minimal transversal of ``F``.

    Examples
    --------
    >>> f = Hypergraph([{1, 2}, {2, 3}])
    >>> bool(is_dual(f, Hypergraph([{2}, {1, 3}])))
    True
    >>> result = is_dual(f, Hypergraph([{2}]))
    >>> sorted(result.missing)
    [1, 3]
    """
    if not isinstance(f, Hypergraph) or not isinstance(g, Hypergraph):
        raise ValidationError("is_dual expects two Hypergraph objects")
    union = Hypergraph(list(f.edges), vertices=[*f.vertices, *g.vertices])
    f_masks = minimize_masks(union._masks)
    seen: set[frozenset[Hashable]] = set()
    g_masks: list[int] = []
    for edge in g.edges:
        if edge in seen or not union.is_minimal_transversal(edge):
            return DualityResult(dual=False, extra=edge)
        seen.add(edge)
        g_masks.append(union._mask(edge))
    universe = (1 << union.n_vertices) - 1
    witness = fk_witness(f_masks, minimize_masks(g_masks), universe)
    if witness is None:
        return DualityResult(dual=True)
    missing = shrink_transversal(f_masks, universe & ~witness)
    return DualityResult(dual=False, missing=union._set(missing))


@dataclass(frozen=True)
class EnumerationProfile:
    """Summary of a complete enumeration of minimal transversals.

    Attributes
    ----------
    count : int
        Number of minimal transversals.
    size_counts : dict of int to int
        Number of minimal transversals of each size.
    elapsed : float
        Total wall-clock time in seconds.
    max_delay : float
        Longest time between two consecutive outputs, including the time to
        the first output and after the last one, in seconds.
    algorithm : str
        The algorithm used.
    """

    count: int
    size_counts: dict[int, int] = field(repr=False)
    elapsed: float
    max_delay: float
    algorithm: str

    @property
    def min_size(self) -> int | None:
        """Size of the smallest minimal transversal (the transversal number)."""
        return min(self.size_counts, default=None)

    @property
    def max_size(self) -> int | None:
        """Size of the largest minimal transversal (the upper transversal number)."""
        return max(self.size_counts, default=None)


def enumeration_profile(
    hypergraph: Hypergraph, algorithm: Algorithm = "mmcs"
) -> EnumerationProfile:
    """Enumerate ``Tr(H)`` completely and report counts and delays.

    Use this to compare algorithms or to obtain the size distribution of the
    minimal transversals without storing them.

    Examples
    --------
    >>> profile = enumeration_profile(Hypergraph([{1, 2}, {3, 4}, {5, 6}]))
    >>> profile.count, profile.size_counts
    (8, {3: 8})
    """
    counts: Counter[int] = Counter()
    start = last = time.perf_counter()
    max_delay = 0.0
    for mask in _transversal_masks(hypergraph, algorithm):
        now = time.perf_counter()
        max_delay = max(max_delay, now - last)
        last = now
        counts[popcount(mask)] += 1
    end = time.perf_counter()
    max_delay = max(max_delay, end - last)
    return EnumerationProfile(
        count=sum(counts.values()),
        size_counts=dict(sorted(counts.items())),
        elapsed=end - start,
        max_delay=max_delay,
        algorithm=algorithm,
    )
