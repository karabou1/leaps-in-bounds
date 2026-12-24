"""Paley and signed doubles over a prime field, as two-color seed matrices.

Zero is red, one blue. The diagonal zero is only a placeholder.
The checker enumerates all forbidden cliques containing each representative.
Translations together with simultaneous sign reversal preserve both colors and
leave at most two orbits of vertices. The checks validate those generators.
"""
from math import isqrt
from pathlib import Path
import argparse


def color_matrix(q, double=True):
    """Return an indexable list of bytes objects. Vertex 2*x+i has sign (-1)**i.
    For a double the projective point at infinity is x=q.
    """
    if q < 5 or q % 4 != 1 or any(q % a == 0 for a in range(2,isqrt(q)+1)):
        raise ValueError("expected a prime congruent to one modulo four")
    squares = {a*a % q for a in range(1,q)}

    def color(i,j):
        if i == j:
            return 0
        if not double:
            return int((i-j) % q not in squares)
        x,u = divmod(i,2)
        y,v = divmod(j,2)
        if x == y:
            return 1
        same = x==q or y==q or (x-y)%q in squares
        return int(same != (u==v))
    n = 2*q+2 if double else q
    return [bytes(color(i,j) for j in range(n)) for i in range(n)]


def check(q,double,k):
    rows = color_matrix(q,double)
    n = len(rows)
    if any(rows[i][j]!=rows[j][i] for i in range(n) for j in range(n)):
        raise ValueError("asymmetric matrix")
    perms = [[(i+1)%q for i in range(n)]]
    if double:
        perms = [[(i+2)%(2*q) if i<2*q else i for i in range(n)],
                 [i^1 for i in range(n)]]
    for perm in perms:
        if sorted(perm)!=list(range(n)) or any(
                rows[i][j] != rows[perm[i]][perm[j]] for i in range(n) for j in range(n)):
            raise ValueError("invalid symmetry")
    reps = [0,2*q] if double else [0]
    for c in range(2):
        neighbors = [sum(1<<j for j in range(n) if i!=j and row[j]==c)
                     for i,row in enumerate(rows)]
        def contains(mask,size):
            if size==1:
                return bool(mask)
            while mask.bit_count() >= size:
                bit = mask & -mask
                mask ^= bit
                if contains(mask & neighbors[bit.bit_length()-1],size-1):
                    return True
            return False
        for i in reps:
            if contains(neighbors[i],k-1):
                raise ValueError(f"found forbidden K{k} of color {c} through {i}")
    print(f"Verified ({k},{k};{n}); q={q}, double={double}")
    return rows
