"""Shared helpers for certificate checks."""

from __future__ import annotations

from collections.abc import Hashable, Mapping, Sequence, Set

from transversa.exceptions import CertificateError

__all__ = ["check_chordless_cycle"]


def check_chordless_cycle(
    adj: Mapping[Hashable, Set[Hashable]], cycle: Sequence[Hashable], min_length: int
) -> None:
    """Raise :class:`CertificateError` unless ``cycle`` is a chordless cycle."""
    k = len(cycle)
    if k < min_length:
        raise CertificateError(f"cycle has length {k}, at least {min_length} is required")
    if len(set(cycle)) != k:
        raise CertificateError("cycle repeats a vertex")
    for v in cycle:
        if v not in adj:
            raise CertificateError(f"{v!r} is not a vertex of the graph")
    for i in range(k):
        for j in range(i + 1, k):
            consecutive = j == i + 1 or (i == 0 and j == k - 1)
            adjacent = cycle[j] in adj[cycle[i]]
            if consecutive and not adjacent:
                raise CertificateError(f"{cycle[i]!r} and {cycle[j]!r} are not adjacent")
            if not consecutive and adjacent:
                raise CertificateError(f"chord between {cycle[i]!r} and {cycle[j]!r}")
