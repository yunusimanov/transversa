# Quick start

## Build a hypergraph

Vertices can be any hashable objects. Edges are given as iterables.

```python
import transversa as tv

h = tv.Hypergraph([{"a", "b"}, {"b", "c"}, {"c", "d"}, {"a", "d", "e"}])
h.n_vertices, h.n_edges, h.rank  # (5, 4, 3)
h.is_transversal({"b", "d"})  # True
h.is_minimal_transversal({"a", "b", "d"})  # False
```

## Enumerate the minimal transversals

```python
for t in tv.minimal_transversals(h):
    print(sorted(t))
# ['a', 'c']
# ['b', 'c', 'e']
# ['b', 'd']
```

The enumeration is lazy. Pass `limit=` to stop early, `max_size=` to keep
only small transversals, and `algorithm="fk"` or `algorithm="berge"` to
change the algorithm. `h.dual()` returns all of them as a new
`Hypergraph`.

## Check a candidate dual

```python
g = h.dual()
bool(tv.is_dual(h, g))  # True

result = tv.is_dual(h, tv.Hypergraph([{"a", "c"}, {"b", "d"}]))
sorted(result.missing)  # ['b', 'c', 'e']
result.verify(h, tv.Hypergraph([{"a", "c"}, {"b", "d"}]))
```

## Dominating sets of a graph

```python
import networkx as nx

G = nx.cycle_graph(6)
tv.domination_number(G)  # 2
print(tv.domination_polynomial(G))
# x^6 + 6x^5 + 15x^4 + 14x^3 + 3x^2
sorted(sorted(d) for d in tv.minimal_dominating_sets(G, max_size=2))
# [[0, 3], [1, 4], [2, 5]]
```

## Recognize a class, with proof

```python
result = tv.is_chordal(nx.cycle_graph(5))
result.chordal, result.hole  # (False, (0, 1, 2, 3, 4))
result.verify(nx.cycle_graph(5))  # passes silently
```

Every recognition result has a `verify` method that checks the certificate
from scratch and raises `CertificateError` if it does not prove the answer.
