# transversa

[![CI](https://github.com/yunusimanov/transversa/actions/workflows/ci.yml/badge.svg)](https://github.com/yunusimanov/transversa/actions/workflows/ci.yml)
[![Docs](https://github.com/yunusimanov/transversa/actions/workflows/docs.yml/badge.svg)](https://yunusimanov.github.io/transversa)
[![PyPI](https://img.shields.io/pypi/v/transversa?label=PyPI&color=blue&style=flat)](https://pypi.org/project/transversa/)
[![Python](https://img.shields.io/pypi/pyversions/transversa?label=Python&style=flat&cacheSeconds=86400)](https://pypi.org/project/transversa/)
[![License: MPL 2.0](https://img.shields.io/badge/License-MPL_2.0-blue.svg)](LICENSE)

**Hypergraph dualization and domination, with certificates.**

A *transversal* (or hitting set) of a hypergraph is a set of vertices that
meets every edge. Computing all minimal transversals, the *dualization* of
the hypergraph, appears in data mining (minimal keys and functional
dependencies), model-based diagnosis, Boolean function theory, database
theory and graph theory, where the minimal dominating sets of a graph are
exactly the minimal transversals of its closed neighbourhoods.

The output can be exponentially larger than the input, so the right measure
of an algorithm is its cost per output. Whether dualization can be done in
output-polynomial time is one of the classic open problems of algorithmic
combinatorics; the best known general bound is the quasi-polynomial
algorithm of Fredman and Khachiyan.

transversa provides:

1. **Output-sensitive enumeration.** MMCS (Murakami and Uno), the fastest
   practical algorithm with memory linear in the input, Fredman-Khachiyan
   incremental dualization with a proven quasi-polynomial delay, and
   Berge's algorithm as a transparent reference. Results are streamed, can
   be bounded in size and agree exactly with brute force in the test suite.
2. **Duality testing with a certificate.** `is_dual(F, G)` decides whether
   `G` is the transversal hypergraph of `F`, and if not, returns the minimal
   transversal that is missing or the edge that does not belong.
3. **Domination and transversal polynomials.** Exact counts of dominating
   sets, total dominating sets, vertex covers and transversals of every size,
   by memoized branching.
4. **Certified recognition.** Beta-acyclic hypergraphs, chordal graphs and
   strongly chordal graphs, each answer carrying a certificate (an elimination
   ordering or an obstruction) that an independent `verify` method checks
   without trusting the algorithm.
5. **NetworkX integration.** Every graph function accepts a `networkx.Graph`
   directly, and incidence graphs convert in both directions.

The core has no runtime dependencies.

## Installation

```bash
pip install transversa
pip install "transversa[networkx]"   # with NetworkX
```

Python 3.10 or newer is required.

## Quick start

### Minimal transversals and duality

```python
import transversa as tv

h = tv.Hypergraph([{"a", "b"}, {"b", "c"}, {"c", "d"}, {"a", "d", "e"}])

for t in tv.minimal_transversals(h):  # MMCS by default
    print(sorted(t))
# ['a', 'c']
# ['b', 'c', 'e']
# ['b', 'd']

tv.transversal_number(h)  # 2

g = h.dual()  # Tr(H) as a Hypergraph
tv.is_dual(h, g)  # truthy

partial = tv.Hypergraph(list(g.edges)[:-1])
sorted(tv.is_dual(h, partial).missing)  # ['b', 'd'], the certificate
```

Use `algorithm="fk"` for the Fredman-Khachiyan guarantee,
`max_size=k` to keep only small transversals (the search is pruned) and
`limit=n` to stop early.

### Domination

```python
import networkx as nx

G = nx.petersen_graph()
tv.domination_number(G)  # 3
print(tv.domination_polynomial(G))
# x^10 + 10x^9 + 45x^8 + 120x^7 + 200x^6 + 192x^5 + 75x^4 + 10x^3
sum(1 for _ in tv.minimal_dominating_sets(G))  # 27
```

### Recognition with certificates

```python
from transversa.datasets import sun_graph

result = tv.is_strongly_chordal(sun_graph(3))
result.strongly_chordal  # False
result.neighborhood_cycle.vertices  # ('c0', 'c1', 'c2')
result.centers  # ('s0', 's1', 's2')
result.verify(sun_graph(3))  # raises CertificateError if wrong

tv.is_beta_acyclic(tv.Hypergraph([{1, 2, 3}, {2, 3}, {3, 4}])).elimination_order
# (1, 2, 3, 4)
```

The 3-sun is chordal, so the obstruction is a beta-cycle in its closed
neighbourhoods: `c0, N[s0], c1, N[s1], c2, N[s2]`, which by Farber's theorem
proves that the graph is not strongly chordal.

## What is inside

| Module | Purpose | Main objects |
| --- | --- | --- |
| `transversa` | Hypergraphs, enumeration and duality | `Hypergraph`, `minimal_transversals`, `is_dual`, `minimum_transversal`, `enumeration_profile` |
| `transversa.polynomials` | Exact counting polynomials | `transversal_polynomial`, `minimal_transversal_polynomial`, `Polynomial` |
| `transversa.graphs` | Domination and graph hypergraphs | `minimal_dominating_sets`, `domination_number`, `domination_polynomial`, `closed_neighborhood_hypergraph` |
| `transversa.recognition` | Certified class recognition | `is_beta_acyclic`, `is_chordal`, `is_strongly_chordal` |
| `transversa.convert` | NetworkX conversion | `to_incidence_graph`, `from_incidence_graph`, `from_networkx`, `to_networkx` |
| `transversa.datasets` | Instances with known structure | `matching_hypergraph`, `fano_plane`, `threshold_dual_pair`, `sun_graph` |

## Choosing an algorithm

| Algorithm | Guarantee | Memory | Use it for |
| --- | --- | --- | --- |
| `"mmcs"` | Each transversal once; no delay bound | Linear in the input | Almost everything; by far the fastest |
| `"fk"` | Quasi-polynomial delay `m^O(log^2 m)` | Grows with the output | Proven worst-case behaviour, duality checks |
| `"berge"` | Exact; intermediate results can blow up | Can exceed the output | Small inputs and teaching |

On a random hypergraph with 25 vertices, 30 edges and 3047 minimal
transversals, MMCS takes about 0.02 s and Berge about 0.4 s. The benchmark
script in `benchmarks/` reproduces such comparisons.

## Command line

```bash
transversa dualize edges.txt --algorithm mmcs --max-size 4
transversa dual-check edges.txt candidates.txt
transversa dominate graph.txt --polynomial
transversa recognize edges.txt --class beta-acyclic
transversa recognize graph.txt --class strongly-chordal
```

Hypergraph files hold one edge per line; graph files hold one `u v` pair per
line.

## Documentation

The user guide, the theory behind each algorithm and the API reference are
at <https://yunusimanov.github.io/transversa>.

## Citing

If you use transversa in academic work, please cite it using the metadata in
[CITATION.cff](CITATION.cff) or the "Cite this repository" button on GitHub.

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and
the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

transversa is distributed under the [Mozilla Public License 2.0](LICENSE).

## Author

**Yunus Imanov**, Researcher, Department of Engineering Mathematics and
Artificial Intelligence, Azerbaijan Technical University, Baku, Azerbaijan.
Contact: yunus.imanov.fz@student.aztu.edu.az
