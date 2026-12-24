"""Check one signed distance coloring from its XZ bytes. Python 3.10+, standard library.

Usage: python check_distance.py witness.txt.xz --expect 5-7-7-1827
See PROOF.md for the proof connecting the finite checks to the clique exclusions.
"""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
from math import isqrt
from pathlib import Path
import lzma
import sys

# Entry at vertex count N is (first forbidden order k, other two orders t, prime q).
CASES = {
    1826: (5, 7, 101), 5066: (5, 9, 281),
    2417: (6, 7, 101), 6737: (6, 9, 281), 3231: (7, 7, 101),
}
# Each template contains period M, permitted residues with offsets, prefix codes.
TEMPLATES = {
    5: (9, {0: 0, 4: 1, 6: 1, 7: 1}, tuple(range(13))),
    6: (12, {0: 0, 2: 1, 4: 2, 5: 2, 11: 1},
        (0, 1, 10, 19, 20, 16, 11, 7, 2, 22, 17, 13, 8)),
    7: (16, {0: 0, 3: 1, 4: 1, 10: 1, 11: 1, 14: 2},
        (0, 6, 13, 31, 12, 24, 5, 17, 30, 10, 23, 3, 16, 28, 9, 21, 2)),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_file(path):
    packed = Path(path).read_bytes()
    reader = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=256 << 20)
    maximum = max(CASES)
    raw = reader.decompress(packed, max_length=maximum * (maximum - 1) // 2 + 2)
    require(reader.eof and not reader.unused_data, "expected one complete bounded XZ stream")
    require(raw.endswith(b"\n"), "missing final LF")
    edges = len(raw) - 1
    n = (1 + isqrt(1 + 8 * edges)) // 2
    require(n in CASES and n * (n - 1) // 2 == edges, "unrecognized edge count")
    return n, raw[:-1], sha256(packed).hexdigest()


def check_paley(q, t):
    """Exclude either Paley color at order t-1 by normalizing two points to 0 and 1."""
    require(q >= 5 and q % 4 == 1 and all(q % i for i in range(2, isqrt(q) + 1)),
            "field must have prime order congruent to 1 mod 4")
    squares = {i*i % q for i in range(1, q)}
    require(q-1 in squares and len(squares) * 2 == q-1, "bad square set")

    def contains_clique(pool, need):
        if need == 0:
            return True
        for index, x in enumerate(pool):
            if len(pool) - index < need:
                break
            later = [y for y in pool[index+1:] if (y-x) % q in squares]
            if contains_clique(later, need-1):
                return True
        return False

    pool = [x for x in range(2, q) if x in squares and x-1 in squares]
    require(not contains_clique(pool, t-3), "Paley clique of forbidden size")
    return squares


def residue_part(x, y, period, offsets):
    """D(i,j) minus the difference in block numbers. None means color 0."""
    r = (y-x) % period
    return offsets[r] - int(y < x) if r in offsets else None


def check_template(k, period, offsets):
    require(0 in offsets, "equal residues must be allowed")
    residues = range(period)
    part = [[residue_part(x, y, period, offsets) for y in residues] for x in residues]

    # The first residue is translated to 0. Subsequent residues may decrease.
    def extend(prefix):
        require(len(prefix) < k, "color-0 residue clique")
        for y in residues:
            if all(part[x][y] is None for x in prefix):
                extend(prefix + [y])

    extend([0])
    for x, y, z in product(residues, repeat=3):
        a, b, c = part[x][y], part[y][z], part[x][z]
        if None not in (a, b, c):
            require(a + b == c, "distance labels fail additivity")
    return part


def verify(path, expect=None):
    """Return (r-s-t-bound, SHA256 of XZ bytes, SHA256 of just the edge digits)."""
    n, digits, packed_hash = read_file(path)
    k, t, q = CASES[n]
    claim = f"{k}-{t}-{t}-{n+1}"
    require(expect is None or expect == claim, f"wrong claim, found {claim}")
    period, offsets, codes = TEMPLATES[k]
    part = check_template(k, period, offsets)
    squares = check_paley(q, t)
    prefix = len(codes)
    require(prefix < n and all(0 <= code < 2*period for code in codes), "bad prefix")

    # For each ordinary distance the whole row of colors is a prefix of this word.
    word = bytearray()
    for distance in range(1, n-prefix):
        blocks, r = divmod(distance, period)
        if r not in offsets:
            word.append(ord("0"))
            continue
        label = blocks + offsets[r]
        require(1 <= label < 2*q, "ordinary distance label outside range")
        diff = label % q
        is_one = diff != 0 and ((diff in squares) == (label % 2 == 0))
        word.append(ord("1") if is_one else ord("2"))

    cursor = 0
    for i in range(n-1):
        end = cursor + n - 1 - i
        if i >= prefix:
            expected = word[:n-1-i]
        else:
            sign_i, x = divmod(codes[i], period)
            expected = bytearray()
            for j in range(i+1, n):
                if j < prefix:
                    sign_j, y = divmod(codes[j], period)
                    block = 0
                else:
                    block, y = divmod(j, period)
                    sign_j = 0
                if part[x][y] is None:
                    expected.append(ord("0"))
                    continue
                parity = (block + part[x][y] + sign_i + sign_j) % 2
                require(j >= prefix or parity == 1, "duplicate signed point at infinity")
                expected.append(ord("1") + parity)
        require(digits[cursor:end] == expected, f"color mismatch in row {i}")
        cursor = end
    require(cursor == len(digits), "edge count mismatch")
    return claim, packed_hash, sha256(digits).hexdigest()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("witness", type=Path)
    parser.add_argument("--expect", help="r-s-t-bound, for example 5-7-7-1827")
    args = parser.parse_args()
    try:
        claim, packed_hash, digit_hash = verify(args.witness, args.expect)
    except (ValueError, OSError, lzma.LZMAError) as error:
        print(f"FAIL {error}", file=sys.stderr)
        return 1
    r, s, t, bound = claim.split("-")
    print(f"PASS R({r},{s},{t}) >= {bound}   vertices={int(bound)-1}")
    print(f"xz_sha256={packed_hash}\ndigits_sha256={digit_hash}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
