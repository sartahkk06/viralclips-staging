from fractions import Fraction as Fr
from itertools import product
from datetime import datetime, timedelta
# trick: percent up/down
def ud(x,p,first_up=True):
    a = x*(1+Fr(p,100)) if first_up else x*(1-Fr(p,100))
    b = a*(1-Fr(p,100)) if first_up else a*(1+Fr(p,100))
    return a,b
assert ud(1000,10)==(1100,990); assert 1100*Fr(10,100)==110
assert ud(500,20)==(600,480); assert Fr(500-480,500)==Fr(4,100) and Fr(20*20,100)==4
assert ud(1000,10,False)==(900,990); assert Fr(10*10,100)==1
assert ud(100,50)[1]==75 and Fr(50*50,100)==25
# trick: km/h -> m/s
for k,m in [(72,20),(54,15),(108,30),(36,10)]:
    assert Fr(k*1000,3600)==m and k/18*5==m and k%18==0
assert Fr(1000,3600)==Fr(5,18); assert 25/5*18==90 and Fr(90*1000,3600)==25
# joke
assert 3*10==30
# socks: smallest n guaranteeing a pair, 10 black 10 white
def need_pair(counts):
    colors=len(counts)
    for n in range(1,sum(counts)+1):
        # worst case: any draw of n socks w/o pair exists?
        if all(any(c>=2 for c in combo) for combo in product(*[range(min(c,n)+1) for c in counts]) if sum(combo)==n): return n
assert need_pair([10,10])==3 and need_pair([10,10,10])==4
# guarantee one white: worst case 10 black first
assert 10+1==11
# solstice
utc=datetime(2026,12,21,20,50); print("IST", utc+timedelta(hours=5,minutes=30))
print("all OK")
