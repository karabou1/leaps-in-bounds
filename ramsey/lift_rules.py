"""Matrix operations used only for the indicated cases of the batch."""
from copy_checks import mark, check, pattern_proof, check_apex, patterns, apex_pair
from itertools import combinations
from pathlib import Path
from hashlib import sha256
import lzma
SEED=Path(__file__).resolve().parent/'ingredients/714.txt.xz'
BASELINE=Path(__file__).resolve().parent/'baseline'

def seed_proof(path):
    data=lzma.open(path,'rb').read().strip()
    n,h=714,707
    check(len(data)==n*(n-1)//2 and set(data)==set(b'012'), 'malformed seed')
    G=[bytearray(n) for _ in range(n)]
    A=[[0]*n for _ in range(3)]
    for col,(i,j) in zip(data,combinations(range(n),2)):
        c=col-48
        G[i][j]=G[j][i]=c
        A[c][i] |= 1<<j
        A[c][j] |= 1<<i
    # For cliques wholly inside the first 707 vertices it suffices to anchor
    # at 0. For those with any of the last seven vertices, anchor at one of
    # those seven. Both symmetry checks are made from the actual input.
    check(all(G[i][j]==G[(i+1)%h][(j+1)%h] for i,j in combinations(range(h),2)), 'seed shift')
    mult = [169*i%h if i<h else i for i in range(n)]
    check(sorted(mult)==list(range(n)) and
          all(G[i][j]==G[mult[i]][mult[j]] for i,j in combinations(range(n),2)), 'seed multiplier')
    for c,limit in enumerate([3,7,7]):
        adj=A[c]
        def clique(S,k):
            if k==1:
                return S!=0
            while S.bit_count()>=k:
                b=S&-S
                S ^= b
                if clique(S & adj[b.bit_length()-1], k-1):
                    return True
            return False
        for x in [0,*range(h,n)]:
            candidates = adj[x] & ((1<<h)-1) if x==0 else adj[x]
            remaining = candidates
            # Use one representative for the second vertex from each orbit
            # of the checked multiplier fixing this anchor.
            while remaining:
                y=(remaining&-remaining).bit_length()-1
                check(not clique(candidates & adj[y],limit-2),f'forbidden seed clique, color {c}')
                z=y
                while remaining & (1<<z):
                    remaining ^= 1<<z
                    z=mult[z]
    return G,sha256(data).hexdigest()



def big_seed(k):
    check(k==8,'only the 940-vertex seed is used')
    data=next(x.split('\t')[-1] for x in (BASELINE/'seeds.tsv').read_text().splitlines() if x.startswith('3,8,8\t940\t'))
    n=len(data)+1
    check(set(data)==set('012') and n=={8:940,9:1843}[k] and data==data[::-1], 'noncyclic')
    for c,target in enumerate((3,k,k)):
        mask=sum(1<<(i+1) for i,d in enumerate(data) if int(d)==c)
        # Rotate a proposed clique so its smallest cyclic gap f goes from
        # 0 to f. Each following gap, including the closing one, is >= f.
        def rec(v,left):
            if left==1:
                return bool(v)
            while v.bit_count()>=left:
                bit=v&-v
                x=bit.bit_length()-1
                v-=bit
                if rec(v & (jump<<x),left-1):
                    return True
            return False
        for f in range(1,n//target+1):
            if mask>>f & 1:
                jump=mask & ~((1<<f)-1)
                candidates=(mask & ((1<<(n-f+1))-1)) & (jump<<f)
                check(not rec(candidates,target-2), f'forbidden clique for order {n}, color {c}')
        print(f'  checked seed order {n}, color {c}, forbidden size {target}',flush=True)
    return data


def cyclic_matrix(data):
    base=bytearray([0])+bytearray(map(int,data))
    return [base[-i:]+base[:-i] for i in range(len(base))]


def join(G,H,perm):
    """Append H using old colors perm[0:2]. Use perm[2] on all cross edges."""
    both=bytes([perm[2]])
    a,b=len(G),len(H)
    for row in G:
        row.extend(both*b)
    for x,row in enumerate(H):
        out=bytearray(both*a)
        out.extend(perm[c] for c in row)
        out[a+x]=0
        G.append(out)
    return G

def expand(G,n,r,b):
    """Make n layers. Same-base edges: P red, else blue.
    Distinct-base edges: Q preserves the old color, P or N gives blue."""
    v=len(G)
    result=[]
    for i in range(n):
        for x,row in enumerate(G):
            out=bytearray(n*v)
            for j in range(n):
                m=mark(n,i,j)
                out[j*v:(j+1)*v] = row if m=='Q' else bytes([b])*v
                out[j*v+x] = r if m=='P' else b
            out[i*v+x]=0
            result.append(out)
    return result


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

def append_apex(G,t,A=1,B=2,C=0):
    """Append to a double lift in place. Index ((4*i+j)*size+x)."""
    check(sorted([A,B,C])==[0,1,2] and len(G)%16==0, 'bad indices')
    check_apex(t)
    code={'A':A,'B':B,'C':C}
    words=[w for w in patterns() for _ in range(t)]
    size=len(G)//16
    for layer in range(16):
        suffix=bytes(code[w[layer]] for w in words)
        for x in range(size):
            G[size*layer+x].extend(suffix)
    for i,w in enumerate(words):
        out=bytearray(b''.join(bytes([code[c]])*size for c in w))
        out.extend(code[apex_pair(w,v)] if i!=j else 0 for j,v in enumerate(words))
        G.append(out)
    return G


def enhanced_neighborhood(G,x,t,A=1,B=2,C=0):
    """Input G is a 16-layer lift WITHOUT apexes, ordered as expand(expand(...)).
    Center at layer (0,0) over x. The returned caps are 4t-1, a+1, b+1.
    """
    check_apex(t)
    check(len(G)%16==0 and sorted([A,B,C])==[0,1,2],'wrong lifted matrix')
    N=len(G)//16
    check(0<=x<N,'center must be in layer (0,0)')
    # Both of these copies belong to the C-neighborhood.
    left,right=4*N+x,12*N+x
    keep=[j for j,c in enumerate(G[x]) if x!=j and c==C]
    check(left in keep and right in keep,'special copies missing')
    H=[bytearray(G[i][j] for j in keep) for i in keep]
    words=patterns()
    types=[i for i in range(16) for _ in range(t-int(i//4>=2 and i%2==0))]
    check(len(types)==16*t-4,'wrong neighborhood apex count')
    code={'A':A,'B':B,'C':C}
    def to_old(i,j):
        if i//4==1 and i%2 and j in (left,right):
            j=right if j==left else left
        return code[words[i][j//N]]
    for row,j in zip(H,keep):
        row.extend(to_old(i,j) for i in types)
    for p,i in enumerate(types):
        out=bytearray(to_old(i,j) for j in keep)
        out.extend(code[apex_pair(words[i],words[m])] if p!=q else 0
                   for q,m in enumerate(types))
        H.append(out)
    return H
