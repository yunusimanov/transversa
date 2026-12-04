r"""Counting polynomials of hypergraphs.

The transversal polynomial of a hypergraph ``H`` on ``n`` vertices is

.. math::

    T(H; x) = \sum_{S \text{ transversal of } H} x^{|S|},

so its coefficient of ``x^k`` is the number of transversals with ``k``
vertices, minimal or not. Many graph polynomials are special cases: the
domination polynomial of a graph is the transversal polynomial of its closed
neighbourhood hypergraph, and the vertex cover polynomial is that of its edge
hypergraph.

The coefficients are computed exactly by branching on a vertex of maximum
degree with memoization on the reduced edge family. Counting transversals is
#P-hard, so the running time is exponential in the worst case, but the
memoization makes sparse and structured inputs with dozens of vertices fast.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from fractions import Fraction
from math import comb
from typing import TypeVar

from transversa._bits import bits_of, popcount
from transversa.exceptions import ValidationError
from transversa.hypergraph import Hypergraph, minimize_masks

__all__ = ["Polynomial", "minimal_transversal_polynomial", "transversal_polynomial"]

_N = TypeVar("_N", int, float, complex, Fraction)


@dataclass(frozen=True)
class Polynomial:
    """A polynomial with integer coefficients in one variable ``x``.

    Parameters
    ----------
    coefficients : sequence of int
        ``coefficients[k]`` is the coefficient of ``x^k``. Trailing zeros are
        removed, so the zero polynomial has no coefficients.

    Examples
    --------
    >>> p = Polynomial([0, 1, 3, 1])
    >>> str(p)
    'x^3 + 3x^2 + x'
    >>> p(1), p.degree, p.lowest_degree
    (5, 3, 1)
    """

    coefficients: tuple[int, ...]

    def __init__(self, coefficients: Iterable[int]) -> None:
        coeffs = [int(c) for c in coefficients]
        while coeffs and coeffs[-1] == 0:
            coeffs.pop()
        object.__setattr__(self, "coefficients", tuple(coeffs))

    @property
    def degree(self) -> int:
        """Degree of the polynomial, ``-1`` for the zero polynomial."""
        return len(self.coefficients) - 1

    @property
    def lowest_degree(self) -> int | None:
        """Smallest ``k`` with a non-zero coefficient, ``None`` for zero.

        For a domination polynomial this is the domination number.
        """
        return next((k for k, c in enumerate(self.coefficients) if c), None)

    def coefficient(self, k: int) -> int:
        """Return the coefficient of ``x^k`` (zero beyond the degree)."""
        return self.coefficients[k] if 0 <= k < len(self.coefficients) else 0

    def __call__(self, x: _N) -> _N:
        """Evaluate the polynomial with Horner's rule."""
        result = x * 0
        for c in reversed(self.coefficients):
            result = result * x + c
        return result

    def __add__(self, other: Polynomial) -> Polynomial:
        n = max(len(self.coefficients), len(other.coefficients))
        return Polynomial(self.coefficient(k) + other.coefficient(k) for k in range(n))

    def __mul__(self, other: Polynomial) -> Polynomial:
        out = [0] * (len(self.coefficients) + len(other.coefficients))
        for i, a in enumerate(self.coefficients):
            if a:
                for j, b in enumerate(other.coefficients):
                    out[i + j] += a * b
        return Polynomial(out)

    def __str__(self) -> str:
        if not self.coefficients:
            return "0"
        terms = []
        for k in range(len(self.coefficients) - 1, -1, -1):
            c = self.coefficients[k]
            if c == 0:
                continue
            sign = "-" if c < 0 else "+"
            a = abs(c)
            if k == 0:
                body = str(a)
            else:
                power = "x" if k == 1 else f"x^{k}"
                body = power if a == 1 else f"{a}{power}"
            terms.append((sign, body))
        first_sign, first_body = terms[0]
        text = ("-" if first_sign == "-" else "") + first_body
        for sign, body in terms[1:]:
            text += f" {sign} {body}"
        return text

    def __repr__(self) -> str:
        return f"Polynomial({list(self.coefficients)})"


def _add(a: Sequence[int], b: Sequence[int]) -> list[int]:
    out = [0] * max(len(a), len(b))
    for i, c in enumerate(a):
        out[i] += c
    for i, c in enumerate(b):
        out[i] += c
    return out


def _times_one_plus_x_power(p: Sequence[int], power: int) -> list[int]:
    if power == 0 or not p:
        return list(p)
    binom = [comb(power, k) for k in range(power + 1)]
    out = [0] * (len(p) + power)
    for i, a in enumerate(p):
        if a:
            for k, b in enumerate(binom):
                out[i + k] += a * b
    return out


def _union(masks: Iterable[int]) -> int:
    u = 0
    for m in masks:
        u |= m
    return u


def _count(edges: frozenset[int], memo: dict[frozenset[int], tuple[int, ...]]) -> tuple[int, ...]:
    """Transversal counts by size over the vertices covered by ``edges``."""
    if not edges:
        return (1,)
    if 0 in edges:
        return ()
    cached = memo.get(edges)
    if cached is not None:
        return cached
    universe = _union(edges)
    best = -1
    best_degree = -1
    for v in bits_of(universe):
        bit = 1 << v
        d = sum(1 for e in edges if e & bit)
        if d > best_degree:
            best, best_degree = v, d
    bit = 1 << best
    remaining = popcount(universe) - 1

    with_v = frozenset(minimize_masks(e for e in edges if not e & bit))
    part_in = _times_one_plus_x_power(_count(with_v, memo), remaining - popcount(_union(with_v)))
    part_in = [0, *part_in] if part_in else []

    without_v = frozenset(minimize_masks(e & ~bit for e in edges))
    part_out = _times_one_plus_x_power(
        _count(without_v, memo), remaining - popcount(_union(without_v))
    )
    result = tuple(_add(part_in, part_out))
    memo[edges] = result
    return result


def transversal_polynomial(hypergraph: Hypergraph) -> Polynomial:
    """Return the transversal polynomial ``T(H; x)``.

    The coefficient of ``x^k`` is the number of ``k``-element vertex sets
    that meet every edge. Vertices outside all edges are free, each
    contributing a factor ``(1 + x)``. ``T(H; 1)`` is the total number of
    transversals and the lowest degree is the transversal number.

    Examples
    --------
    >>> transversal_polynomial(Hypergraph([{1, 2}, {2, 3}]))
    Polynomial([0, 1, 3, 1])
    >>> str(transversal_polynomial(Hypergraph([], vertices=[1, 2])))
    'x^2 + 2x + 1'
    """
    if not isinstance(hypergraph, Hypergraph):
        raise ValidationError(f"expected a Hypergraph, got {type(hypergraph).__name__}")
    masks = list(hypergraph._masks)
    if 0 in masks:
        return Polynomial([])
    edges = frozenset(minimize_masks(masks))
    covered = popcount(_union(edges))
    counts = _times_one_plus_x_power(_count(edges, {}), hypergraph.n_vertices - covered)
    return Polynomial(counts)


def minimal_transversal_polynomial(hypergraph: Hypergraph) -> Polynomial:
    """Return ``sum over minimal transversals S of x^|S|``.

    The coefficients are the numbers of minimal transversals of each size,
    obtained by enumeration with MMCS.

    Examples
    --------
    >>> str(minimal_transversal_polynomial(Hypergraph([{1, 2}, {2, 3}])))
    'x^2 + x'
    """
    from transversa.enumeration.api import enumeration_profile

    profile = enumeration_profile(hypergraph)
    top = max(profile.size_counts, default=-1)
    return Polynomial(profile.size_counts.get(k, 0) for k in range(top + 1))
