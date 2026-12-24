# One 16-layer construction for several three-color Ramsey bounds

A coloring on $N$ vertices with clique sizes at most $t,a,b$ in colors $C,A,B$ yields one on **$16N+16t$ vertices** with caps $4t,a+1,b+1$, provided $t\ge1$ and $a,b\ge3$. Equivalently,

$$
 R(4t+1,a+2,b+2)\ \ge\ 16\big(R(t+1,a+1,b+1)-1+t\big)+1.
$$

This argument adds $16t$ vertices to a composition of two standard four-copy constructions. The extra vertices are called apexes below. The proof applies to any input with the stated caps. Priority for this extension has not been established.

## Four copies

Take a coloring $G$. Write $x_j$ for copy $j$ of vertex $x$, where $j\in\mathbb Z/4$. Call two indices opposite if their difference is 2. Choose two distinct colors, here called red and blue.

* For the same original vertex, color the edge red on opposite indices and blue otherwise.
* For distinct original vertices, color the edge blue on opposite indices and give it its original color otherwise.

The third color projects injectively to a clique of that color in $G$. A red clique projects to a red clique. Each original vertex has at most two representatives, necessarily opposite if there are two. One double representation adds just one to the size. Two double representations use disjoint opposite pairs, leaving no possible position for a third original vertex. This gives at most four vertices, allowed because the initial red cap is at least three.

For a blue clique, record the positions of each original vertex. The set has one position or two adjacent positions. Assign original vertices represented twice to both groups 1 and 2. Put those represented once in group 1 for position 0 or 1 and group 2 for position 2 or 3. Two distinct vertices in the same group have some non-opposite pair of representatives. Their original edge is therefore blue. Each group is an original blue clique, so the new blue cap is twice the old one.

## The additional vertices

Apply the four-copy rule first with red $A$, blue $C$ and then with red $B$, blue $C$. The 16 layers now have indices $(i,j)$ with outer index $i$ and inner index $j$. Before adding vertices the caps in order $C,A,B$ are $4t,a+1,b+1$.

For each of the 16 cyclic row and column shifts $(u,v)$ of the following matrix, add $t$ apexes. An apex of type $(u,v)$ sends color $M_{i-u,j-v}$ to **every** vertex in layer $(i,j)$, with all subscripts modulo 4.

$$
 M=\begin{pmatrix}
 C&C&C&C\\
 B&B&A&A\\
 B&B&B&B\\
 A&A&B&B
 \end{pmatrix}.
$$

The $A$-support of an apex consists of the four layers it meets in $A$. Give two distinct apexes color $A$ when their $A$-supports are disjoint and color $C$ otherwise. In particular, apexes of the same type have color $C$ between them.

**Color $A$.** An all-apex $A$-clique has at most four vertices by disjointness. A mixed $A$-clique has exactly one apex, since two adjacent apexes have no common $A$-layer. Within the support of that apex, copies of the same original vertex cannot have color $A$ between them. The two occupied rows are opposite, and within each row the two occupied columns are adjacent. Distinct originals on an $A$ edge must have had color $A$ in $G$. Thus at most $a$ old vertices can join the apex.

**Color $B$.** There are no $B$ edges among apexes. An edge of color $B$ between copies of the same original vertex requires opposite rows and the same column. In each column of $M$ no two opposite rows contain $B$. The copies in a mixed $B$-clique therefore project injectively to a $B$-clique in $G$, giving at most $b+1$ vertices including the apex.

**Color $C$.** Two $C$-adjacent apexes must have overlapping $A$-supports. Their row shifts have the same parity. For equal row shifts their column shifts cannot be opposite. Thus a $C$-clique uses at most two row shifts, with at most two column shifts apiece and at most $t$ vertices of each type. The all-apex bound is $4t$. With two different row shifts no old vertex meets every apex in $C$. With a single row shift there are at most $2t$ apexes. The common $C$-neighbors among old vertices lie in just that row, a first-stage four-copy graph of $C$ cap $2t$. This proves the bound in all cases.

### Two immediate uses

* For a two-color $(p,q)$ witness on $N$ vertices, take $C$ absent and $t=1$. This gives $R(5,p+1,q+1)\ge16N+17$ whenever $p,q\ge4$.
* In one four-copy step, a vertex with blue degree $d$ has blue degree $3d+N+1$ afterward. It has $d$ neighbors in its own layer, $d+1$ in each adjacent layer and $N-1$ in the opposite layer. After two steps, each copy of that vertex has $C$-degree $9d+7N+4$. The apexes contribute $4t$ more, as exactly four shifts put $C$ at a fixed layer. Its $C$-neighborhood has $C$ cap at most $4t-1$ and the other two caps remain valid. In particular $N=714,d=204,t=2$ yields $6,846$ vertices avoiding an 8-clique in every color.

### Improving the neighborhood construction

We can reach **$9d+7N+16t$ vertices** with the same caps $4t-1,a+1,b+1$. For the 714-vertex input this gives $6,866$ vertices, hence $R(8,8,8)\ge6,867$.

Start with the $C$-neighborhood of $x$ in layer $(0,0)$ **before** adding apexes, where $d$ is the original $C$-degree of $x$. This retains $9d+7N+4$ vertices. Write $L$ and $R$ for the copies of $x$ at $(1,0)$ and $(3,0)$. Both have been retained. Add the apexes from the matrix construction with two changes.

1. For row shifts $u=2,3$ and even column shifts $v$, take only $t-1$ apexes per type. Keep $t$ per type elsewhere. This gives $16t-4$ apexes.
2. For every apex with $u=1$ and odd $v$, swap its two colors to $L$ and $R$. Thus it sends $B$ to $L$ and $C$ to $R$. Call these apexes modified.

The $A$ argument is unchanged. For a modified apex the only newly available $B$-neighbor is $L$. Its only possible $B$ edge to another copy of the original vertex $x$ runs to $R$, which has just left the $B$-support. The earlier projection proof for $B$ still works.

For $C$, the retained old graph has cap $4t-1$ by adjoining the original center to any clique. In its row 0 the cap is $2t-1$ by the same argument within that row. The other rows have cap $2t$. Row 1 without $L$ has cap $2t-1$, since $L$ is joined in $C$ to every other retained vertex of row 1. Indeed, the copies of $x$ at $(0,0)$ and $(1,0)$ have the same colors to every other vertex in row 1.

A $C$-clique of apexes uses at most two row shifts of the same parity. At a single row shift, at most two adjacent column shifts occur. Hence the counts at row shifts $0,1,2,3$ are bounded respectively by $2t,2t,2t-1,2t-1$. With no old vertices the total is at most $4t-1$. To include old vertices, consider all possibilities.

* A single row shift 0, 2 or 3 uses old vertices only in that row. The corresponding row cap gives the claim.
* With row shift 1 only and no modified apex, at most $t$ apexes occur because their column shifts are even. A mixture of modified and ordinary apexes permits only old vertices in row 1 excluding $L$, with cap $2t-1$. With only modified apexes, at most $t$ occur and the old vertices lie in row 1 excluding $L$, plus possibly $R$, for a total at most $3t\le4t-1$.
* With shifts 0 and 2 there is no common old neighbor. With shifts 1 and 3 the only possible common old neighbor is $R$, in which case every shift-1 apex must be modified. The total is then at most $t+(2t-1)+1=3t$.

## Copy patterns and checks

**Copy patterns.** The finite pattern method follows [C. J. Beisel's note](https://www.ramseygraphs.org/pdf/7/beisel-2026-n-copy-constructions.pdf), including the four-copy construction of Xu, Xie, Exoo and Radziszowski and the [seven- and twelve-copy constructions of B. Jang](https://doi.org/10.5281/zenodo.24153490). The seven-copy construction has also been obtained independently. Below, cyclic distances not explicitly marked $P$ or $N$ are marked $Q$, including distance zero.

| Layers | $P$ distances | $N$ distances | Blue factor |
|---:|---|---|---:|
| 4 | 2 | none | 2 |
| 7 | 3 | none | 3 |
| 12 | 4, 6 | 3 | 4 |

For copies of the same vertex, $P$ gives red and all other pairs give blue. For copies of distinct vertices, $Q$ retains the original color and all other pairs give blue. A third-color clique always projects injectively to the input.

In a red clique each original vertex uses a nonempty set $D$ of positions pairwise marked $P$. Every position used by any other original must be $Q$-related to every member of $D$. The dynamic program in pattern_proof tries each such $D$ within the allowed set, adds its size and restricts the remaining positions to the common $Q$-neighbors in that set. It decrements the number of available original vertices each time. Starting this budget at the original red cap proves the computed upper bound on red clique size.

For blue, each original vertex uses a nonempty $P$-independent set $D$. The script stores one hexadecimal digit per such $D$ in increasing binary position-mask order. Its bits assign $D$ to exactly $|D|$ groups. The checker verifies that whenever two labels share a group, some pair of their positions is $Q$-related. Identical labels automatically have this property via a diagonal pair. Within each group the corresponding distinct originals therefore form a blue clique. Summing over groups counts each lifted blue vertex once, proving the indicated factor. The verification checks the explicit grouping directly and needs no optimization solver.

