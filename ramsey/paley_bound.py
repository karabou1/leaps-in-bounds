# Check the 281- and 797-vertex Paley blocks by normalizing a pair.
from math import isqrt
def require(ok,msg):
    if not ok: raise ValueError(msg)

def paley(q,k):
    require(q%4==1 and q%7 and all(q%i for i in range(2,isqrt(q)+1)), 'prime')
    sq={i*i%q for i in range(1,q)}
    require(len(sq)==(q-1)//2 and q-1 in sq,'squares')
    # Normalize the first edge of either color to (0,1). All differences become squares.
    ids=sorted(a for a in sq if (a-1)%q in sq)
    adj=[sum(1<<j for j,y in enumerate(ids) if j>i and (x-y)%q in sq) for i,x in enumerate(ids)]
    def found(mask,r):
        if r==0:return True
        while mask.bit_count()>=r:
            b=mask&-mask
            mask-=b
            if found(mask&adj[b.bit_length()-1],r-1):return True
        return False
    require(not found((1<<len(ids))-1,k-2),'Paley clique')
    return sq
