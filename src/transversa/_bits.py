"""Helpers for sets of small integers stored as Python ``int`` bit masks."""

from __future__ import annotations

from collections.abc import Iterable, Iterator

__all__ = ["bits_of", "lowest", "mask_of", "popcount"]


def popcount(mask: int) -> int:
    """Return the number of set bits of a non-negative integer."""
    return mask.bit_count()


def lowest(mask: int) -> int:
    """Return the index of the lowest set bit of a positive integer."""
    return (mask & -mask).bit_length() - 1


def bits_of(mask: int) -> Iterator[int]:
    """Yield the indices of the set bits in increasing order."""
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def mask_of(indices: Iterable[int]) -> int:
    """Return the bit mask with the given indices set."""
    mask = 0
    for i in indices:
        mask |= 1 << i
    return mask
