# Theory

This page collects the definitions and results that transversa relies on,
with the guarantee each function provides.

## Transversal hypergraphs

For a hypergraph \(H = (V, E)\), a set \(T \subseteq V\) is a *transversal*
when \(T \cap e \neq \emptyset\) for every \(e \in E\). The inclusion-minimal
transversals form the *transversal hypergraph* \(Tr(H)\).

1. \(Tr(H)\) is simple, and \(Tr(H) = Tr(\min H)\).
2. For a simple hypergraph, \(Tr(Tr(H)) = H\) (Berge). Dualization is an
   involution on simple hypergraphs.
3. \(T\) is a minimal transversal exactly when it is a transversal and each
   \(v \in T\) has a private edge \(e\) with \(e \cap T = \{v\}\).
4. Monotone Boolean functions: if \(H\) lists the terms of a monotone DNF of
   \(\varphi\), then \(Tr(H)\) lists the terms of the monotone DNF of the
   dual function \(\varphi^d(x) = \neg \varphi(\neg x)\).

## Complexity of dualization

Let \(n = |V|\), \(m = |E|\) and \(N = |Tr(H)|\). Since \(N\) can be
exponential in \(n + m\), the question is whether \(Tr(H)\) can be computed
in time polynomial in \(n + m + N\) (output-polynomial). This is open.

| Result | Bound |
| --- | --- |
| Fredman and Khachiyan (1996), algorithm A | \(m'^{O(\log^2 m')}\) for duality, \(m' = m + N\) |
| Fredman and Khachiyan (1996), algorithm B | \(m'^{o(\log m')}\) for duality |
| Eiter, Gottlob and Makino (2003) | Duality in \(\text{co-}\beta_2\text{P}\), limited nondeterminism |
| Bounded edge size, bounded degeneracy, beta-acyclic and other classes | Output-polynomial or better |

The duality problem and incremental dualization are polynomially equivalent
(Bioch and Ibaraki 1995; Gurvich and Khachiyan 1999): every negative duality
answer yields a new minimal transversal.

## MMCS

MMCS maintains a partial solution \(S\), the set \(\mathrm{CAND}\) of
vertices that may still be added, and for each \(u \in S\) its set of
critical edges \(\mathrm{crit}(u) = \{e : e \cap S = \{u\}\}\). At each node
it selects an uncovered edge \(F\) minimizing \(|F \cap \mathrm{CAND}|\),
removes \(F \cap \mathrm{CAND}\) from \(\mathrm{CAND}\), and branches on its
vertices in turn, re-adding each one to \(\mathrm{CAND}\) after its branch.
A child is visited only when every \(\mathrm{crit}(u)\) stays non-empty.

*Guarantee.* Every minimal transversal is output exactly once (Murakami and
Uno 2014). There is no polynomial bound on the delay, but the
memory is \(O(n + m)\) words and the empirical delay is very small. The test
suite compares MMCS against exhaustive search on hundreds of random
hypergraphs.

## Fredman-Khachiyan

Let \(F, G\) be simple families with \(f \cap g \ne \emptyset\) for all
\(f \in F\), \(g \in G\). A set \(X\) is a *witness* when no \(f \subseteq X\)
and no \(g \subseteq V \setminus X\). Then \(G = Tr(F)\) exactly when there
is no witness, and for a witness \(X\), shrinking \(V \setminus X\) to a
minimal transversal of \(F\) gives an element of \(Tr(F) \setminus G\).

*Volume bound.* If \(\sum_f 2^{-|f|} + \sum_g 2^{-|g|} < 1\), the expected
number of violated events for a uniformly random \(X\) is below one, so a
witness exists. transversa fixes the vertices one at a time to the side that
does not increase the conditional expectation, using exact integer
arithmetic.

*Decomposition.* For a vertex \(x\), with \(F_0 = \{f : x \notin f\}\),
\(F_1 = \{f \setminus \{x\} : x \in f\}\) and likewise for \(G\):
\(F\) and \(G\) are dual if and only if \((F_0, \min(G_0 \cup G_1))\) and
\((\min(F_0 \cup F_1), G_0)\) are both dual. A witness \(X\) of the first pair
is a witness of \((F, G)\), and \(X \cup \{x\}\) is one for a witness of the
second pair.

## Domination

\(D \subseteq V(G)\) is dominating when it meets every closed neighbourhood,
so the minimal dominating sets are \(Tr(\mathcal{N}[G])\) with
\(\mathcal{N}[G] = \{N[v] : v \in V\}\). Kante, Limouzy, Mary and Nourine
(2014) showed that enumerating minimal dominating sets is as hard as general
dualization, even on co-bipartite graphs, and output-polynomial on several
graph classes.

The domination polynomial \(D(G; x) = \sum_k d(G, k) x^k\) (Arocha and
Llano 2000; Alikhani and Peng 2014) equals \(T(\mathcal{N}[G]; x)\). Known
values used in the tests include \(D(P_3; x) = x^3 + 3x^2 + x\),
\(D(C_4; x) = x^4 + 4x^3 + 6x^2\) and \(D(K_n; x) = (1 + x)^n - 1\).

## Acyclicity and strong chordality

*Beta-acyclicity* (Fagin 1983) has the characterizations listed in the user
guide. The *nest point* elimination (Duris 2012) is correct because
beta-acyclicity is closed under vertex deletion and every non-empty
beta-acyclic hypergraph has a nest point; hence greedy elimination fails
only on hypergraphs with a beta-cycle.

*Induced cycle extraction.* For a vertex \(v\) with non-adjacent neighbours
\(a, b\), a shortest \(a\)-\(b\) path avoiding \(N[v] \setminus \{a, b\}\)
closes a chordless cycle through \(v\). Every chordless cycle of length at
least four is found in this way from any of its vertices. In a bipartite
graph, additionally avoiding the other common neighbours of \(a\) and \(b\)
forces length at least six, which yields beta-cycles from the incidence
graph.

*Strongly chordal graphs* (Farber 1983):

1. \(G\) is strongly chordal if and only if it has a simple elimination
   ordering, and then every induced subgraph has a simple vertex, so greedy
   elimination is complete.
2. \(G\) is strongly chordal if and only if its neighbourhood matrix is
   totally balanced, that is, \(\mathcal{N}[G]\) is beta-acyclic.
3. \(G\) is strongly chordal if and only if it is chordal and contains no
   induced \(k\)-sun, \(k \ge 3\).

The test suite checks characterizations 1 and 2 against each other on random
graphs, which compares two independent procedures.
