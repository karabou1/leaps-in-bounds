"""Negative controls for the row checker and a complete matrix extension."""
import check, lzma
from tempfile import TemporaryDirectory
from pathlib import Path


def reject(fn, *args):
    try:
        fn(*args)
    except (ValueError, RuntimeError, AssertionError):
        return
    raise RuntimeError("invalid input accepted")


if __name__ == "__main__":
    with TemporaryDirectory() as root:
        p = Path(root) / "changed.xz"
        rows = [b"01", b"2", b""]
        for data in (b"012", b"0121\n", b"112\n", b"012\n\n", b"01\n"):
            p.write_bytes(lzma.compress(data))
            reject(check.match_rows, p, 3, iter(rows))
        p.write_bytes(lzma.compress(b"012\n"))
        check.match_rows(p, 3, iter(rows))
        reject(check.match_rows, p, 3, [b"0", b"12", b""])
        reject(check.match_rows, p, 3, [b"01", b"3", b""])
        key = "4-7-8"
        data = bytearray(lzma.decompress(check.path(key).read_bytes()))
        data[-2] = 48 + (data[-2] - 47) % 3
        p.write_bytes(lzma.compress(data))
        reject(check.verify, key, p)
    print("PASS row lengths, alphabet, exact suffix, and corrupted final edge of 4-7-8")
