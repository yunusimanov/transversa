# Hypergraphs

A hypergraph \(H = (V, E)\) is a finite vertex set \(V\) together with a
family \(E\) of subsets of \(V\), the edges. Unlike graphs, edges can have
any number of vertices, including one or none.

## Construction

```python
import transversa as tv

h = tv.Hypergraph([{1, 2}, {2, 3, 4}, {1, 2}], vertices=[0])
h.vertices  # (0, 1, 2, 3, 4)
h.edges  # (frozenset({1, 2}), frozenset({2, 3, 4}), frozenset({1, 2}))
```

- Vertices may be any hashable objects: integers, strings, tuples.
- Repeated edges are kept, so the edge family is a multiset.
- `vertices=` adds vertices that lie in no edge. They matter for counting:
  a free vertex can be added to any transversal.
- The vertex order is the order of `vertices=` followed by the order of first
  appearance. Vertices that first appear inside a Python `set` are added in
  sorted order, so results never depend on hash randomization.

## Simple hypergraphs

A hypergraph is *simple* (a Sperner family, or clutter) when no edge contains
another. `minimize()` keeps the inclusion-minimal edges once each. A
hypergraph and its minimization have the same transversals, and the
transversal hypergraph is always simple.

```python
h.is_simple()  # False
h.minimize().edges  # (frozenset({1, 2}), frozenset({2, 3, 4}))
```

## Transversals

```python
h = tv.Hypergraph([{1, 2}, {2, 3}, {3, 4}])
h.is_transversal({2, 3})  # True
h.is_minimal_transversal({1, 3})  # True
h.is_minimal_transversal({1, 2, 3})  # False: {1, 3} and {2, 3} are smaller
```

A transversal \(T\) is minimal exactly when every vertex \(v \in T\) has a
*private edge*: an edge \(e\) with \(e \cap T = \{v\}\).

## Text format

`Hypergraph.from_text`, `read`, `to_text` and `write` use one edge per line,
with vertices separated by whitespace or commas. `#` starts a comment and a
line with `{}` is the empty edge. This is the format used by most
dualization benchmarks and by the command line tool.

```text
# three edges
a b
b c
c d
```

## Edge cases

| Hypergraph | Minimal transversals |
| --- | --- |
| No edges | One: the empty set |
| Contains the empty edge | None |
| One edge \(e\) | The singletons of \(e\) |
