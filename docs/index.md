# transversa

**Hypergraph dualization and domination, with certificates.**

transversa is a Python library for one of the central problems of
algorithmic combinatorics: given a hypergraph, list all of its *minimal
transversals*, the inclusion-minimal sets of vertices that meet every edge.
The family of minimal transversals is the *transversal hypergraph* or
*dual* \(Tr(H)\), and computing it is called *hypergraph dualization*.

The same problem appears under many names:

| Field | Problem | Hypergraph |
| --- | --- | --- |
| Graph theory | Minimal dominating sets | Closed neighbourhoods \(N[v]\) |
| Graph theory | Maximal independent sets | Complements of minimal transversals of the edges |
| Boolean functions | Dualizing a monotone DNF | Terms of the DNF |
| Databases | Minimal keys, functional dependencies | Agree sets of tuples |
| Data mining | Minimal infrequent itemsets from maximal frequent ones | Complements of the maximal frequent itemsets |
| Diagnosis | Minimal diagnoses from conflict sets | Conflict sets |

## Features

- **Enumeration** with MMCS, Fredman-Khachiyan and Berge, streamed, with
  size bounds and limits.
- **Duality testing** that returns a missing minimal transversal or an extra
  edge as proof of a negative answer.
- **Exact counting polynomials**: transversal, domination, total domination
  and vertex cover polynomials.
- **Certified recognition** of beta-acyclic hypergraphs, chordal graphs and
  strongly chordal graphs. Every answer carries a certificate with an
  independent verifier.
- **NetworkX integration** and a command line interface.

## A first example

```python
import transversa as tv

h = tv.Hypergraph([{1, 2}, {2, 3}, {3, 4}])
sorted(sorted(t) for t in tv.minimal_transversals(h))
# [[1, 3], [2, 3], [2, 4]]
```

Continue with the [quick start](quickstart.md) or the
[user guide](user_guide/hypergraphs.md).
