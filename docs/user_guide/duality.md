# Duality testing

Given hypergraphs \(F\) and \(G\), the *duality problem* asks whether
\(G = Tr(F)\). It is equivalent to dualization: an algorithm for one gives an
incremental algorithm for the other. Its complexity is a famous open
question. Fredman and Khachiyan (1996) solved it in time \(m^{O(\log^2 m)}\);
no polynomial algorithm is known and the problem is not known to be hard.

```python
f = tv.Hypergraph([{1, 2}, {2, 3}])
tv.is_dual(f, tv.Hypergraph([{2}, {1, 3}]))  # DualityResult(dual=True, ...)
```

## Certificates

A negative answer comes with evidence that anyone can check:

- `missing`: a minimal transversal of \(F\) that is not an edge of \(G\).
- `extra`: an edge of \(G\) that is not a minimal transversal of \(F\), or
  that appears twice.

```python
result = tv.is_dual(f, tv.Hypergraph([{2}]))
result.dual, sorted(result.missing)  # (False, [1, 3])
result.verify(f, tv.Hypergraph([{2}]))
```

`verify` checks a missing set by testing minimality directly, checks an extra
edge in the same way, and checks a positive answer by recomputing
\(Tr(F)\) with MMCS.

## How the test works

Every edge of \(G\) is first checked to be a minimal transversal of \(F\).
After that, \(G \ne Tr(F)\) holds exactly when there is a *witness*: a vertex
set \(X\) that contains no edge of \(F\) while its complement contains no
edge of \(G\). The complement of a witness is a transversal of \(F\) that
contains no edge of \(G\), and shrinking it gives the missing minimal
transversal.

The Fredman-Khachiyan recursion looks for a witness:

1. If one family is empty the answer is immediate.
2. If \(\sum_{f} 2^{-|f|} + \sum_{g} 2^{-|g|} < 1\), a random set is a
   witness with positive probability; the method of conditional
   expectations finds one deterministically.
3. Otherwise some vertex \(x\) is frequent. Writing \(F_0\) for the edges
   without \(x\) and \(F_1\) for the edges with \(x\) removed (likewise for
   \(G\)), the pair is dual exactly when both \((F_0, \min(G_0 \cup G_1))\)
   and \((\min(F_0 \cup F_1), G_0)\) are dual, and a witness of either
   subproblem lifts to a witness of the whole problem.

When the volume condition fails, some vertex lies in at least a
\(1/\log m\) fraction of the edges, so the subproblems shrink quickly. This
bounds the size of the recursion tree by \(m^{O(\log^2 m)}\), the
quasi-polynomial bound.
