from explore import *
def cover(allowed,t):
    p=patterns[8]
    L=[]
    for D in range(1,256):
        if D&~allowed:continue
        if any(p[i][j]=='P' for i,j in combinations(elements(D),2)):continue
        if D.bit_count()>t:return
        L.append((D,sum(1<<j for j in range(8) if any(p[i][j] in 'XQ' for i in elements(D)))))
    H=[{j for j,(E,_) in enumerate(L) if not E & q} for D,q in L]
    sol=[0]*len(L)
    bags=[[x for x in range(1,1<<t) if x.bit_count()==D.bit_count()] for D,q in L]
    def go(I):
        if not I:return sol
        opts={i:[x for x in bags[i] if all(not (sol[j]&x) for j in H[i])] for i in I}
        i=min(I,key=lambda i:(len(opts[i]),-len(H[i])))
        for x in opts[i]:
            sol[i]=x
            if go(I-{i}):return sol
        sol[i]=0
    return go(set(range(len(L))))
if __name__=='__main__':
    for x in (255,95,207,189,118,252):
        print(x,cover(255^x if x!=255 else 255,3 if x==255 else 2))
