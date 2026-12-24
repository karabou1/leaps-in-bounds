"""Control tests. Arguments: the 824-vertex seed and the 5-7-9 witness, both XZ."""
from itertools import combinations
import argparse
import io
import lzma
from pathlib import Path
from tempfile import TemporaryDirectory
from check_copies import check, check_824, compare, has_clique, seed_graph, verify


def reject(message, f, *args):
    try:
        f(*args)
    except ValueError as exc:
        check(message in str(exc), f"wrong rejection reason: {exc}")
        print("Rejected:", exc)
    else:
        raise RuntimeError("unexpected acceptance")


def small_graphs():
    pairs = list(combinations(range(5), 2))
    for bits in range(1 << len(pairs)):
        adj = [0]*5
        for k, (i,j) in enumerate(pairs):
            if bits >> k & 1:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
        for size in range(1, 7):
            expected = any(all(adj[i] >> j & 1 for i,j in combinations(S, 2))
                           for S in combinations(range(5), size))
            check(has_clique(adj, 31, size) == expected, "clique search mismatch")
    print("Checked all 1,024 graphs of order 5 at clique sizes 1 through 6.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=Path)
    parser.add_argument("witness", type=Path)
    args = parser.parse_args()
    small_graphs()
    print("Valid 5-7-9 digits SHA-256:", verify("5-7-9", args.seed, args.witness))
    G, _ = seed_graph(args.seed, 824)
    # Forcing a triangle among fixed vertices preserves the two permutations.
    for i,j in combinations(range(821,824), 2):
        G[i][j] = G[j][i] = 0
    reject("clique on fixed set", check_824, G)
    with TemporaryDirectory() as tmp:
        changed = Path(tmp)/"mutated.txt.xz"
        digits = bytearray(lzma.decompress(args.witness.read_bytes()))
        digits[-2] = 48 + (digits[-2]-48+1) % 3
        changed.write_bytes(lzma.compress(digits, preset=1))
        reject("color mismatch on row 3294", verify, "5-7-9", args.seed, changed)
        seed = bytearray(lzma.decompress(args.seed.read_bytes()))
        seed[0] = 48 + (seed[0]-48+1) % 3
        changed.write_bytes(lzma.compress(seed, preset=1))
        reject("unexpected seed digits", verify, "5-7-9", changed, args.witness)
    reject("bad final LF", compare, io.BytesIO(b"01\n"), [b"0",b""], 2)
    reject("color mismatch", compare, io.BytesIO(b""), [b"0",b""], 2)
    print("All control tests passed.")


if __name__ == "__main__":
    main()
