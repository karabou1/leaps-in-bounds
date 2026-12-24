# Extra vertices on copy constructions

Write $a,b$ for the red and green **forbidden** sizes. Write $t$ for the largest **allowed** blue size. An input with only red and green edges has $t=1$. A valid construction of order $N$ proves a lower bound $N+1$.

## The useful small pattern

Suppose a two-color graph of order $N$ avoids red $K_a$ and green $K_b$, with $a\ge4$ and $b\ge5$. Suppose its vertices split into two parts, each avoiding green $K_{b-1}$. The four-layer extension gives

$$R(3,b,a+1)\ \ge\ 4N+9.$$

Use four copies arranged in a square. Keep the input coloring within each copy. Between opposite copies, same-original pairs are red and different-original pairs blue. Between adjacent copies, same-original pairs are blue and different-original pairs keep the input color. This is the classical four-copy construction.

Add eight vertices, one per choice of a blue layer and orientation. A new vertex sees one layer entirely in blue and the opposite layer entirely in red. In the two remaining layers, which are opposite each other, give it green edges to one part in the first layer and the other part in the second layer. All remaining edges to old vertices are red. The two orientations exchange the parts. Connect two new vertices in blue exactly when their green neighborhoods overlap. All other new pairs are green.

* A red clique meeting the new vertices uses just one of them. The red neighborhood has no two copies of the same original in opposite layers. It projects injectively to a red clique of size at most $a-1$. Without a new vertex, at most one original can repeat unless the entire clique fits on two opposite pairs, giving at most four vertices. The red cap is $a$.
* Two green-adjacent new vertices have no common green neighbor among the old vertices. A single new vertex sees green on two opposite layers with no green edges between them. In each layer it sees a part of green cap $b-2$. The all-new green graph is a complete graph minus a matching, with clique number four. Thus this particular eight-vertex construction requires $b\ge5$.
* The blue graph on the eight new vertices is a matching. Its paired vertices have different blue layers. Each blue layer internally has no blue edge. A blue triangle cannot be formed with a new vertex. An all-old blue triangle would need three distinct layers. Two adjacent layer pairs force all three originals equal, contradicting the opposite pair.

Both instances below have $a=b$ equal to 7 or 9.

The inputs are the signed doubles over primes 101 and 281. The two signs give the partition. In either sign the infinity vertex is green-isolated and the finite green graph is a complement of a Paley graph. The sizes are $204$ and $564$. The resulting orders $824$ and $2264$ yield bounds $825$ and $2265$. They can be reused as inputs to ordinary lifts.

## Seven layers

Take seven layers around a circle, with the special opposite relation replaced by cyclic distance three. The two signs of an original vertex are treated as two parts as above. The specific 14 additional vertices and their internal edges are in `seven.json`. The entries are $[T,C]$. Each $T_i$ has one pair of bit masks per color in the order red, green, blue. Bit $j$ in the first mask gives the color of the edge to sign zero in layer $j$, with the second mask for sign one. $C_{ij}$ is the edge color between added vertices. Diagonal entries are ignored. The two instances have order $7N+14$ and forbidden sizes $(4,b,a+1)$. A finite verification follows below. The data were found by enumerating admissible masks, then searching for a mutually compatible family. No maximality is claimed.

## Eight and sixteen layers

Use the eight- and sixteen-layer patterns from [Beisel, appendix](https://www.ramseygraphs.org/pdf/7/beisel-2026-n-copy-constructions.pdf). The following additions were searched separately.

In this section use the input parameters listed in `CASES` in `bonus.py`. For eight layers the red cap grows by two and the blue cap becomes $3t$. There are five groups of additions. In each group use $t$ sets of $b-1$ new vertices. Inside a set use green and between sets in the same group use blue. Within a group every vertex has identical edges to the old graph, red on a mask of layers and blue elsewhere. In order the five red masks, indexing from bit zero, are $95,207,189,118,252$. Pairs of groups indexed from zero have red edges for $(0,4),(1,3),(2,3)$ and blue edges otherwise. This gives

$$R(3t+1,b,a+2)\ \ge\ 8N+5t(b-1)+1.$$

The packaged checks use $t=1,2$. Blue vertices within any one group contribute at most $t$ to a clique. A single group has an old blue neighborhood of cap $2t$ by the label cover below. Two blue-linked groups share at most one blue layer, contributing at most another $t$. Three blue-linked groups share no blue layer, and no four groups are blue-linked. Red can use at most one vertex per group. Green is confined to one set or the old graph.

For sixteen layers with $t=1$, add one green clique of size $b-1$, using red to layers 0 through 3 and blue to all others. The new forbidden sizes are $(6,b,a+1)$ and the order is $16N+b-1$. This sixteen-layer matrix is different from the double four-copy construction in LIFTS.md.

## Finite checks

`patterns.py` specifies each pair of layers. At P, equal originals give red and unequal originals blue. At Q, equal originals give blue and unequal originals inherit the old color. At a dash every edge is blue. X within one layer acts like Q between distinct originals. The checker verifies matrix symmetry and mask partitions. `explore.py` tests the following bounds, using the actual parameters for every result.

1. In red, the distinct originals must form a red clique. For fixed allowed layers of each sign, a repeated original occupies a P-clique in one sign. Remove those copies, spend one original, and restrict both remaining masks to the positions Q-related to all of these copies. Maximizing over all such P-cliques suffices because repetitions can be processed first. With no repetitions the remaining budget bounds the clique. The recursion may overestimate but cannot omit a larger red clique.
2. Green always projects injectively. An empty allowed set gives zero. If the two signs have no allowed Q or X pair across signs, all members have one sign and the cap drops by one. Otherwise the original cap suffices.
3. For blue with $t=1$, there is at most one vertex per layer. A proposed set of layers requires equality within every connected component of Q edges. Reject a P edge inside such a component or conflicting forced signs there. Ignoring any further constraints only enlarges the set of possible cliques.
4. For $t>1$, an original can occupy any P-independent set $D$ in a blue clique. Give this label $|D|$ distinct group numbers. Two labels may share a group only if a Q or X pair runs between them. For each group, the distinct originals assigned there form a blue clique, hence there are at most $t$ of them. Summing over groups counts the lifted clique exactly once per lifted vertex. `cover.py` constructs these assignments for the full eight layers with three groups and each blue mask with two groups.
5. The extension checker exhausts monochromatic subsets of the extra vertices, or one representative per group for the eight- and sixteen-layer patterns. It intersects their support masks in that color. The appropriate cap for the intersection plus the size of the subset must fit the output cap. For eight layers the preceding multiplicity argument handles blue, while independent repeated green sets do not change the red check.

The four-, seven- and twelve-copy rules without extras are established constructions. The 16-layer theorem with a different extra matrix and the modified neighborhood for $(8,8,8)$ are explained in `LIFTS.md`. The comparison checks do not establish priority for any of the modifications here.
