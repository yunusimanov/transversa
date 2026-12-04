"""Compare the enumeration algorithms on standard hypergraph families.

Run with ``python benchmarks/bench_enumeration.py``. Every algorithm must
produce the same family of minimal transversals; the script checks this and
prints the total time and the longest delay between two outputs.

Families:

* ``matching(k)``: k disjoint edges, 2^k minimal transversals.
* ``threshold(n)``: pairs {i, j} with i + j >= n, a classical dual pair.
* ``random(n, m, p)``: independent memberships with probability p.
* ``petersen-domination``: closed neighbourhoods of the Petersen graph.
"""

from __future__ import annotations

import argparse
import time

from transversa import Hypergraph, closed_neighborhood_hypergraph, minimal_transversals
from transversa.datasets import matching_hypergraph, random_hypergraph, threshold_dual_pair


def petersen() -> Hypergraph:
    outer = {i: {(i + 1) % 5, (i - 1) % 5, i + 5} for i in range(5)}
    inner = {i + 5: {(i + 2) % 5 + 5, (i - 2) % 5 + 5, i} for i in range(5)}
    return closed_neighborhood_hypergraph({**outer, **inner})


def families(quick: bool) -> list[tuple[str, Hypergraph, tuple[str, ...]]]:
    all_algorithms = ("mmcs", "berge", "fk")
    fast = ("mmcs", "berge")
    out = [
        ("matching(8)", matching_hypergraph(8), all_algorithms),
        ("matching(14)", matching_hypergraph(14), fast),
        ("threshold(24)", threshold_dual_pair(24)[0], all_algorithms),
        ("random(20, 24, 0.25)", random_hypergraph(20, 24, 0.25, seed=7), all_algorithms),
        ("petersen-domination", petersen(), all_algorithms),
    ]
    if not quick:
        out.append(("random(30, 40, 0.2)", random_hypergraph(30, 40, 0.2, seed=1), fast))
    return out


def run(h: Hypergraph, algorithm: str) -> tuple[set[frozenset[object]], float, float]:
    found: set[frozenset[object]] = set()
    start = last = time.perf_counter()
    max_delay = 0.0
    for t in minimal_transversals(h, algorithm):  # type: ignore[arg-type]
        now = time.perf_counter()
        max_delay = max(max_delay, now - last)
        last = now
        found.add(t)
    end = time.perf_counter()
    return found, end - start, max(max_delay, end - last)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--quick", action="store_true", help="skip the largest instance")
    args = parser.parse_args()
    header = f"{'instance':24s} {'algorithm':9s} {'outputs':>8s} {'total s':>9s}"
    print(header + f" {'max delay ms':>13s}")
    for name, h, algorithms in families(args.quick):
        reference: set[frozenset[object]] | None = None
        for algorithm in algorithms:
            found, total, delay = run(h, algorithm)
            if reference is None:
                reference = found
            elif found != reference:
                raise SystemExit(f"{algorithm} disagrees with mmcs on {name}")
            print(f"{name:24s} {algorithm:9s} {len(found):8d} {total:9.3f} {1e3 * delay:13.2f}")


if __name__ == "__main__":
    main()
