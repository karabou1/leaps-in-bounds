"""Controls for check_seed.py. Run python -B test_seed.py. No input files needed."""
from itertools import combinations
import lzma
import unittest

from check_seed import (check_map, contains_clique, exclude_cliques,
                        expected_digits, verify)


class Controls(unittest.TestCase):
    def test_clique_search(self):
        """All 1,024 simple graphs on five vertices. Test sizes 1 through 6."""
        n = 5
        edges = list(combinations(range(n), 2))
        for bits in range(1 << len(edges)):
            present = {e for i, e in enumerate(edges) if bits >> i & 1}
            g = [0] * n
            for i, j in present:
                g[i] |= 1 << j
                g[j] |= 1 << i
            for k in range(1, n + 2):
                truth = any(set(combinations(s, 2)) <= present
                            for s in combinations(range(n), k))
                self.assertEqual(contains_clique(g, (1 << n) - 1, k), truth)

    def test_projection_rejects_collisions_and_nonedges(self):
        source = [2, 1]  # Edge 0--1.
        target = [2, 1, 0]
        check_map(source, 3, [0, 1], target, "positive")
        for mapping in ([0, 0], [0, 2]):
            with self.assertRaisesRegex(ValueError, "failed projection"):
                check_map(source, 3, mapping, target, "negative")

    def test_reader_and_reconstruction(self):
        for q in (101, 281):
            digits = expected_digits(q)
            raw = digits + b"\n"
            packed = lzma.compress(raw, preset=0)
            self.assertEqual(verify(packed, q), digits)
            wrong = bytes([48 + (digits[0] - 48 + 1) % 3]) + raw[1:]
            with self.assertRaisesRegex(ValueError, "differs from construction"):
                verify(lzma.compress(wrong, preset=0), q)
            for bad in (raw[:-2] + b"\n", raw + b"\n", b"9" + raw[1:]):
                with self.assertRaises(ValueError):
                    verify(lzma.compress(bad, preset=0), q)
            with self.assertRaises(ValueError):
                verify(packed + packed, q)

    def test_forced_cliques_without_formula_check(self):
        """Mutate actual edge digits and call the clique test in isolation."""
        q = 101
        n = 7 * q + 7
        digits = expected_digits(q)
        for c, size, reason in ((0, 3, "triangle"), (1, 7, "clique on extras"),
                                (2, 7, "clique on extras")):
            altered = bytearray(digits)
            for i, j in combinations(range(n - size, n), 2):
                altered[i * (2 * n - i - 1) // 2 + (j - i - 1)] = 48 + c
            with self.assertRaisesRegex(ValueError, reason):
                exclude_cliques(altered, q)


if __name__ == "__main__":
    unittest.main(verbosity=2)
