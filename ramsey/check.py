"""Run the published structural checks. Python 3.10+, standard library.
Usage: python -B check.py [3-9-9 ...]
Without arguments every claim is checked. No external data or network.
"""
from pathlib import Path
from hashlib import sha256
from functools import cache
import lzma, sys
from copy_checks import check, pattern_proof, check_apex
import bonus as B
import lift_rules as L
import large, check_seed, check_distance, paley_bound

ROOT = Path(__file__).resolve().parent
W = ROOT / 'witnesses'
# Keys are sorted forbidden clique orders. Values are lower bounds.
BOUNDS = {
    '3-9-9':1975, '4-7-8':1443, '4-7-9':1663, '3-9-10':2265,
    '6-6-10':2918,'6-7-8':3271,'4-9-10':3963,'7-7-9':5773,
    '7-7-10':6653,'6-9-10':9033,
    '5-7-7':1827,'6-7-7':2418,'7-7-7':3232,'5-9-9':5067,'6-9-9':6738,
    '5-7-9':3297,'5-8-8':3297,'6-8-8':3578,'7-8-8':5769,'7-9-10':13819,
    '5-10-10':9057,'6-10-10':9854,'7-10-10':15849,
    '8-8-8':6867,'8-8-9':11457,'8-8-10':11738,'8-9-9':13217,
    '9-9-9':15073,'8-10-10':18927,'9-10-10':31617,'10-10-10':32414,
}
EXT = {
 '3-9-10':(4,9,9,1), '4-7-8':(7,7,7,1), '4-9-10':(7,9,9,1),
 '4-7-9':(8,7,7,1), '6-6-10':(16,9,6,1), '6-7-8':(16,7,7,1),
 '6-9-10':(16,9,9,1), '7-7-9':(8,7,7,2), '7-7-10':(8,8,7,2)
}
DIST={'5-7-7','5-9-9','6-7-7','6-9-9','7-7-7'}
COPIES={'5-7-9','5-8-8','6-8-8','7-8-8','7-9-10'}
BIG={'8-10-10':'81010','9-10-10':'91010','10-10-10':'101010'}
# Base order, layer counts, extension, optional join block.
LIFTS={
    '5-10-10':(2264,(4,),'',0), '6-10-10':(2264,(4,),'',797),
    '7-10-10':(2264,(7,),'',0),
    '8-8-8':(714,(4,4),'neighborhood',0),
    '8-8-9':(714,(4,4),'apex',0), '8-8-10':(714,(4,4),'apex',281),
    '8-9-9':(824,(4,4),'apex',0), '9-9-9':(940,(4,4),'apex',0)
}

def path(k):
    return W / f'three-color-ramsey-{k}-lower-{BOUNDS[k]}.txt.xz'

def match_rows(p,n,rows):
    """Compare the whole decoded upper triangle, including row lengths and final LF."""
    h=sha256()
    count=0
    with lzma.open(p,'rb') as inp:
        for i,row in enumerate(rows):
            check(i<n and len(row)==n-i-1,'bad generated row length')
            check(not row.translate(None,b'012'),'invalid color')
            check(inp.read(len(row))==row, f'unexpected edge color in row {i}')
            h.update(row)
            count+=1
        check(count==n and inp.read(2)==b'\n','wrong number of rows or bad suffix')
    return h.hexdigest()

def upper(matrix,order=(0,1,2)):
    # order gives the former colors in the required output order.
    check(sorted(order)==[0,1,2],'bad permutation')
    table=bytes.maketrans(bytes(range(3)),bytes(48+order.index(j) for j in range(3)))
    n=len(matrix)
    for i,row in enumerate(matrix):
        check(len(row)==n,'nonsquare matrix')
        yield bytes(row[i+1:]).translate(table)

@cache
def seed(n):
    if n==714:
        g=B.seed714()
        check(len(g)==714,'base size')
        return g,(3,7,7)
    if n==940:
        return L.cyclic_matrix(L.big_seed(8)),(3,8,8)
    check(n in (824,2264),'unknown base')
    a=7 if n==824 else 9
    g=B.signed(a)
    check(len(g)==n,'signed base size')
    p=ROOT/'ingredients/824.txt.xz' if a==7 else path('3-9-10')
    match_rows(p,n,upper(g))
    return g,(3,a,a+1)

def extension(key,triple,n):
    m,a,b,t=EXT[key]
    if t==2:
        g,old=seed(714 if a==7 else 824)
        check(old==(t+1,b,a),'wrong 3-color seed')
        source=[row.translate(bytes.maketrans(b'\0\1\2',b'\2\1\0')) for row in g]
    else:
        source=B.two(a,b)
    _,_,_,extra,limits=B.design(m,a,b,t)
    check(tuple(sorted(limits))==triple and len(source)*m+len(extra)==n,'extension parameters')
    return upper(B.extend(source,m,a,b,t))

def lift(key,triple,n):
    size,steps,kind,join=LIFTS[key]
    matrix,params=seed(size)
    caps=[u-1 for u in params]
    for red,m in enumerate(steps,1):
        caps[red],factor,_=pattern_proof(m,caps[red])
        caps[0]*=factor
        matrix=L.expand(matrix,m,red,0)
    if kind:
        check(steps==(4,4) and params[0]==3 and min(params[1:])>=4,'apex hypotheses')
        check(check_apex(2)==32,'apex count')
        if kind=='neighborhood':
            check(size==714 and seed(size)[0][0][1:].count(0)==204,'center degree')
            caps[0]-=1
            matrix=L.enhanced_neighborhood(matrix,0,2)
            check(len(matrix)==9*204+7*714+32,'neighborhood count')
        else:
            check(kind=='apex','bad variant')
            matrix=L.append_apex(matrix,2)
    if join:
        i,j=sorted((1,2),key=caps.__getitem__)
        threshold={281:8,797:10}[join]
        check(caps[i]+1==caps[j]+1==threshold,'Paley block parameters')
        sq=paley_bound.paley(join,threshold)
        H=[bytearray(int(x!=y and (y-x)%join not in sq) for y in range(join)) for x in range(join)]
        matrix=L.join(matrix,H,(i,j,0))
        caps[0]+=1
    order=tuple(sorted(range(3),key=caps.__getitem__))
    check(len(matrix)==n and tuple(caps[i]+1 for i in order)==triple,'bad final parameters')
    return upper(matrix,order)

def verify(k,p):
    bound=BOUNDS[k]
    triple=tuple(map(int,k.split('-')))
    n=bound-1
    if k=='3-9-9':
        check(triple==(3,9,9) and n==1974,'seed parameters')
        return sha256(check_seed.verify(p.read_bytes(),281)).hexdigest()
    if k in DIST:
        label,_,h=check_distance.verify(p,k+'-'+str(bound))
        check(label==k+'-'+str(bound),'distance mismatch')
        return h
    if k in EXT:return match_rows(p,n,extension(k,triple,n))
    if k in LIFTS:return match_rows(p,n,lift(k,triple,n))
    if k in BIG:
        idx=BIG[k]
        check(large.TARGETS[idx]==(*triple,n),'large target')
        return match_rows(p,n,large.build(idx))
    if k in COPIES:
        import check_copies
        base=path('3-9-9') if k=='7-9-10' else ROOT/'ingredients/824.txt.xz'
        check(check_copies.CASES[k][-1]==n,'copy size')
        return check_copies.verify(k,base,p)
    raise ValueError(k)

def main(keys):
    check(len(BOUNDS)==31 and set(BOUNDS)==set(EXT)|DIST|set(LIFTS)|set(BIG)|COPIES|{'3-9-9'},'batch definition')
    for k in keys:
        check(k in BOUNDS,'unknown triple '+k)
        p=path(k)
        h=verify(k,p)
        check(isinstance(h,str) and len(h)==64,'invalid digest')
        print('PASS', k, BOUNDS[k], 'vertices', BOUNDS[k]-1, 'xz',sha256(p.read_bytes()).hexdigest(),'digits',h,flush=True)
    print('Completed',len(keys),'structural checks.')
if __name__=='__main__':
    main(sys.argv[1:] or list(BOUNDS))
