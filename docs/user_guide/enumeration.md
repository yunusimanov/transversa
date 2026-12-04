# Minimal transversals

`minimal_transversals(h, algorithm="mmcs", *, max_size=None, limit=None)`
yields each minimal transversal of `h` exactly once, as a `frozenset`.

## Why output-sensitive

The number of minimal transversals can be exponential in the size of the
hypergraph. The matching with \(k\) disjoint edges has \(2^k\) of them:

```python
from transversa.datasets import matching_hypergraph

sum(1 for _ in tv.minimal_transversals(matching_hypergraph(16)))  # 65536
```

No algorithm can be polynomial in the input alone. Dualization algorithms
are therefore judged by their cost per output: the *delay* between two
consecutive outputs, or the total time as a function of input and output
size.

## The algorithms

### MMCS

MMCS (minimal-to-minimal hitting set search, Murakami and Uno 2014) grows a
partial solution vertex by vertex. At each step it picks an edge that is not
hit yet, preferably the one with the fewest candidate vertices, and branches
on its candidates. A branch survives only while every chosen vertex still
has a private edge, so every node of the search tree is a minimal transversal
of the edges it hits and no work is spent on non-minimal sets. Memory is
linear in the input. It is the default and the fastest algorithm in
practice.

### Fredman-Khachiyan

With `algorithm="fk"` each new transversal is produced by a duality test
between the input and the transversals found so far (see
[duality testing](duality.md)). The test returns a witness that is turned
into a new minimal transversal. The delay is bounded by \(m^{O(\log^2 m)}\)
where \(m\) is the input size plus the number of transversals already found.
This is the best known worst-case guarantee for general hypergraphs. The
constant factors are large, so in practice MMCS is much faster; use FK when
you need the guarantee.

### Berge

Berge's sequential algorithm processes the edges one by one and keeps the
minimal transversals of the edges seen so far. It is simple and exact, but
the intermediate families can be much larger than the final output.

## Bounding the size

```python
h = tv.Hypergraph([{1, 2}, {2, 3}, {3, 4}, {4, 5}, {5, 1}])
sorted(sorted(t) for t in tv.minimal_transversals(h, max_size=3))
```

With MMCS the search tree is pruned at depth `max_size`, which can turn an
intractable enumeration into a fast one. `minimum_transversal` and
`transversal_number` use this with increasing bounds to find a smallest
transversal.

## Profiling

`enumeration_profile` runs a complete enumeration without storing the
results and reports the count, the size distribution, the elapsed time and
the longest delay:

```python
profile = tv.enumeration_profile(matching_hypergraph(12), "mmcs")
profile.count, profile.size_counts, profile.max_delay
```
