"""Berge's sequential algorithm for the transversal hypergraph.

The minimal transversals of ``E1, ..., Ek`` are obtained from those of
``E1, ..., E(k-1)`` by extending every transversal that misses ``Ek`` with
each vertex of ``Ek`` and minimizing. The method is simple and exact, but the
intermediate families can be much larger than the output, so it is not
output-polynomial. It is included as a transparent reference implementation.

Reference: C. Berge (1989), Hypergraphs: Combinatorics of Finite Sets,
North-Holland, Chapter 2.
"""

from __future__ import annotations

from collections.abc import Sequence

from transversa._bits import bits_of, popcount

__all__ = ["berge_masks"]


def berge_masks(edges: Sequence[int]) -> list[int]:
    """Return all minimal transversals of a family of edge bit masks.

    The result is sorted by size and then by bit mask value.
    """
    family = [0]
    for edge in sorted(set(edges), key=lambda m: (popcount(m), m)):
        if edge == 0:
            return []
        hit = [t for t in family if t & edge]
        extended = {t | (1 << v) for t in family if not t & edge for v in bits_of(edge)}
        hit_set = set(hit)
        new = sorted(hit_set | extended, key=lambda m: (popcount(m), m))
        kept: list[int] = []
        for t in new:
            if t in hit_set or not any(k & t == k for k in kept):
                kept.append(t)
        family = kept
    return family
