"""Exact replay of two three-color Ramsey witnesses, Python 3.10+ standard library.

    python check_seed.py 3-9-9-1974.txt.xz
    python check_seed.py --prime 101 three-color-ramsey-3-7-7-lower-715.txt.xz

The mathematical check reads the witness edges. The separate construction
check also confirms that these edges come from the stated seven-layer rule.
See SEED.md for why the tests suffice.
"""
import argparse
import hashlib
import lzma
from pathlib import Path


# Each entry is (forbidden Paley clique order, forbidden sizes in the witness).
CASES = {101: (6, (3, 7, 7)), 281: (8, (3, 9, 9))}
TO_OLD = ("1001212", "0012121", "0121210", "1212100",
          "1210012", "2100121", "2121001")
AMONG_EXTRAS = ("102022", "20202", "2220", "021", "22", "0", "")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def vertices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def contains_clique(graph, candidates, need):
    """Exact clique decision. Try each possible first vertex once."""
    if need == 0:
        return True
    while candidates.bit_count() >= need:
        bit = candidates & -candidates
        candidates ^= bit
        v = bit.bit_length() - 1
        if contains_clique(graph, candidates & graph[v], need - 1):
            return True
    return False


def paley_targets(q, k):
    """Check both small comparison graphs directly on all q vertices."""
    squares = {x * x % q for x in range(1, q)}
    targets = {}
    for c in (1, 2):
        g = [sum(1 << y for y in range(q)
                 if x != y and (((x - y) % q in squares) == (c == 1)))
             for x in range(q)]
        require(all(g[x] >> x & 1 == 0 for x in range(q)), "loop in target")
        require(all(g[y] >> x & 1 for x in range(q) for y in vertices(g[x])),
                "asymmetric target")
        require(not contains_clique(g, (1 << q) - 1, k),
                f"target {c} contains K_{k}")
        targets[c] = g
    return targets


def read_digits(blob, q):
    n = 7 * q + 7
    expected = n * (n - 1) // 2
    dec = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    raw = dec.decompress(blob, max_length=expected + 2)
    require(dec.eof and not dec.unused_data, "bad XZ length or trailing stream")
    require(len(raw) == expected + 1 and raw.endswith(b"\n"),
            f"expected {expected} digits and one LF")
    require(not raw[:-1].translate(None, b"012"), "invalid edge color")
    return raw[:-1]


def expected_digits(q):
    """The explicit formula, independent of clique testing."""
    m = 7 * q
    squares = {x * x % q for x in range(1, q)}
    # Row = cyclic layer distance. Column = equal, square, nonsquare.
    rule = ((None, 1, 2), (1, 2, 1), (0, 1, 2), (2, 0, 0))
    row0 = bytearray()
    for d in range(1, m):
        distance = min(d % 7, -d % 7)
        kind = 0 if d % q == 0 else (1 if d % q in squares else 2)
        row0.append(48 + rule[distance][kind])
    out = bytearray()
    for i in range(m):
        out.extend(row0[:m - 1 - i])
        out.extend("".join(w[i % 7] for w in TO_OLD).encode("ascii"))
    out.extend("".join(AMONG_EXTRAS).encode("ascii"))
    return bytes(out)


def decode(digits, n):
    adj = [[0] * n for _ in range(3)]
    pos = 0
    for i in range(n):
        for j in range(i + 1, n):
            row = adj[digits[pos] - 48]
            row[i] |= 1 << j
            row[j] |= 1 << i
            pos += 1
    require(pos == len(digits), "edge count")
    return adj


def check_map(g, mask, images, target, case, distinct_columns_only=False):
    """Check all relevant source edges, including collisions and nonedges."""
    q = len(target)
    for u in vertices(mask):
        allowed = target[images[u]]
        for v in vertices(g[u] & mask & ((1 << u) - 1)):
            if distinct_columns_only and u % q == v % q:
                continue
            require(allowed >> images[v] & 1,
                    f"{case}: failed projection of edge ({u},{v})")


def exclude_cliques(digits, q):
    k, sizes = CASES[q]
    m = 7 * q
    n = m + 7
    old = (1 << m) - 1
    extras = ((1 << n) - 1) ^ old
    adj = decode(digits, n)
    targets = paley_targets(q, k)

    # This includes every triangle type, even those involving extra vertices.
    require(not contains_clique(adj[0], old | extras, sizes[0]),
            "color 0 contains a triangle")
    column = [i % q for i in range(m)]
    inverse = [pow(x, -1, q) if x else 0 for x in column]
    zero_column = sum(1 << j for j in range(0, m, q))

    for c in (1, 2):
        g = adj[c]
        h = targets[c]
        require(sizes[c] == k + 1, "incorrect claimed clique size")
        require(not contains_clique(g, extras, k + 1),
                f"color {c}: clique on extras")
        for x in range(m, n):
            for y in vertices(g[x] & extras):
                require(g[x] & g[y] & old == 0,
                        f"color {c}: two extras share an old neighbor")
            check_map(g, g[x] & old, column, h, f"color {c}, extra {x}")

        # Verify the cyclic shift on the actual old graph. It also preserves
        # equality of columns since q divides m. Extras are now out of play.
        for x in range(m):
            row = g[x] & old
            shifted = ((row << 1) & old) | (row >> (m - 1))
            require(shifted == g[(x + 1) % m] & old,
                    f"color {c}: old graph is not cyclic")

        # A repeated column can be shifted to an edge (0,y), y a multiple
        # of q. Delete y. The remaining clique must be inside this mask.
        for y in vertices(g[0] & zero_column):
            mask = 1 | (old & g[0] & g[y])
            check_map(g, mask, column, h, f"color {c}, repeated column at {y}")

        # For pairwise distinct columns shift one vertex to 0 and delete it.
        # Edges whose endpoints have equal columns cannot occur in this case.
        check_map(g, g[0] & old & ~zero_column, inverse, h,
                  f"color {c}, distinct columns", distinct_columns_only=True)


def verify(blob, q=281):
    digits = read_digits(blob, q)
    require(digits == expected_digits(q), "witness differs from construction")
    exclude_cliques(digits, q)
    return digits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("witness", type=Path)
    parser.add_argument("--prime", type=int, choices=sorted(CASES), default=281)
    args = parser.parse_args()
    q = args.prime
    blob = args.witness.read_bytes()
    digits = verify(blob, q)
    print("XZ SHA-256", hashlib.sha256(blob).hexdigest())
    print("Digit SHA-256", hashlib.sha256(digits).hexdigest())
    print(f"Matched {len(digits)} edge colors on {7*q+7} vertices.")
    print(f"PASS R{CASES[q][1]} >= {7*q+8}")


if __name__ == "__main__":
    main()
