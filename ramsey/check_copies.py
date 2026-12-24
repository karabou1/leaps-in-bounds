"""Check five three-color copy constructions. Python 3.10+, standard library.
Usage: python check_copies.py 5-7-9 SEED.txt.xz WITNESS.txt.xz
For 7-9-10 only, place the accompanying check_seed.py beside this file.
See COPIES.md for the proof that these finite tests suffice.
"""
import argparse
from functools import cache
from hashlib import sha256
from itertools import combinations
import lzma
from pathlib import Path

# Parameters are seed order, layers, raised color, Paley join order and target order.
CASES = {
    "5-7-9":  (824, 4, 2, 0, 3296),
    "5-8-8":  (824, 4, 1, 0, 3296),
    "6-8-8":  (824, 4, 1, 281, 3577),
    "7-8-8":  (824, 7, 1, 0, 5768),
    "7-9-10": (1974, 7, 1, 0, 13818),
}
SEEDS = {
    824: "14433b6100721735ccabccb43b1f12ce4bb0a975deba5b94b0ec93d0e2feb649",
    1974: "d0bf672f324a960cbf53d173a3cddc5f706cdb81e2169f68583da16ed9875445",
}


def check(ok, error):
    if not ok:
        raise ValueError(error)


def has_clique(adj, remaining, need):
    """Branch on a vertex and restrict larger members to its neighbors."""
    if need == 1:
        return bool(remaining)
    while remaining.bit_count() >= need:
        low = remaining & -remaining
        remaining ^= low
        if has_clique(adj, remaining & adj[low.bit_length()-1], need-1):
            return True
    return False


def check_824(graph):
    """Direct clique search anchored using two automorphisms checked on all edges."""
    n = 824

    def move(x, multiplier, shift):
        layer, r = divmod(x, 204)
        col, sign = divmod(r, 2)
        if layer == 4 or col == 101:
            return x
        return 204*layer + 2*((multiplier*col + shift) % 101) + sign

    translation = [move(x, 1, 1) for x in range(n)]
    scale = [move(x, 4, 0) for x in range(n)]
    for perm in (translation, scale):
        check(sorted(perm) == list(range(n)), "bad permutation")
        check(all(graph[i][j] == graph[perm[i]][perm[j]]
                  for i, j in combinations(range(n), 2)), "not an automorphism")
    # A clique meeting the finite columns translates to meet column zero.
    # The 16 exceptional vertices remain fixed under both permutations.
    anchors = [i for i in range(n) if i >= 816 or i % 204 in (0, 1, 202, 203)]
    check(all(scale[i] == i for i in anchors), "scale moves anchor")
    check(all(any(move(i, 1, b) in anchors for b in range(101)) for i in range(n)),
          "incomplete anchors")
    core = [i for i in anchors if i < 816 and i % 204 < 2]
    fixed = sum(1 << i for i in anchors)
    for c, forbidden in enumerate((3, 7, 8)):
        adj = [sum(1 << j for j, color in enumerate(row) if color == c)
               for row in graph]
        # Zero or one finite column is covered by the fixed set. Otherwise
        # anchor a finite column at 0 and take a second nonzero finite column.
        check(not has_clique(adj, fixed, forbidden), "clique on fixed set")
        for i in core:
            todo = adj[i] & ~fixed
            while todo:
                j = (todo & -todo).bit_length()-1
                check(not has_clique(adj, adj[i] & adj[j], forbidden-2),
                      f"824 seed has a forbidden clique of color {c}")
                while todo & (1 << j):
                    todo ^= 1 << j
                    j = scale[j]


def seed_graph(path, n):
    raw = Path(path).read_bytes()
    if n == 1974:
        from check_seed import verify as verify_seed
        data = verify_seed(raw, 281)
        caps = [2, 8, 8]
    else:
        check(n == 824, "unknown seed")
        uncompressed = lzma.decompress(raw, format=lzma.FORMAT_XZ)
        check(uncompressed.endswith(b"\n"), "expected final LF on 824 seed")
        data = uncompressed[:-1]
        caps = [2, 6, 7]
    check(len(data) == n*(n-1)//2 and set(data) <= set(b"012"), "bad seed format")
    check(sha256(data).hexdigest() == SEEDS[n], "unexpected seed digits")
    graph = [bytearray([3])*n for _ in range(n)]  # 3 denotes the same vertex
    for (i, j), digit in zip(combinations(range(n), 2), data):
        graph[i][j] = graph[j][i] = digit-48
    if n == 824:
        check_824(graph)
    return graph, caps


def opposite(m, i, j):
    return min((i-j) % m, (j-i) % m) == m//2


def prove_layers(m, old_cap):
    """Exhaust positions of copies of the same original vertex in a clique."""
    factor, labels = {4: (2, "11323233"), 7: (3, "1151357233723672336745373677")}[m]
    supports = [frozenset(i for i in range(m) if b >> i & 1)
                for b in range(1, 1 << m)]
    red_sets = [S for S in supports if all(opposite(m,i,j) for i,j in combinations(S,2))]
    blue_sets = [S for S in supports if not any(opposite(m,i,j) for i,j in combinations(S,2))]

    @cache
    def max_red(left, allowed):
        sizes = [0]
        if left:
            for S in red_sets:
                if S <= allowed:
                    new = frozenset(j for j in allowed if all(not opposite(m,i,j) for i in S))
                    sizes.append(len(S) + max_red(left-1, new))
        return max(sizes)

    upper = max_red(old_cap, frozenset(range(m)))
    check(upper <= old_cap+1, "raised color exceeds allowed cap")
    check(len(blue_sets) == len(labels), "missing cover labels")
    for i, S in enumerate(blue_sets):
        mask = int(labels[i], 16)
        check(mask < 1 << factor and mask.bit_count() == len(S), "wrong label count")
        for j, T in enumerate(blue_sets):
            if mask & int(labels[j], 16):
                check(any(not opposite(m,x,y) for x in S for y in T), "invalid cover")
    return factor, upper


def paley():
    """Two colors on 281 vertices. Check both cliques directly after translation."""
    q = 281
    sq = {x*x % q for x in range(1, q)}
    check(len(sq) == 140 and all((-x) % q in sq for x in sq), "bad square set")
    step = bytes(49 if d in sq else 50 for d in range(q))
    for color in (49, 50):
        adj = [sum(1 << j for j in range(q) if i != j and step[(j-i) % q] == color)
               for i in range(q)]
        check(not has_clique(adj, adj[0], 7), "K8 in Paley block")
    return step


def edge(m, i, j, old, raised, colors):
    """Color of an edge with copies i,j. Old code 3 means identical originals."""
    if opposite(m, i, j):
        color = raised if old == 3 else 0
    else:
        color = 0 if old == 3 else old
    return 48 + colors[color]


def rows(G, m, raised, colors, block):
    n = len(G)
    # table[i][j] maps 0,1,2 and diagonal sentinel 3 to output ASCII.
    table = [[bytes(edge(m,i,j,c,raised,colors) for c in range(4))
              for j in range(m)] for i in range(m)]
    if n == 824:  # layer-major order
        suffix = b"0"*len(block)
        for i in range(m):
            translations = [bytes.maketrans(bytes(range(4)), t) for t in table[i]]
            for x, row in enumerate(G):
                yield b"".join([row[x+1:].translate(translations[i])] +
                               [row.translate(t) for t in translations[i+1:]]) + suffix
        for x in range(len(block)):
            yield block[1:len(block)-x]
    else:  # 1,974-vertex lift uses original-major order, exceptional originals first
        check(n == 1974 and not block, "unexpected order")
        originals = [*range(1967, n), *range(1967)]
        blocks = [[bytes(table[i][j][c] for j in range(m)) for c in range(4)]
                  for i in range(m)]
        for pos, x in enumerate(originals):
            rest = [G[x][y] for y in originals[pos+1:]]
            for i in range(m):
                yield blocks[i][3][i+1:] + b"".join(blocks[i][c] for c in rest)


def compare(stream, generated, order):
    count = 0
    digest = sha256()
    for i, row in enumerate(generated):
        check(i < order and len(row) == order-i-1, f"wrong row length at {i}")
        check(stream.read(len(row)) == row, f"color mismatch on row {i}")
        digest.update(row)
        count += 1
    check(count == order and stream.read() == b"\n", "missing rows or bad final LF")
    return digest.hexdigest()


def verify(triple, seed_path, witness_path):
    """Raise on failure. Return the SHA-256 of verified digits excluding final LF."""
    n, m, raised, extra, order = CASES[triple]
    G, caps = seed_graph(seed_path, n)
    factor, upper = prove_layers(m, caps[raised])
    caps[0] *= factor
    caps[raised] = upper
    block = b""
    if extra:
        check(extra == 281 and caps[1:] == [7, 7], "wrong join inputs")
        block = paley()
        caps[0] += 1
    perm = sorted(range(3), key=lambda c: caps[c])
    colors = [perm.index(c) for c in range(3)]
    check(colors[0] == 0 and (not extra or colors == [0,1,2]), "unexpected permutation")
    check([caps[c]+1 for c in perm] == list(map(int, triple.split("-"))), "wrong triple")
    check(order == m*n + len(block), "wrong vertex count")
    with lzma.open(witness_path, "rb", format=lzma.FORMAT_XZ) as stream:
        return compare(stream, rows(G,m,raised,colors,block), order)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("triple", choices=CASES)
    parser.add_argument("seed", type=Path)
    parser.add_argument("witness", type=Path)
    args = parser.parse_args()
    digest = verify(args.triple, args.seed, args.witness)
    n, *_, order = CASES[args.triple]
    print("Seed digits SHA-256:", SEEDS[n])
    print("Witness XZ SHA-256:", sha256(args.witness.read_bytes()).hexdigest())
    print("Witness digits SHA-256:", digest)
    print(f"PASS R({args.triple.replace('-',',')}) >= {order+1} on {order} vertices")


if __name__ == "__main__":
    main()
