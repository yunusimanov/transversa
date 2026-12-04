"""Search for long induced cycles, used to build negative certificates."""

from __future__ import annotations

from collections import deque
from collections.abc import Hashable, Mapping, Set
from typing import TypeVar

__all__ = ["find_induced_cycle"]

T = TypeVar("T", bound=Hashable)


def _shortest_path(
    adj: Mapping[T, Set[T]],
    source: T,
    target: T,
    blocked: Set[T],
) -> list[T] | None:
    parent: dict[T, T | None] = {source: None}
    queue = deque([source])
    while queue:
        u = queue.popleft()
        if u == target:
            path = [u]
            step = parent[u]
            while step is not None:
                path.append(step)
                step = parent[step]
            return path[::-1]
        for w in adj[u]:
            if w not in parent and w not in blocked:
                parent[w] = u
                queue.append(w)
    return None


def find_induced_cycle(adj: Mapping[T, Set[T]], *, bipartite_long: bool = False) -> list[T] | None:
    """Return a chordless cycle, or ``None`` if there is none of the required length.

    With ``bipartite_long=False`` the cycle has length at least four (a hole);
    a graph has none exactly when it is chordal. With ``bipartite_long=True``
    the graph must be bipartite and the cycle has length at least six; a
    bipartite graph has none exactly when it is chordal bipartite.

    For every vertex ``v`` and every pair ``a, b`` of non-adjacent neighbours,
    a shortest ``a``-``b`` path avoiding the other neighbours of ``v`` (and, in
    the bipartite case, the other common neighbours of ``a`` and ``b``)
    closes a chordless cycle through ``v``. Every long chordless cycle is
    found this way from any of its vertices, so the search is complete. The
    running time is ``O(sum_v deg(v)^2 * (n + m))``.
    """
    for v in adj:
        neighbours = list(adj[v])
        for i, a in enumerate(neighbours):
            for b in neighbours[i + 1 :]:
                if b in adj[a]:
                    continue
                blocked = set(adj[v]) | {v}
                if bipartite_long:
                    blocked |= adj[a] & adj[b]
                blocked -= {a, b}
                path = _shortest_path(adj, a, b, blocked)
                if path is not None:
                    return [v, *path]
    return None
