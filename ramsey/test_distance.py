"""Recheck all five saved colorings, then deliberately break several inputs."""
import lzma
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import check_distance as d


def reject(f, *args):
    try:
        f(*args)
    except (ValueError, lzma.LZMAError):
        return
    raise RuntimeError(f"expected a rejection by {f.__name__}")


def run(root):
    paths = {}
    for n, (k, t, _) in d.CASES.items():
        name = f"three-color-ramsey-{k}-{t}-{t}-lower-{n+1}.txt.xz"
        paths[n] = root / name
        d.verify(paths[n], f"{k}-{t}-{t}-{n+1}")
    print("PASS all five signed distance colorings")

    # Negative controls for the mathematical ingredients.
    reject(d.check_paley, 101, 6)  # Paley(101) contains K5.
    reject(d.check_paley, 281, 8)  # Paley(281) contains K7.
    reject(d.check_template, 4, *d.TEMPLATES[5][:2])  # A zero-color K4 is possible.
    reject(d.check_template, 5, 9, {0: 0, 4: 1, 6: 1, 7: 2})  # Inconsistent carry.
    print("PASS both smaller Paley cutoffs, bad residue cutoff and bad offset rejected")

    # Test the first prefix row, an interior ordinary row and the last edge.
    seed = paths[1826]
    reject(d.verify, seed, "5-7-7-1828")
    packed = seed.read_bytes()
    raw = lzma.decompress(packed)
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "control.txt.xz"
        for pos in (0, len(raw)//2, len(raw)-2):
            data = bytearray(raw)
            data[pos] = 48 + (data[pos] - 48 + 1) % 3
            path.write_bytes(lzma.compress(bytes(data), preset=0))
            reject(d.verify, path)
        for data in (packed[:-1], packed + packed, lzma.compress(raw[:-1], preset=0)):
            path.write_bytes(data)
            reject(d.verify, path)
    print("PASS wrong claim, three edge mutations, truncation, extra stream and missing LF rejected")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python test_distance.py FOLDER_WITH_FIVE_XZ_FILES")
    run(Path(sys.argv[1]))
