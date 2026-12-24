# Three-color Ramsey lower bounds

This collection contains 31 explicit edge colorings and a construction-specific verifier. For a row with parameters $(r,s,t)$ and value $L$, the coloring of $K_{L-1}$ avoids a clique of order $r$ in color 0, order $s$ in color 1 and order $t$ in color 2. It therefore witnesses $R(r,s,t) \ge L$.

## Reproduce the checks

Use 64-bit Python 3.10 or later with the standard library and XZ support. Download or clone the whole repository at the cited commit. From the directory containing the `ramsey` folder, run either command below. The first checks the whole collection. The second checks one row with its prerequisites.

~~~sh
python -B ramsey/check.py
python -B ramsey/check.py 3-9-9
~~~

There are no network calls or solver dependencies. Each PASS line in [RESULTS.txt](RESULTS.txt) records a triple, bound, order, SHA-256 of the stored XZ and SHA-256 of the digits excluding the final line feed. An error terminates the run. The files in `witnesses/` contain upper triangles in lexicographic order $(0,1),(0,2),\ldots,(1,2),\ldots$ followed by a single LF. The largest file expands to over 525 million digits. Keep the witnesses compressed. The checker reads the largest rows incrementally.

These are local construction checks by OpenAI Codex for Adam Karabatakis. The results have not been certified by the Leaps in Bounds general checker. They are proposed for review as attestations. The table gives explicit attainable values. It makes no claim that each value is a new record or that the constructions are independent discoveries.

## How to audit a row

[check.py](check.py) specifies the inputs and dispatches by triple. Every route checks the mathematical restrictions and compares the supplied edge digits to the construction. The hashes are for identification. The exclusions come from finite enumeration and the arguments in the linked notes.

| Group | Count | What to inspect |
|---|---:|---|
| Seven layers | 1 | [SEED.md](SEED.md) verifies the 1,974-vertex seed, including the seven extra vertices. |
| Signed distances | 5 | [PROOF.md](PROOF.md) explains the reduction to residue patterns and finite field cliques. |
| Copy rules | 5 | [COPIES.md](COPIES.md) checks the input, possible copy positions and optional join. |
| Extensions | 9 | [EXTENSIONS.md](EXTENSIONS.md) and `bonus.py` check the allowable layer masks of each monochromatic set of extra vertices. |
| Repeated copies | 8 | [LIFTS.md](LIFTS.md), `lift_rules.py` and `copy_checks.py` treat successive lifts, optional apex vertices, neighborhoods and joins. |
| Large lifts | 3 | [LIFTS.md](LIFTS.md) and `large.py` apply the repeated-copy rules to the new seed in a different vertex order. |

### Base cases and reductions

* For the 182-vertex two-color distance vector, subtract the least vertex of a supposed clique. All distances are preserved and the result contains vertex zero. The search in `bonus.two` therefore needs just that anchor in each color. The order of the two colors is reversed from the source.
* For the signed doubles on 204 and 564 vertices, `baseline/paley.py` verifies that field translation and simultaneous sign reversal preserve colors. Each vertex can be moved to a representative over zero or infinity. Searching the corresponding neighborhoods suffices. For the single-sign green restriction, infinity is isolated and the same translation handles the finite vertices.
* For the 714-vertex coloring, `lift_rules.seed_proof` checks translation of the finite part and a multiplier fixing the seven exceptions. A clique in the finite part can be translated to contain zero. Otherwise choose an exceptional vertex in it as anchor. Test the second vertex up to the verified multiplier and exhaust the common neighborhood.
* For the 940-vertex cyclic vector, rotate a putative clique so a shortest cyclic gap $f$ runs from 0 to $f$. The remaining successive gaps, including the last gap back to zero, must each be at least $f$. The recursion in `lift_rules.big_seed` enforces that condition and intersects color neighborhoods. In each such search, choosing a candidate and intersecting the remaining set with its neighbors enumerates every possible extension.
* For a Paley join block, an affine map taking the first two vertices to 0 and 1 sends each difference to its quotient by the first difference. In a monochromatic clique these quotients are squares. This explains why searching common square neighbors suffices for both colors. All edges across a join have a third color absent inside the block. Thus a clique in this color can gain at most one vertex, and either other color stays on just one side.
* In the 16-layer cases, apply the four-layer rule twice, once to each color being raised. The checked apex matrix adds 32 vertices when the original third-color cap is two. Restricting to the third-color neighborhood of a vertex reduces that cap by one, since the center extends any such clique in its neighborhood. For the modified apex incidences the separate checks and proof in [LIFTS.md](LIFTS.md) apply. The large cases verify the cyclic portion before using it to generate repeated row prefixes.

### Controls

From inside the `ramsey` folder run the following commands. These exercise small exhaustive comparisons and rejection of altered inputs.

~~~sh
python -B test_seed.py
python -B test_distance.py witnesses
python -B test_copies.py ingredients/824.txt.xz witnesses/three-color-ramsey-5-7-9-lower-3297.txt.xz
python -B test_rows.py
~~~

## Sources and credit

Adam Karabatakis's project used OpenAI Codex for construction, search and verification. The 714-vertex starting point is from [Leaps in Bounds PR 683](https://github.com/daniel-munro/leaps-in-bounds/pull/683), originally found with Claude Opus 5.6 (Anthropic). The 824-vertex coloring is included as a prerequisite. Four of these rows are straightforward consequences of that coloring. The two distance vectors in `baseline/seeds.tsv` are from [Julien Courties, Atlas v25](https://github.com/JuloJC/multicolour-ramsey-numbers). The 940-vertex construction is attributed to Rowley. See also [Rowley on templates](https://arxiv.org/abs/2203.13476) and the references to Beisel and earlier copy constructions in the notes.

The 1,974-vertex coloring was obtained by changing the field in the seven-layer construction. [C. Kremer's earlier work](https://doi.org/10.5281/zenodo.25099774) gives a closely related 1,967-vertex coloring. Under the layer relabeling $i\mapsto 2i\bmod 7$, the comparison involves changing 1,967 same-column edges at our layer distance three from color 1 to color 2 and adjoining seven vertices. The 1,974-vertex coloring also enters the rows for $(7,9,10)$, $(8,10,10)$, $(9,10,10)$ and $(10,10,10)$.

## Index

| Triple | Lower bound | Vertices | Group | Evidence |
|---|---:|---:|---|---|
| (3,9,9) | 1,975 | 1,974 | Seven layers | [XZ](witnesses/three-color-ramsey-3-9-9-lower-1975.txt.xz) |
| (3,9,10) | 2,265 | 2,264 | Extensions | [XZ](witnesses/three-color-ramsey-3-9-10-lower-2265.txt.xz) |
| (4,7,8) | 1,443 | 1,442 | Extensions | [XZ](witnesses/three-color-ramsey-4-7-8-lower-1443.txt.xz) |
| (4,7,9) | 1,663 | 1,662 | Extensions | [XZ](witnesses/three-color-ramsey-4-7-9-lower-1663.txt.xz) |
| (4,9,10) | 3,963 | 3,962 | Extensions | [XZ](witnesses/three-color-ramsey-4-9-10-lower-3963.txt.xz) |
| (5,7,7) | 1,827 | 1,826 | Signed distances | [XZ](witnesses/three-color-ramsey-5-7-7-lower-1827.txt.xz) |
| (5,7,9) | 3,297 | 3,296 | Copy rules | [XZ](witnesses/three-color-ramsey-5-7-9-lower-3297.txt.xz) |
| (5,8,8) | 3,297 | 3,296 | Copy rules | [XZ](witnesses/three-color-ramsey-5-8-8-lower-3297.txt.xz) |
| (5,9,9) | 5,067 | 5,066 | Signed distances | [XZ](witnesses/three-color-ramsey-5-9-9-lower-5067.txt.xz) |
| (5,10,10) | 9,057 | 9,056 | Repeated copies | [XZ](witnesses/three-color-ramsey-5-10-10-lower-9057.txt.xz) |
| (6,6,10) | 2,918 | 2,917 | Extensions | [XZ](witnesses/three-color-ramsey-6-6-10-lower-2918.txt.xz) |
| (6,7,7) | 2,418 | 2,417 | Signed distances | [XZ](witnesses/three-color-ramsey-6-7-7-lower-2418.txt.xz) |
| (6,7,8) | 3,271 | 3,270 | Extensions | [XZ](witnesses/three-color-ramsey-6-7-8-lower-3271.txt.xz) |
| (6,8,8) | 3,578 | 3,577 | Copy rules | [XZ](witnesses/three-color-ramsey-6-8-8-lower-3578.txt.xz) |
| (6,9,9) | 6,738 | 6,737 | Signed distances | [XZ](witnesses/three-color-ramsey-6-9-9-lower-6738.txt.xz) |
| (6,9,10) | 9,033 | 9,032 | Extensions | [XZ](witnesses/three-color-ramsey-6-9-10-lower-9033.txt.xz) |
| (6,10,10) | 9,854 | 9,853 | Repeated copies | [XZ](witnesses/three-color-ramsey-6-10-10-lower-9854.txt.xz) |
| (7,7,7) | 3,232 | 3,231 | Signed distances | [XZ](witnesses/three-color-ramsey-7-7-7-lower-3232.txt.xz) |
| (7,7,9) | 5,773 | 5,772 | Extensions | [XZ](witnesses/three-color-ramsey-7-7-9-lower-5773.txt.xz) |
| (7,7,10) | 6,653 | 6,652 | Extensions | [XZ](witnesses/three-color-ramsey-7-7-10-lower-6653.txt.xz) |
| (7,8,8) | 5,769 | 5,768 | Copy rules | [XZ](witnesses/three-color-ramsey-7-8-8-lower-5769.txt.xz) |
| (7,9,10) | 13,819 | 13,818 | Copy rules | [XZ](witnesses/three-color-ramsey-7-9-10-lower-13819.txt.xz) |
| (7,10,10) | 15,849 | 15,848 | Repeated copies | [XZ](witnesses/three-color-ramsey-7-10-10-lower-15849.txt.xz) |
| (8,8,8) | 6,867 | 6,866 | Repeated copies | [XZ](witnesses/three-color-ramsey-8-8-8-lower-6867.txt.xz) |
| (8,8,9) | 11,457 | 11,456 | Repeated copies | [XZ](witnesses/three-color-ramsey-8-8-9-lower-11457.txt.xz) |
| (8,8,10) | 11,738 | 11,737 | Repeated copies | [XZ](witnesses/three-color-ramsey-8-8-10-lower-11738.txt.xz) |
| (8,9,9) | 13,217 | 13,216 | Repeated copies | [XZ](witnesses/three-color-ramsey-8-9-9-lower-13217.txt.xz) |
| (8,10,10) | 18,927 | 18,926 | Large lifts | [XZ](witnesses/three-color-ramsey-8-10-10-lower-18927.txt.xz) |
| (9,9,9) | 15,073 | 15,072 | Repeated copies | [XZ](witnesses/three-color-ramsey-9-9-9-lower-15073.txt.xz) |
| (9,10,10) | 31,617 | 31,616 | Large lifts | [XZ](witnesses/three-color-ramsey-9-10-10-lower-31617.txt.xz) |
| (10,10,10) | 32,414 | 32,413 | Large lifts | [XZ](witnesses/three-color-ramsey-10-10-10-lower-32414.txt.xz) |
