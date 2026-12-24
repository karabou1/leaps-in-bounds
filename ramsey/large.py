from pathlib import Path
from functools import cache
from itertools import combinations
import argparse,csv,hashlib,lzma
import check_seed, paley_bound
from copy_checks import check,pattern_proof,mark,check_apex,patterns,apex_pair

HERE=Path(__file__).resolve().parent
TARGETS={'7910':(7,9,10,13818),'81010':(8,10,10,18926),
         '91010':(9,10,10,31616),'101010':(10,10,10,32413)}
N=1974
FIN=1967
CENTER=1967
W=patterns()
COLOR={'A':1,'B':2,'C':0}

@cache
def original():
    data=check_seed.verify((HERE/'witnesses/three-color-ramsey-3-9-9-lower-1975.txt.xz').read_bytes(),281)

    G=[bytearray(N) for _ in range(N)]
    for (x,y),digit in zip(combinations(range(N),2),data):
        G[x][y]=G[y][x]=digit-48
    check(all(row.count(0)-1==564 for row in G),'degree')
    check(all(G[x][y]==G[0][(y-x)%FIN] for x in range(FIN) for y in range(FIN)),'cyclic part')
    return G

@cache
def paley797():
    return paley_bound.paley(797,10)

def code(m,p,r,c):
    """c=0,1,2 is the old edge, or c=3 if the original vertex is the same."""
    same=c==3
    if m==7:
        opposed=mark(7,p,r)=='P'
        v=(1 if same else 0) if opposed else (0 if same else c)
        return (0,2,1)[v]  # sorted order (7,9,10)
    i,j=divmod(p,4)
    a,b=divmod(r,4)
    if mark(4,i,a)=='P':
        return 2 if same and j==b else 0
    if mark(4,j,b)=='P':
        return 1 if same else 0
    return 0 if same else c

def types(reduced):
    return [p for p in range(16) for _ in range(2-int(reduced and p//4>=2 and p%2==0))]

def old_edge(w,x,p,reduced):
    if reduced and w//4==1 and w%2 and x==CENTER and p in (4,12):p=16-p
    return COLOR[W[w][p]]

def validate_reduced(G,keep,ts):
    # Refine the full apex condition for the center in layer 0 over x=CENTER.
    check(len(ts)==28 and sum(map(len,keep))==9*564+7*N+4,'neighborhood count')
    check(4 in keep[CENTER] and 12 in keep[CENTER] and 0 not in keep[CENTER],'center')
    check(all(code(16,4,p,3 if x==CENTER else G[CENTER][x])==0
              for x,H in enumerate(keep) for p in H if p//4==1 and (x,p)!=(CENTER,4)),
          'row 1 universal color-0 vertex')
    for w in set(ts):
        for x in (CENTER,1):
            for p,r in combinations(keep[x],2):
                c=code(16,p,r,3)
                check(c==0 or old_edge(w,x,p,True)!=c or old_edge(w,x,r,True)!=c,
                      'repeated original under a modified apex')
        check(all((old_edge(w,CENTER,p,True)==0)==
            ((p//4==w//4) if w//4!=1 or w%2!=1 else ((p//4==1 and p!=4) or p==12))
            for p in keep[CENTER]),'special color-0 support')
    # Every color-0 clique of new vertices contributes at most 7 with its
    # common old neighbors. Count the possible old part row by row.
    def walk(I,chosen):
        if chosen:
            shifts={w//4 for w in chosen}
            changed=[w//4==1 and w%2==1 for w in chosen]
            if len(shifts)>1:
                extra=int(shifts=={1,3} and all(w//4==3 or w%2==1 for w in chosen))
            elif shifts=={0}:extra=3
            elif shifts=={1} and any(changed):extra=3+int(all(changed))
            else:extra=4
            check(len(chosen)+extra<=7,'modified cap')
        while I:
            x=I.pop()
            walk([j for j in I if apex_pair(W[x],W[j])=='C'],chosen+[x])
    walk(list(ts),[])

def build(key):
    G=original()
    q,r,s,n=TARGETS[key]
    m=7 if q==7 else 16
    reduced=q==8
    joined=q==10
    caps=[2,8,8]
    for length,red in ([(7,1)] if m==7 else [(4,1),(4,2)]):
        caps[red],factor,_=pattern_proof(length,caps[red])
        caps[0]*=factor
    if reduced:caps[0]-=1
    if joined:caps[0]+=1
    check(sorted(1+c for c in caps)==[q,r,s],'wrong parameters')
    if m==16:check(check_apex(2)==32,'apex patterns')
    ts=types(reduced) if m==16 else []
    positions=tuple(range(m))
    keep=[positions]*N
    if reduced:
        keep=[tuple(p for p in positions if (x,p)!=(CENTER,0) and code(m,0,p,3 if x==CENTER else G[CENTER][x])==0)
              for x in range(N)]
        validate_reduced(G,keep,ts)
    # All exceptional original vertices first, then originals in cyclic order.
    ordered=list(range(FIN,N))+list(range(FIN))
    count=sum(map(len,keep))
    check(count+len(ts)+797*int(joined)==n,'wrong total')
    if joined:
        sq=paley797()
        for x in range(797):
            yield bytes(49 if d in sq else 50 for d in range(1,797-x))+b'0'*(n-797)
    for idx,w in enumerate(ts):
        yield (bytes(48+COLOR[apex_pair(W[w],W[v])] for v in ts[idx+1:])+
               bytes(48+old_edge(w,x,p,reduced) for x in ordered for p in keep[x]))
    blocks={H:[[bytes(48+code(m,p,a,c) for a in H) for c in range(4)] for p in positions]
            for H in set(keep)}
    # For a fixed lifted layer the finite-to-finite suffix is a trimmed
    # prefix of the corresponding row for x=0. The reduced case uses
    # the actual row because the retained layers depend on the column.
    if not reduced:
        cyclic=[b''.join(blocks[positions][p][G[0][y]] for y in range(1,FIN)) for p in positions]
    for j,x in enumerate(ordered):
        row=G[x]
        H=keep[x]
        for a,p in enumerate(H):
            start=blocks[H][p][3][a+1:]
            if not reduced and x<FIN:
                yield start+cyclic[p][:(FIN-1-x)*m]
            else:
                yield start+b''.join(blocks[keep[y]][p][row[y]] for y in ordered[j+1:])
