# NetworkX and the command line

## Graph inputs

Every graph function accepts either an undirected `networkx.Graph` or a
mapping from each vertex to an iterable of neighbours. Missing reverse
entries are added and self-loops are ignored. Directed graphs and multigraphs
are rejected with a `ValidationError`.

```python
tv.domination_number({1: [2], 2: [3], 3: []})  # 1
tv.domination_number(nx.path_graph(3))  # 1
```

## Conversions

`transversa.convert` provides:

| Function | Result |
| --- | --- |
| `to_incidence_graph(h)` | Bipartite `networkx.Graph`, edge nodes `("edge", j)` with `bipartite=1` |
| `from_incidence_graph(g)` | `Hypergraph` from a bipartite graph in NetworkX's convention |
| `from_networkx(g)` | The graph as a 2-uniform `Hypergraph`, isolated vertices kept |
| `to_networkx(h)` | A 2-uniform `Hypergraph` as a `networkx.Graph` |

The incidence graph is a convenient bridge to NetworkX's own algorithms: a
hypergraph is beta-acyclic exactly when its incidence graph has no chordless
cycle of length six or more, and the test suite checks `is_beta_acyclic`
against `networkx.chordless_cycles` in this way.

## Command line

The `transversa` command works on plain text files.

```bash
transversa dualize edges.txt                     # one transversal per line
transversa dualize edges.txt --algorithm fk --limit 10
transversa dualize edges.txt --count
transversa dual-check edges.txt candidates.txt   # exit status 1 if not dual
transversa dominate graph.txt --max-size 3
transversa dominate graph.txt --polynomial
transversa recognize edges.txt --class beta-acyclic
transversa recognize graph.txt --class chordal
transversa recognize graph.txt --class strongly-chordal
```

Hypergraph files hold one edge per line. Graph files hold one `u v` pair per
line; a single label declares an isolated vertex. The exit status is 0 for
success or a positive answer, 1 for a negative answer and 2 for invalid
input, so the commands compose with shell scripts.
