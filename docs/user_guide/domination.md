# Domination and polynomials

## Dominating sets

A vertex set \(D\) of a graph \(G\) *dominates* \(G\) when every vertex is in
\(D\) or has a neighbour in \(D\). Equivalently \(D\) meets every closed
neighbourhood \(N[v] = \{v\} \cup N(v)\). Hence

\[
\text{minimal dominating sets of } G = Tr\big(\{N[v] : v \in V\}\big).
\]

Kante, Limouzy, Mary and Nourine (2014) proved the converse as well: every
hypergraph dualization instance can be encoded as a minimal dominating set
instance, so the two problems are equally hard.

```python
import networkx as nx

G = nx.petersen_graph()
sum(1 for _ in tv.minimal_dominating_sets(G))  # 27
tv.domination_number(G)  # 3
sorted(tv.minimum_dominating_set(G))
```

Total domination uses open neighbourhoods \(N(v)\):
`minimal_total_dominating_sets` and `total_domination_polynomial`.

## Polynomials

The *transversal polynomial* of a hypergraph counts all transversals, minimal
or not, by size:

\[
T(H; x) = \sum_{S \subseteq V,\ S \text{ meets every edge}} x^{|S|}.
\]

Specializations give classical graph polynomials:

| Polynomial | Hypergraph | Function |
| --- | --- | --- |
| Domination polynomial \(D(G; x)\) | Closed neighbourhoods | `domination_polynomial` |
| Total domination polynomial | Open neighbourhoods | `total_domination_polynomial` |
| Vertex cover polynomial | The edges of \(G\) | `vertex_cover_polynomial` |

The vertex cover polynomial is the independence polynomial read backwards:
the complement of a vertex cover is an independent set.

```python
print(tv.domination_polynomial(nx.cycle_graph(4)))  # x^4 + 4x^3 + 6x^2
```

Useful facts: the lowest degree of \(D(G; x)\) is the domination number,
\(D(G; 1)\) is the number of dominating sets, and
\(D(K_n; x) = (1 + x)^n - 1\).

### How they are computed

Counting transversals is #P-hard, so no polynomial algorithm is expected.
transversa branches on a vertex of maximum degree: either the vertex is in
the set (its edges are hit and removed) or it is not (it is deleted from
every edge, and an emptied edge kills the branch). Reduced edge families are
minimized and memoized, and vertices that no longer lie in any edge
contribute a factor \((1 + x)\) each. Sparse and structured graphs with
dozens of vertices are handled in a fraction of a second.

`minimal_transversal_polynomial` instead counts only minimal transversals,
by enumeration.

The `Polynomial` class stores integer coefficients and supports evaluation
(also with `Fraction`), addition, multiplication and pretty printing.
