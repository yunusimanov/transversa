r"""Fredman-Khachiyan duality testing and incremental dualization.

Two simple hypergraphs ``F`` and ``G`` on a vertex set ``V`` are dual
(``G = Tr(F)``) exactly when no set ``X`` of vertices is a *witness*: a set
that contains no edge of ``F`` while its complement ``V \ X`` contains no edge
of ``G``. Algorithm A of Fredman and Khachiyan decides duality, and finds a
witness when there is one, in time ``m^(O(log^2 m))`` where ``m`` is the
total number of edges. A witness yields a minimal transversal of ``F`` that
is missing from ``G``, so repeated duality tests enumerate ``Tr(F)`` with
quasi-polynomial delay. This incremental guarantee holds for every input,
whereas the fastest practical algorithms such as MMCS have no such bound.

The implementation follows the original recursion:

1. If one family is empty or consists of the empty set, the answer is
   immediate.
2. If ``sum(2^-|f|) + sum(2^-|g|) < 1``, a uniformly random ``X`` is a
   witness with positive probability, and the method of conditional
   expectations turns this into a deterministic witness.
3. Otherwise a vertex ``x`` of maximum frequency is chosen and the problem
   splits into ``(F0, min(G0 + G1))`` and ``(min(F0 + F1), G0)``, where
   ``F0`` are the edges without ``x`` and ``F1`` the edges with ``x``
   removed, and likewise for ``G``. A witness of a subproblem lifts to a
   witness of the whole problem.

Reference: M. L. Fredman and L. Khachiyan (1996), On the complexity of
dualization of monotone disjunctive normal forms, Journal of Algorithms 21,
618-628.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence

from transversa._bits import bits_of, popcount

__all__ = ["fk_masks", "fk_witness", "shrink_transversal"]


def _minimize(masks: Sequence[int]) -> list[int]:
    kept: list[int] = []
    for mask in sorted(set(masks), key=lambda m: (popcount(m), m)):
        if not any(k & mask == k for k in kept):
            kept.append(mask)
    return kept


def _derandomized_witness(f_family: Sequence[int], g_family: Sequence[int], universe: int) -> int:
    """Return ``X`` with no ``f`` inside ``X`` and no ``g`` inside the complement.

    Requires ``sum(2^-|f|) + sum(2^-|g|) < 1``. Each vertex is fixed in turn
    to the side that does not increase the conditional expected number of
    violated events, which stays below one and therefore ends at zero.
    """
    n = popcount(universe)
    inside = 0
    outside = 0

    def expectation(x_in: int, x_out: int) -> int:
        # Expected number of events, scaled by 2^n so that it is an integer.
        total = 0
        for f in f_family:
            if not f & x_out:
                total += 1 << (n - popcount(f & ~x_in))
        for g in g_family:
            if not g & x_in:
                total += 1 << (n - popcount(g & ~x_out))
        return total

    for v in bits_of(universe):
        bit = 1 << v
        if expectation(inside | bit, outside) <= expectation(inside, outside | bit):
            inside |= bit
        else:
            outside |= bit
    return inside


def fk_witness(f_family: Sequence[int], g_family: Sequence[int], universe: int) -> int | None:
    """Decide whether two hypergraphs are dual and return a witness if not.

    Parameters
    ----------
    f_family, g_family : sequence of int
        Simple families of edges (bit masks) inside ``universe`` such that
        every edge of ``f_family`` meets every edge of ``g_family``.
    universe : int
        The vertex set as a bit mask.

    Returns
    -------
    int or None
        ``None`` if ``g_family`` is the transversal hypergraph of
        ``f_family``. Otherwise a set ``X`` (bit mask) such that no edge of
        ``f_family`` lies inside ``X`` and no edge of ``g_family`` lies inside
        ``universe & ~X``.
    """
    if not f_family:
        # Tr of the empty family is {empty set}.
        return None if list(g_family) == [0] else universe
    if not g_family:
        return None if list(f_family) == [0] else 0
    if 0 in f_family or 0 in g_family:
        raise ValueError("every edge of one family must meet every edge of the other")
    if len(g_family) == 1:
        # Tr(F) = {g} exactly when F consists of the singletons of g. As every
        # f meets g and F is simple, a missing singleton {v} gives X = {v}.
        (g,) = g_family
        singletons = set(f_family)
        for v in bits_of(g):
            if 1 << v not in singletons:
                return 1 << v
        return None
    if len(f_family) == 1:
        (f,) = f_family
        singletons = set(g_family)
        for v in bits_of(f):
            if 1 << v not in singletons:
                return universe & ~(1 << v)
        return None
    n = popcount(universe)
    volume = sum(1 << (n - popcount(f)) for f in f_family) + sum(
        1 << (n - popcount(g)) for g in g_family
    )
    if volume < 1 << n:
        return _derandomized_witness(f_family, g_family, universe)

    best = -1
    best_count = -1
    for v in bits_of(universe):
        bit = 1 << v
        count = sum(1 for f in f_family if f & bit) + sum(1 for g in g_family if g & bit)
        if count > best_count:
            best, best_count = v, count
    bit = 1 << best
    rest = universe & ~bit
    f0 = [f for f in f_family if not f & bit]
    f1 = [f & ~bit for f in f_family if f & bit]
    g0 = [g for g in g_family if not g & bit]
    g1 = [g & ~bit for g in g_family if g & bit]

    witness = fk_witness(f0, _minimize(g0 + g1), rest)
    if witness is not None:
        return witness
    witness = fk_witness(_minimize(f0 + f1), g0, rest)
    if witness is not None:
        return witness | bit
    return None


def shrink_transversal(edges: Sequence[int], transversal: int) -> int:
    """Remove vertices from a transversal until it is minimal.

    Vertices are tried in increasing order, so the result is deterministic.
    """
    for v in bits_of(transversal):
        smaller = transversal & ~(1 << v)
        if all(e & smaller for e in edges):
            transversal = smaller
    return transversal


def fk_masks(edges: Sequence[int], n_vertices: int) -> Iterator[int]:
    r"""Yield the minimal transversals by repeated Fredman-Khachiyan tests.

    Every step runs a duality test between ``min(edges)`` and the
    transversals found so far. A witness ``X`` gives the new transversal
    ``shrink(V \ X)``, which cannot have been found before.
    """
    family = _minimize(edges)
    universe = (1 << n_vertices) - 1
    found: list[int] = []
    while True:
        witness = fk_witness(family, found, universe)
        if witness is None:
            return
        transversal = shrink_transversal(family, universe & ~witness)
        found.append(transversal)
        yield transversal
