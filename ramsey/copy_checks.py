"""Subset of the project lift checker, unchanged on all four- and seven-copy inputs."""
from functools import cache
from itertools import combinations

# Jang / Beisel P,Q,N patterns. The masks were found independently.
# The short code for each pattern is indexed by cyclic distance starting
# at 1. For every nonempty P-independent subset, in increasing binary order,
# the corresponding hexadecimal digit supplies a set of cover colors.
PAT = {
    4: ('QP', 2, '11323233'),
    7: ('QQP', 3, '1151357233723672336745373677'),
    12: ('QQNPQP', 4, '115135723373b7f2337ab7f233b377fab7f456767ef677f455767677fef577f456767c7efef577f899ba7cecd7fefdfce7f899dabbfa77fcdefcd7fefdfabef7f89979bdfabbfc77fcdefcddf7fdfdfa7bfef7ff'),
}
def check(ok, message):
    if not ok:
        raise ValueError(message)

def bits(s):
    while s:
        v = s & -s
        yield v.bit_length() - 1
        s ^= v

def mark(n,i,j):
    return 'Q' if i==j else PAT[n][0][min((i-j)%n,(j-i)%n)-1]

def pattern_proof(n,redcap):
    """Exact red DP and blue label-cover checks, without testing the output."""
    code,t,masks = PAT[n]
    check(len(code)==n//2 and set(code) <= set('PQN'), 'invalid distances')
    P = [sum(1<<j for j in range(n) if mark(n,i,j)=='P') for i in range(n)]
    Q = [sum(1<<j for j in range(n) if mark(n,i,j)=='Q') for i in range(n)]
    red,blue = [], []
    for D in range(1,1<<n):
        if all((P[i] | 1<<i) & D == D for i in bits(D)):
            common = (1<<n)-1
            for i in bits(D):
                common &= Q[i]
            red.append((D,common))
        if all(P[i] & D == 0 for i in bits(D)):
            neighbors = 0
            for i in bits(D):
                neighbors |= Q[i]
            blue.append((D,neighbors))
    @cache
    def best(left,allowed):
        if not left or not allowed:
            return 0
        return max(D.bit_count()+best(left-1,allowed & common)
                   for D,common in red if D & allowed == D)
    actual = best(redcap,(1<<n)-1)
    check(actual <= redcap+1, 'red excess too high')
    check(len(masks)==len(blue), 'blue cover length')
    masks = [int(c,16) for c in masks]
    for i,(D,neighbors) in enumerate(blue):
        check(masks[i] < 1<<t and masks[i].bit_count()==D.bit_count(), 'blue mask weight')
        for j,(F,_) in enumerate(blue[:i]):
            if not (F & neighbors):
                check(not (masks[i]&masks[j]), 'illegal blue cover overlap')
    return actual,t,len(blue)

TEMPLATE = ('CCCC', 'BBAA', 'BBBB', 'AABB')

def patterns():
    return [''.join(TEMPLATE[(i-u)%4][(j-v)%4] for i in range(4) for j in range(4))
            for u in range(4) for v in range(4)]

def apex_pair(left,right):
    return 'A' if all(x!='A' or y!='A' for x,y in zip(left,right)) else 'C'

def check_apex(t):
    """Verify a finite template proof for arbitrary t. The base must have
    caps C=t, A>=3, B>=3. The returned number is the vertex bonus."""
    check(type(t) is int and t>0,'invalid cap')
    words=patterns()
    check(len(set(words))==16, 'translations')
    check(all(sum(w[i]=='C' for w in words)==4 for i in range(16)), 'apex degree')
    for w in words:
        check(set(w)==set('ABC') and w.count('A')==4,'bad support')
        # A clique among A positions cannot use the same original vertex twice.
        # B clique among B positions cannot use the same original vertex twice.
        for p,q in combinations(range(16),2):
            i,j=divmod(p,4)
            u,v=divmod(q,4)
            # Interaction between layers for the same base vertex.
            if (i-u)%4==2:
                c='B' if j==v else 'C'
            else:
                c='A' if (j-v)%4==2 else 'C'
            check(w[p]!=w[q] or w[p]!=c or c=='C','red duplication')
        check(len({i//4 for i,c in enumerate(w) if c=='C'})==1,'blue row')
    for u,w in enumerate(words):
        check(apex_pair(w,w)=='C','twin color')
        for v,z in enumerate(words):
            if apex_pair(w,z)=='C':
                check((u//4-v//4)%2==0 and (u//4!=v//4 or (u-v)%4!=2),
                      'blue pair scope')
    # Consequently at most 2t blue apexes per row and at most two rows,
    # with no common blue layer when both rows occur. A-only uses <=4
    # pairwise disjoint supports. There are no B-only apex edges.
    return 16*t
