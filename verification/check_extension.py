from math import log,ceil
from itertools import product

def verify(s):
    wires=list(range(s))
    visits=[[0]*s for _ in range(s)]
    for step in range(2*s):
        for i in range(step%2,s-1,2):
            wires[i],wires[i+1]=wires[i+1],wires[i]
        for site,wire in enumerate(wires):
            visits[wire][site]+=1
    assert wires==list(range(s))
    assert all(v==2 for row in visits for v in row)
    if s<=7:
        for marked in product([0,1],repeat=s):
            for row in visits:
                assert sum(v*c for v,c in zip(row,marked))==2*sum(marked)
for s in range(1,101):
    verify(s)
print("All returning sweeps through length 100 pass, including all masks through length 7.")
for d in range(1,5):
    for h in [1,3,7,13]:
        for b in range(h,300):
            J=b//h
            sizes=[b//J+int(i<b%J) for i in range(J)]
            assert sum(sizes)==b and min(sizes)>=h and max(sizes)<=2*h
            for e in range(J+1):
                assert sum(sizes[:e])*J<=2*e*b
    # Integer support check for independent checkpoint omissions.
    b=2*(20**d)
    required=b//(10**d)
    uncovered=b//(2*(20**d))
    assert required-(2**d)*uncovered==required//2
print("Balanced segment sizes and the half-weight bound pass in dimensions 1 through 4.")
