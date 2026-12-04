"""The MMCS algorithm of Murakami and Uno for minimal transversals.

MMCS (minimal-to-minimal hitting set search) grows a partial solution ``S``
one vertex at a time. At each node it picks an edge that ``S`` does not hit
yet, preferably the one with the fewest candidate vertices, and branches on
the candidates of that edge. A branch is kept only while every vertex of
``S`` still has a private edge (an edge hit by that vertex alone), so every
node of the search tree is a minimal transversal of the edges it hits. Each
minimal transversal is output exactly once and the memory use is polynomial.

Reference: K. Murakami and T. Uno (2014), Efficient algorithms for
dualizing large-scale hypergraphs, Discrete Applied Mathematics 170, 83-94.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence

from transversa._bits import bits_of, popcount

__all__ = ["mmcs_masks"]


def mmcs_masks(edges: Sequence[int], n_vertices: int, max_size: int | None = None) -> Iterator[int]:
    """Yield the minimal transversals of a family of edge bit masks.

    Parameters
    ----------
    edges : sequence of int
        Edges as bit masks over ``range(n_vertices)``. Repeated and
        non-minimal edges are allowed.
    n_vertices : int
        Number of vertices.
    max_size : int, optional
        Only transversals with at most this many vertices are produced; the
        search tree is pruned accordingly.

    Yields
    ------
    int
        Each minimal transversal exactly once, as a bit mask.
    """
    if not edges:
        yield 0
        return
    if any(e == 0 for e in edges):
        return
    occ = [0] * n_vertices
    for j, e in enumerate(edges):
        for v in bits_of(e):
            occ[v] |= 1 << j
    crit = [0] * n_vertices
    chosen: list[int] = []
    limit = n_vertices if max_size is None else max_size
    all_vertices = (1 << n_vertices) - 1

    def search(cand: int, uncov: int, sol: int) -> Iterator[int]:
        if not uncov:
            yield sol
            return
        if len(chosen) >= limit:
            return
        best_edge = -1
        best_count = n_vertices + 1
        for j in bits_of(uncov):
            c = popcount(edges[j] & cand)
            if c < best_count:
                best_edge, best_count = j, c
                if c == 0:
                    return
        branch = edges[best_edge] & cand
        cand &= ~branch
        for v in bits_of(branch):
            occ_v = occ[v]
            saved = [crit[u] for u in chosen]
            minimal = True
            for u in chosen:
                crit[u] &= ~occ_v
                if not crit[u]:
                    minimal = False
            if minimal:
                crit[v] = uncov & occ_v
                chosen.append(v)
                yield from search(cand, uncov & ~occ_v, sol | (1 << v))
                chosen.pop()
            for u, value in zip(chosen, saved, strict=True):
                crit[u] = value
            cand |= 1 << v

    yield from search(all_vertices, (1 << len(edges)) - 1, 0)
