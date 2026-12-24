"""Get the 182-vertex distance graph from Courties v25, with colors reversed."""
from pathlib import Path
import csv

def load(a,b):
    if (a,b)!=(9,6):raise ValueError("unsupported seed")
    with (Path(__file__).resolve().parent/'baseline/seeds.tsv').open() as f:
        d=next(r['vector'] for r in csv.DictReader(f,delimiter='\t') if r['cliques']=='6,9')
    if len(d)!=181 or set(d)!=set('01'):raise ValueError("bad seed")
    v=[0]+[1-int(x) for x in d]
    return [bytes(v[abs(i-j)] for j in range(182)) for i in range(182)]

def adj(B,color):
    return [sum(1<<j for j,c in enumerate(r) if c==color and i!=j) for i,r in enumerate(B)]
def contains(A,mask,h):
    if h<=1:return bool(mask) or h==0
    while mask.bit_count()>=h:
        b=mask&-mask
        mask^=b
        if contains(A,mask&A[b.bit_length()-1],h-1):return True
    return False
