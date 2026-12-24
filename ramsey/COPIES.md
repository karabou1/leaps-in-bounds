# Five lower bounds from copy constructions

These are consequences of two explicit three-colorings and the four- and seven-copy rules. The 824-vertex seed is the coloring for [R(3,7,8) ≥ 825](https://leapsinbounds.org/constants/three-color-ramsey-3-7-8/). The 1,974-vertex seed is described in SEED.md. The four-copy and seven-copy constructions originate in prior work, including the Xu, Xie, Exoo and Radziszowski family and C. J. Beisel’s seven-copy construction. The finite argument below checks the specific patterns used here and requires no assumption about their published proofs.

| Target | Seed order | Copies | Raised seed color | Added vertices | Final caps in output color order |
|---|---:|---:|---:|---:|---|
| R(5,7,9) ≥ 3,297 | 824 | 4 | 2 | 0 | 4, 6, 8 |
| R(5,8,8) ≥ 3,297 | 824 | 4 | 1 | 0 | 4, 7, 7 |
| R(6,8,8) ≥ 3,578 | 824 | 4 | 1 | 281 | 5, 7, 7 |
| R(7,8,8) ≥ 5,769 | 824 | 7 | 1 | 0 | 6, 7, 7 |
| R(7,9,10) ≥ 13,819 | 1,974 | 7 | 1 | 0 | 6, 8, 9 |

A cap is an upper bound on a monochromatic clique size. A coloring of order N with caps r−1, s−1, t−1 proves R(r,s,t) ≥ N+1.

## Replay

Use Python 3.10 or later with its standard library. The arguments to check_copies.py are the hyphenated triple as in the first example, the compressed seed file and the compressed target file. For 7-9-10 place the accompanying check_seed.py alongside check_copies.py. Use the 824-vertex files for the controls.

~~~sh
python check_copies.py 5-7-9 ingredients/824.txt.xz witnesses/three-color-ramsey-5-7-9-lower-3297.txt.xz
python check_copies.py 7-9-10 witnesses/three-color-ramsey-3-9-9-lower-1975.txt.xz witnesses/three-color-ramsey-7-9-10-lower-13819.txt.xz
python test_copies.py ingredients/824.txt.xz witnesses/three-color-ramsey-5-7-9-lower-3297.txt.xz
~~~

A successful check verifies the seed, the finite clique bounds, the vertex count, the final color permutation, and every target edge in repository order. The terminal newline is checked and excluded from the digit hashes. The checker prints the SHA-256 of the supplied XZ file separately. The controls compare the recursive clique search to brute force for every labeled graph on five vertices, force a forbidden triangle while preserving the seed symmetries, alter the last witness digit and the first seed digit, and test trailing and missing data.

## Verifying the seeds

The checker requires the exact seed digit hashes stated in SEEDS. For 1,974 vertices it invokes the full proof checks in check_seed.py. For the 824-vertex seed it constructs each color adjacency from the input and directly excludes cliques of orders 3, 7 and 8 respectively.

Index the first 816 vertices as 204i + 2x + s, with i from 0 to 3, x from 0 to 101, and s either 0 or 1. Call x below 101 a finite column and let 101 stand for infinity. The final eight vertices and the infinity vertices remain fixed under the permutations below.

The verifier checks that both x ↦ x+1 and x ↦ 4x modulo 101, acting on all finite columns, are permutations preserving **every** edge color. If a clique meets at most one finite column, translate that column to zero and search just the set of vertices fixed by scaling. If it meets two or more finite columns, translate a chosen finite vertex into column zero and choose a second vertex in a nonzero finite column. Scaling fixes the first vertex. Testing a single representative of each orbit of possible second vertices suffices because the entire clique moves with that representative. Search the common neighborhood for the remaining clique. The recursive search removes one possible first vertex at a time and restricts subsequent vertices to remaining neighbors. This enumerates every possible clique up to the checked symmetries.

## Copy argument

For m equal to 4 or 7, make a vertex (x,i) for every seed vertex x and every layer i modulo m. Call layers opposite if their cyclic distance is floor(m/2). Blue denotes seed color 0, red the raised seed color. Write a for the seed red cap and t for its blue cap.

| Layer relation | Same original | Different originals |
|---|---|---|
| Opposite | Red | Blue |
| Other | Blue | Original edge color |

The third color projects injectively to a clique of that color in the seed, preserving its cap.

**Red.** The distinct original vertices of a red clique form a seed red clique, so there are at most a of them. A single original can occur on a nonempty support S of pairwise opposite layers. Across distinct originals, no pair of occupied layers can be opposite. The function max_red processes up to a originals. At each step it considers every such S inside the allowed layers, counts its size, and permits the next original only in layers non-opposite to all of S. It also allows stopping. Hence every red clique is counted by a branch of this finite maximization. The resulting bound is at most a+1 for each case.

**Blue.** The support S of each original in a blue clique is a nonempty set with no opposite pair. The checker enumerates these sets by increasing binary mask. A hexadecimal digit per support supplies a set of labels drawn from two labels for m=4 or three labels for m=7. It verifies that S receives exactly |S| distinct labels. Whenever two supports share a label, it checks that some pair across them is non-opposite. Thus any two distinct originals assigned that label must have a blue seed edge. Each label counts at most t originals. Summing these counts gives the blue clique size exactly, hence at most 2t or 3t respectively.

## The join and file identity

For R(6,8,8), append a 281-vertex block with seed colors 1 and 2 according to whether a nonzero difference modulo 281 is a square. The script checks symmetry of the square set. Translation preserves the difference rule, so searching for a seven-clique inside each color neighborhood of 0 excludes both types of eight-clique. Every cross edge is blue. A non-blue clique stays within a block, and a blue clique can use at most one of the additional vertices.

Finally sort the three caps increasingly, breaking ties by original color number. For seed order 824 the file lists vertices by layer then seed index, followed by the joined block if present. For order 1,974 it lists each original’s seven copies consecutively, with originals 1,967 to 1,973 first and 0 to 1,966 after them. The checker generates the strict upper triangle in that order and compares the complete sequence with the submitted witness.
