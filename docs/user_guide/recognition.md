# Recognition with certificates

A *certifying algorithm* returns, with each answer, a proof that can be
checked independently and more simply than the answer was found. transversa
follows this rule for every recognition problem: each result has a
`verify(input)` method that rebuilds the check from the definition and
raises `CertificateError` if the certificate does not prove the answer.

| Class | Positive certificate | Negative certificate |
| --- | --- | --- |
| Chordal graphs | Perfect elimination ordering | Hole (chordless cycle, length at least 4) |
| Strongly chordal graphs | Simple elimination ordering | Hole, or a beta-cycle of the closed neighbourhoods |
| Beta-acyclic hypergraphs | Beta-elimination order (nest points) | Beta-cycle |

## Chordal graphs

A graph is chordal when every cycle of length at least four has a chord.
Maximum cardinality search produces an ordering, which is checked to be a
perfect elimination ordering (the later neighbours of each vertex form a
clique). If the check fails, a hole is extracted.

```python
result = tv.is_chordal(nx.cycle_graph(5))
result.hole  # (0, 1, 2, 3, 4)
```

## Beta-acyclic hypergraphs

A *beta-cycle* is a sequence \(x_1, E_1, x_2, E_2, \ldots, x_k, E_k\) with
\(k \ge 3\) distinct vertices and edges, where each \(x_i\) lies in
\(E_{i-1}\) and \(E_i\) and in no other edge of the sequence. A hypergraph
without beta-cycles is *beta-acyclic*. This is the strongest of Fagin's
acyclicity notions in common use (Berge-acyclic \(\Rightarrow\)
gamma-acyclic \(\Rightarrow\) beta-acyclic \(\Rightarrow\) alpha-acyclic)
and it is equivalent to:

- every partial hypergraph (subset of edges) is alpha-acyclic;
- the incidence graph is chordal bipartite;
- the incidence matrix is totally balanced.

A vertex is a *nest point* when its edges form a chain under inclusion.
Removing nest points one at a time empties a hypergraph exactly when it is
beta-acyclic. If the elimination gets stuck, a beta-cycle is extracted from a
chordless cycle of length at least six in the incidence graph.

```python
tri = tv.Hypergraph([{1, 2}, {2, 3}, {1, 3}, {1, 2, 3}])
result = tv.is_beta_acyclic(tri)
result.acyclic  # False, though the hypergraph is alpha-acyclic
result.cycle.vertices, result.cycle.edge_indices
```

Beta-acyclicity matters beyond structure theory: satisfiability and model
counting of CNF formulas whose hypergraph is beta-acyclic are solvable in
polynomial time.

## Strongly chordal graphs

A graph is strongly chordal when it is chordal and every even cycle of length
at least six has an odd chord. Trees, interval graphs, block graphs and
directed path graphs are strongly chordal, and on this class minimum
domination and many of its variants are solvable in polynomial time.

A vertex \(v\) is *simple* when the closed neighbourhoods of the vertices in
\(N[v]\) are totally ordered by inclusion. Farber (1983) showed that a graph
is strongly chordal exactly when it has a *simple elimination ordering*, and
exactly when its closed neighbourhood hypergraph is totally balanced. The
first characterization gives the positive certificate, the second the
negative one.

```python
from transversa.datasets import sun_graph

result = tv.is_strongly_chordal(sun_graph(4))
result.strongly_chordal  # False
result.centers  # the vertices whose neighbourhoods form the cycle
result.verify(sun_graph(4))
```

The textbook obstructions are holes and *suns*. When the graph is not
chordal a hole is returned. When it is chordal, the beta-cycle of
neighbourhoods returned instead is a checkable proof of the same fact; on a
sun it is exactly the sun's structure, with the neighbourhoods of the outer
vertices linked through the inner clique.
