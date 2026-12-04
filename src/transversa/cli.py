"""Command line interface.

Examples
--------
Enumerate the minimal transversals of a hypergraph stored with one edge per
line::

    transversa dualize edges.txt
    transversa dualize edges.txt --algorithm fk --limit 100

Check whether a second file holds exactly the transversal hypergraph::

    transversa dual-check edges.txt transversals.txt

Minimal dominating sets and the domination polynomial of a graph given as an
edge list (one ``u v`` pair per line, a single label for an isolated
vertex)::

    transversa dominate graph.txt --polynomial

Recognition with certificates::

    transversa recognize edges.txt --class beta-acyclic
    transversa recognize graph.txt --class strongly-chordal
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Hashable, Iterable, Sequence
from pathlib import Path

from transversa._version import __version__
from transversa.enumeration.api import enumeration_profile, is_dual, minimal_transversals
from transversa.exceptions import TransversaError
from transversa.graphs.domination import domination_polynomial, minimal_dominating_sets
from transversa.hypergraph import Hypergraph
from transversa.recognition.beta import is_beta_acyclic
from transversa.recognition.chordal import is_chordal
from transversa.recognition.strongly_chordal import is_strongly_chordal

__all__ = ["main"]


def _read_graph(path: str) -> dict[str, set[str]]:
    adj: dict[str, set[str]] = {}
    text = Path(path).read_text(encoding="utf-8")
    for number, raw in enumerate(text.splitlines(), start=1):
        tokens = raw.split("#", 1)[0].replace(",", " ").split()
        if not tokens:
            continue
        if len(tokens) > 2:
            raise TransversaError(f"{path}:{number}: expected 'u v' or a single vertex")
        for t in tokens:
            adj.setdefault(t, set())
        if len(tokens) == 2 and tokens[0] != tokens[1]:
            adj[tokens[0]].add(tokens[1])
            adj[tokens[1]].add(tokens[0])
    return adj


def _format(vertices: Iterable[Hashable], order: Sequence[Hashable]) -> str:
    position = {v: i for i, v in enumerate(order)}
    members = sorted(vertices, key=position.__getitem__)
    return " ".join(str(v) for v in members) if members else "{}"


def _cmd_dualize(args: argparse.Namespace) -> int:
    h = Hypergraph.read(args.file)
    if args.count:
        profile = enumeration_profile(h, args.algorithm)
        print(profile.count)
        return 0
    for t in minimal_transversals(h, args.algorithm, max_size=args.max_size, limit=args.limit):
        print(_format(t, h.vertices))
    return 0


def _cmd_dual_check(args: argparse.Namespace) -> int:
    f = Hypergraph.read(args.first)
    g = Hypergraph.read(args.second)
    result = is_dual(f, g)
    if result.dual:
        print("dual")
        return 0
    order = list(dict.fromkeys([*f.vertices, *g.vertices]))
    if result.missing is not None:
        print(f"not dual: missing minimal transversal {_format(result.missing, order)}")
    else:
        assert result.extra is not None
        print(f"not dual: extra edge {_format(result.extra, order)}")
    return 1


def _cmd_dominate(args: argparse.Namespace) -> int:
    adj = _read_graph(args.file)
    order = list(adj)
    if args.polynomial:
        print(domination_polynomial(adj))
        return 0
    if args.count:
        print(sum(1 for _ in minimal_dominating_sets(adj, args.algorithm)))
        return 0
    for d in minimal_dominating_sets(adj, args.algorithm, max_size=args.max_size, limit=args.limit):
        print(_format(d, order))
    return 0


def _cmd_recognize(args: argparse.Namespace) -> int:
    if args.graph_class == "beta-acyclic":
        h = Hypergraph.read(args.file)
        beta = is_beta_acyclic(h)
        if beta.acyclic:
            assert beta.elimination_order is not None
            print("beta-acyclic")
            print("elimination order: " + " ".join(map(str, beta.elimination_order)))
            return 0
        assert beta.cycle is not None
        print("not beta-acyclic")
        steps = [
            f"{x} [{_format(e, h.vertices)}]"
            for x, e in zip(beta.cycle.vertices, beta.cycle.edges, strict=True)
        ]
        print("beta-cycle: " + " -> ".join(steps))
        return 1
    adj = _read_graph(args.file)
    if args.graph_class == "chordal":
        chordal = is_chordal(adj)
        if chordal.chordal:
            assert chordal.elimination_order is not None
            print("chordal")
            print("perfect elimination ordering: " + " ".join(map(str, chordal.elimination_order)))
            return 0
        assert chordal.hole is not None
        print("not chordal")
        print("hole: " + " ".join(map(str, chordal.hole)))
        return 1
    strong = is_strongly_chordal(adj)
    if strong.strongly_chordal:
        assert strong.elimination_order is not None
        print("strongly chordal")
        print("simple elimination ordering: " + " ".join(map(str, strong.elimination_order)))
        return 0
    print("not strongly chordal")
    if strong.hole is not None:
        print("hole: " + " ".join(map(str, strong.hole)))
    else:
        assert strong.neighborhood_cycle is not None
        assert strong.centers is not None
        steps = [
            f"{x} [N[{c}]]"
            for x, c in zip(strong.neighborhood_cycle.vertices, strong.centers, strict=True)
        ]
        print("neighbourhood beta-cycle: " + " -> ".join(steps))
    return 1


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="transversa",
        description="Hypergraph dualization, domination and certified recognition.",
    )
    parser.add_argument("--version", action="version", version=f"transversa {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    def enumeration_options(p: argparse.ArgumentParser) -> None:
        p.add_argument(
            "--algorithm", choices=["mmcs", "berge", "fk"], default="mmcs", help="default: mmcs"
        )
        p.add_argument("--max-size", type=int, default=None, help="largest set to report")
        p.add_argument("--limit", type=int, default=None, help="stop after this many sets")
        p.add_argument("--count", action="store_true", help="only print the number of sets")

    dualize = sub.add_parser("dualize", help="enumerate minimal transversals")
    dualize.add_argument("file", help="hypergraph file, one edge per line")
    enumeration_options(dualize)
    dualize.set_defaults(func=_cmd_dualize)

    check = sub.add_parser("dual-check", help="test whether the second file is Tr(first)")
    check.add_argument("first")
    check.add_argument("second")
    check.set_defaults(func=_cmd_dual_check)

    dominate = sub.add_parser("dominate", help="minimal dominating sets of a graph")
    dominate.add_argument("file", help="edge list, one 'u v' pair per line")
    enumeration_options(dominate)
    dominate.add_argument(
        "--polynomial", action="store_true", help="print the domination polynomial"
    )
    dominate.set_defaults(func=_cmd_dominate)

    recognize = sub.add_parser("recognize", help="class recognition with a certificate")
    recognize.add_argument("file", help="hypergraph file or edge list")
    recognize.add_argument(
        "--class",
        dest="graph_class",
        choices=["beta-acyclic", "chordal", "strongly-chordal"],
        required=True,
    )
    recognize.set_defaults(func=_cmd_recognize)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line interface and return the exit status.

    The exit status is 0 on success and for a positive answer, 1 for a
    negative answer of ``dual-check`` or ``recognize``, and 2 for invalid
    input.
    """
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        status: int = args.func(args)
    except (TransversaError, OSError) as exc:
        print(f"transversa: error: {exc}", file=sys.stderr)
        return 2
    return status


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
