from itertools import combinations, product
from functools import lru_cache
from patterns import *

def elements(z):
    while z:
        v=z&-z; yield v.bit_length()-1; z-=v

class Model:
    def __init__(self,m,cap,green,sign):
        self.m=m; self.p=p=patterns[m]; self.r=cap; self.g=green; self.t=limits[m]; self.s=sign
        self.Q=[sum(1<<j for j in range(m) if p[i][j] in 'XQ') for i in range(m)]
        self.all=(1<<m)-1
        self.redD=[]
        for n in range(2,m+1):
            old=len(self.redD)
            for g in combinations(range(m),n):
                if all(p[i][j]=='P' for i,j in combinations(g,2)):
                    k=self.all
                    for i in g:k&=self.Q[i]
                    self.redD.append((sum(1<<i for i in g),k,n))
            if old==len(self.redD):break
    @lru_cache(None)
    def red(self,A,B,h):
        if h<=0 or not(A|B):return 0
        r=h
        for mask,q,count in self.redD:
            if (A&mask)==mask or (B&mask)==mask:
                r=max(r,count+self.red(A&q,B&q,h-1))
        return r
    @lru_cache(None)
    def green(self,A,B):
        if not(A|B):return 0
        if self.s and (not any(self.Q[i]&B for i in elements(A))):return self.g-1
        return self.g
    @lru_cache(None)
    def blue(self,A,B,h):
        for group in combinations(elements(A|B),h):
            if not okBlue(group,self.p):continue
            v=sum(1<<i for i in group)
            right=v&B&~A
            while right:
                s=right
                for i in elements(right):
                    right|=self.Q[i]&v
                if right==s:break
            if not right&(v&A&~B):return True
        return False
    @lru_cache(None)
    def compatible(self,A,B,c,j):
        if c==0:return self.red(A,B,self.r)<=self.r+(2 if self.m==8 else 1)-j
        if c==1:return self.green(A,B)<=self.g-j
        return not self.blue(A,B,self.t+1-j)
    def types(self):
        # For each point, each of the two groups in each position is red, green, or blue
        good=[]
        for b in range(1<<self.m):
            if self.blue(b,b,self.t):continue
            a=self.all^b
            if self.compatible(a,a,0,1):good.append(((a,a),(0,0),(b,b)))
        return good
    def cand(self):
        # visit nonempty sets first
        states=[((0,0),(0,0),(0,0))]
        for i in range(self.m):
            nstates=[]
            for old in states:
                for x,y in product(range(3),repeat=2):
                    if not self.s and x!=y:continue
                    v=tuple((a|((c==x)<<i),b|((c==y)<<i)) for c,(a,b) in enumerate(old))
                    if all(self.compatible(a,b,c,1) for c,(a,b) in enumerate(v)):nstates.append(v)
            states=nstates
        return states
    def test(self,T,C):
        for c in range(3):
            def grow(U,A,B,j):
                while U:
                    h=U&-U;U-=h; i=h.bit_length()-1
                    a,b=T[i][c]; x,y=A&a,B&b
                    if not self.compatible(x,y,c,j+1):return False
                    if not grow(U&sum(1<<z for z in elements(U) if C[z][i]==c),x,y,j+1):return False
                return True
            if not grow((1<<len(T))-1,self.all,self.all,0):return False
        return True

