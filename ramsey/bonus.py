"""Small, explicit extensions to copy constructions. See check.py.
The three internal colors are red=0, green=1, blue=2. Parameters a,b
are red/green forbidden sizes. t is the old *allowed* size in blue.
A graph with no blue edges has t=1. Python >=3.10, standard library.
"""
from pathlib import Path
from functools import cache
from itertools import combinations
import json
import sys
from explore import Model, elements
from bases import load, contains, adj
from baseline.paley import check as field
from lift_rules import check, seed_proof, SEED
from cover import cover

ROOT=Path(__file__).resolve().parent
CASES=[(4,7,7,1),(4,9,9,1),(7,7,7,1),(7,9,9,1),
       (8,6,6,1),(8,7,7,1),(16,6,6,1),(16,9,6,1),(16,7,7,1),(16,9,9,1),
       (8,7,7,2),(8,8,7,2)]

@cache
def two(a,b):
    if (a,b)==(9,6):
        B=load(a,b)
        check(len(B)==182 and all(B[i][j]==B[0][abs(i-j)] in [0,1]
              for i in range(len(B)) for j in range(len(B))), 'linear seed')
        # Subtract the smallest vertex of a putative clique.
        for c,h in enumerate((a,b)):
            A=adj(B,c)
            check(not contains(A,A[0],h-1),'linear seed clique')
        return B
    check(a==b and a in [6,7,9],'unknown seed')
    B=field(101 if a!=9 else 281,a!=6,a)
    if a!=6:
        # Each sign has a green-isolated infinity vertex and a Paley core.
        A=adj(B,1)
        for s in range(2):
            mask=sum(1<<i for i in range(s,len(B),2))
            check(not A[len(B)-2+s]&mask,'infinity neighbor')
            # Translation is checked in paley.check, allowing anchor s.
            check(not contains(A,A[s]&mask,b-2),'half contains green K_(b-1)')
    return B

@cache
def design(m,a,b,t=1):
    M=Model(m,a-1,b-1,m in [4,7])
    check(a>=4 and b>=4 and (t==1 or m==8 and t==2),'parameters')
    check(len(M.p)==m and all(len(row)==m and row[i]=='X' for i,row in enumerate(M.p))
          and all(M.p[i][j]==M.p[j][i] in 'PQ-' for i,j in combinations(range(m),2)),
          'position matrix')
    d=2 if m==8 else 1
    check(M.red(M.all,M.all,M.r)<=M.r+d and not M.blue(M.all,M.all,M.t+1),
          'base layer obstruction')
    if m==4:
        T=M.cand()
        check(len(T)==8,'four masks')
        C=[[1 if not(x[1][0]&y[1][0] or x[1][1]&y[1][1]) else 2 for y in T] for x in T]
    elif m==7:
        T,C=json.loads((ROOT/'seven.json').read_text())
        check(len(T)==14,'seven masks')
    elif m==8:
        T=[((x,x),(0,0),(255^x,255^x)) for x in (95,207,189,118,252)]
        C=[[0,2,2,2,0],[2,0,2,0,2],[2,2,0,0,2],[2,0,0,0,2],[0,2,2,2,0]]
    elif m==16:
        T=[((15,15),(0,0),(65520,65520))]
        C=[[0]]
    else:
        raise ValueError('bad pattern')
    check(all(len(z)==3 and all(len(pair)==2 and min(pair)>=0 and max(pair)<=M.all for pair in z)
              and all(sum((pair[s]>>i)&1 for pair in z)==1 for i in range(m) for s in range(2))
              for z in T),'uncolored cell or collision')
    check(len(C)==len(T) and all(len(row)==len(T) for row in C) and
          all(C[i][j]==C[j][i] in range(3) for i,j in combinations(range(len(T)),2)),
          'asymmetry')
    check(M.test(T,C),'bad extension')
    if m==8:
        for size in (3,4):
            for group in combinations(range(len(T)),size):
                if all(C[i][j]==2 for i,j in combinations(group,2)):
                    common=255
                    for i in group:common &= T[i][2][0]
                    check(size==3 and common==0,'blue group support')
    if m in (8,16):
        check(all(z[1]==(0,0) and all(x==y for x,y in z) for z in T)
              and all(C[i][j]!=1 for i,j in combinations(range(len(T)),2)),'green twins')
    if t>1:
        # Blue cap 3t total. A single group sees old cap 2t, a pair
        # of blue-linked groups shares at most one layer. Three share none.
        check(cover(255,3) and all(cover(z[2][0],2) for z in T),'no blue label cover')
        check(all(C[i][j]!=2 or (T[i][2][0]&T[j][2][0]).bit_count()<=1
                  for i,j in combinations(range(len(T)),2)),'common blue layer')
    reps=b-1 if m in (8,16) else 1
    extra=[(i,u,v) for i in range(len(T)) for u in range(t) for v in range(reps)]
    return M,T,C,extra,(a+d,b,M.t*t+1)

def extend(B,m,a,b,t=1):
    M,T,C,extra,limits=design(m,a,b,t)
    N=len(B)
    core=m*N
    L=core+len(extra)
    new=[]
    for i,u,v in extra:
        row=bytearray()
        for j in range(m):
            pair=bytes(next(c for c in range(3) if T[i][c][s]>>j&1) for s in [0,1])
            row.extend((pair*((N+1)//2))[:N])
        row.extend(C[i][k] if i!=k else (2 if w!=u else 1) for k,w,z in extra)
        row[core+len(new)]=0
        new.append(row)
    G=[]
    for i in range(m):
        for x,source in enumerate(B):
            row=bytearray()
            for j in range(m):
                letter=M.p[i][j]
                row.extend(source if letter in 'XQ' else bytes([2])*N)
                row[j*N+x]=0 if letter in 'XP' else 2
            row.extend(r[i*N+x] for r in new)
            G.append(row)
    G+=new
    check(len(G)==L and all(len(row)==L for row in G),'dimension')
    # Normalize colors to increasing forbidden sizes.
    perm=sorted(range(3),key=lambda c:limits[c])
    tr=bytes.maketrans(bytes(range(3)),bytes(perm.index(c) for c in range(3)))
    for i,r in enumerate(G):
        G[i]=r.translate(tr)
        G[i][i]=0
    return G

@cache
def seed714():
    return seed_proof(SEED)[0]

@cache
def signed(k):
    return extend(two(k,k),4,k,k)

def source(a,b,t):
    if t==1:return two(a,b)
    # Recolor sorted (blue, green, red) to (red, green, blue).
    check((a,b,t) in [(7,7,2),(8,7,2)],'bad three-color input')
    S=seed714() if a==7 else signed(7)
    tr=bytes.maketrans(bytes([0,1,2]),bytes([2,1,0]))
    return [r.translate(tr) for r in S]

def result(m,a,b,t):
    M,T,C,extra,limits=design(m,a,b,t)
    return tuple(sorted(limits)), m*len(source(a,b,t))+len(extra)+1
