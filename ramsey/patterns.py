"""Position codes. Eight- and sixteen-position patterns from C.J. Beisel,
Which n-copy constructions are possible? (2026), Appendix, p.5.
P = different base vertices become blue, same vertex red.
Q = different base vertices inherit color, same vertex blue.
- = blue regardless. X = within the same layer, i.e. inherit.
"""
from itertools import combinations,product

def ring(m,P,N=()):
    return [''.join('X' if i==j else 'P' if (i-j)%m in P else '-' if (i-j)%m in N else 'Q' for j in range(m)) for i in range(m)]

patterns = {4:ring(4,[2]), 7:ring(7,[3,4]),12:ring(12,[4,6,8],[3,9]),8:["XQQQQPPP","QXQQPQQP","QQXP-QQQ","QQPXQQ-Q","QP-QXQQP","PQQQQXPQ","PQQ-QPXQ","PPQQPQQX"],16:["XQQQQP-QQQ-PPQ-P","QXQQQQP-PQQ-PPQ-","QQXQ-QQP-PQQ-PPQ","QQQXP-QQQ-PQQ-PP","QQ-PX-Q-PPQPQPQQ","PQQ--X-QPPPQQQPQ","-PQQQ-X-QPPPQQQP","Q-PQ-Q-XPQPPPQQQ","QP-QPPQPX-Q-QQPQ","QQP-PPPQ-X-QQQQP","-QQPQPPPQ-X-PQQQ","P-QQPQPP-Q-XQPQQ","PP-QQQQPQQPQX-P-","QPP-PQQQQQQP-X-P","-QPPQPQQPQQQP-X-","P-QPQQPQQPQQ-P-X"]}
limits = {4:2,7:3,8:3,12:4,16:5}

def okBlue(V,p):
    remain=set(V)
    while remain:
        group={remain.pop()}
        while more:={x for x in remain if any(p[x][y]=='Q' for y in group)}:
            remain-=more
            group.update(more)
        if any(p[x][y]=='P' for x,y in combinations(group,2)):return False
    return True
