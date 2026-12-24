# Five signed distance colorings

These constructions adapt the distance templates in [Rowley, arXiv 2203.13476](https://arxiv.org/abs/2203.13476). The offset search and exceptional prefix were developed by OpenAI Codex for Adam Karabatakis. The argument below and the finite tests in `check_distance.py` establish the exclusions independently of any reported numerical Ramsey bound.

| Forbidden sizes | Prime $q$ | Period $M$ | Prefix length | Vertices $N$ | Lower bound |
|---|---:|---:|---:|---:|---:|
| (5,7,7) | 101 | 9 | 13 | 1,826 | 1,827 |
| (5,9,9) | 281 | 9 | 13 | 5,066 | 5,067 |
| (6,7,7) | 101 | 12 | 13 | 2,417 | 2,418 |
| (6,9,9) | 281 | 12 | 13 | 6,737 | 6,738 |
| (7,7,7) | 101 | 16 | 17 | 3,231 | 3,232 |

## Running the check

Use Python 3.10 or later with only the standard library. Pass the exact witness and the four numbers `k-t-t-L`, where $L=N+1$. For example,

~~~sh
python check_distance.py witnesses/three-color-ramsey-5-7-7-lower-1827.txt.xz --expect 5-7-7-1827
~~~

The checker requires a single XZ stream containing one ASCII digit for each edge in lexicographic order $(i,j)$ with $0\le i<j<N$, then a single LF. The length identifies the case. The checker tests its mathematical ingredients and compares every row with the actual digits. It prints hashes of the original compressed file and the digits without LF. No stored digest is used to decide correctness. Run `python test_distance.py PATH_TO_XZ_DIRECTORY` for all five files and negative controls.

## Pair labels and color 0

Fix one row with forbidden sizes $(k,t,t)$. The table `TEMPLATES[k]` specifies $M$, offsets $h$ indexed by a subset $J$ of residues modulo $M$, and a list of exceptional vertex codes. Vertex numbers start at 0. Each prefix code $uM+x$ gives its sign bit $u$, residue $x$ and block $B=0$. An ordinary vertex at absolute index $j$ has $u=0$ and $j=BM+x$, $0\le x<M$.

For $i<j$ put $r=(x_j-x_i)\bmod M$. If $r\notin J$, use color 0. Otherwise define

$$D_{ij}= B_j-B_i+h(r)-[x_j<x_i].$$

On ordinary vertices this is $\lfloor(j-i)/M\rfloor+h(r)$. To exclude a color-0 $K_k$, translate the first residue to 0. The recursive search in `check_template` tries each possible next residue whose forward difference from every earlier one is outside $J$. This includes decreases in the residues. Repetition is impossible as $0\in J$. The search never reaches length $k$.

## Every clique avoiding color 0 maps to a signed graph

For each ordered triple of residues, `check_template` verifies that the residue terms in $D$ add whenever all three labels exist. The block differences telescope. Consequently $D_{ij}+D_{j\ell}=D_{i\ell}$ on each triangle avoiding color 0.

Consider any clique with only colors 1 and 2. Assign signs $\sigma_i$ so that

$$\sigma_i\sigma_j=(-1)^{D_{ij}+u_i+u_j}.$$

This is possible by choosing the first sign to be $+1$ and setting every other sign from its pair with the first vertex. Additivity gives the required product on every other pair.

Assign ordinary vertices coordinates in $\mathbb F_q$ by taking the first ordinary coordinate as 0 and subsequent coordinates as their labels from that vertex modulo $q$. Pair differences are $D_{ij}$ modulo $q$. The checker examines every ordinary distance whose residue is in $J$, and verifies $0<D_{ij}<2q$. Equal coordinates therefore require $D_{ij}=q$, so the two signs are opposite. Assign all prefix vertices the coordinate $\infty$. For every prefix pair avoiding color 0 the checker requires opposite signs. Each coordinate thus occurs at most twice in the clique.

For distinct finite coordinates let $\chi(x,y)$ be the quadratic character of $y-x$. A pair involving $\infty$ and a finite coordinate has $\chi=+1$. The prime check ensures $-1$ is a square, so $\chi$ is symmetric. The regeneration in `verify` implements exactly the following signed graph rule.

- For distinct coordinates use color 1 when $\chi(x_i,x_j)=\sigma_i\sigma_j$, and color 2 otherwise.
- For equal coordinates use color 2.

Indeed, for ordinary pairs the exponent of the sign product is just the distance label. For pairs involving a prefix the code computes the sign product from the full formula and requires a negative product for coincident infinite coordinates.

## Reducing to a small Paley test

In a monochromatic clique of size at least three, two vertices over the same coordinate are impossible. Their signs are opposite, so their edges to any third vertex have different colors. Now let $\epsilon=+1$ for a color-1 clique or $-1$ for a color-2 clique. Then every pair satisfies $\chi(x_i,x_j)=\epsilon\sigma_i\sigma_j$.

If $\infty$ occurs, all finite signs agree, and removing $\infty$ leaves a finite clique with constant character $\epsilon$. Otherwise remove one finite coordinate $z$ and send the others to $1/(x-z)$. The character of a transformed difference is the product of the three original pair characters on the triangle through $z$, since $-1$ is a square and inversion preserves quadratic character. The signs cancel, leaving $\epsilon$. In either case an alleged monochromatic $K_t$ would give $t-1$ distinct finite points with all pair differences of the same character.

The function `check_paley` verifies primality by trial division. Normalize any two of these $t-1$ points to 0 and 1 by translation and division by their difference. All differences now become nonzero squares, for either original character. The other $t-3$ points must lie among the common square neighbors of 0 and 1. An exhaustive search in increasing order, keeping only later square neighbors at every step, rules out such a subset. This excludes both remaining forbidden cliques and proves the lower bound in each row.
