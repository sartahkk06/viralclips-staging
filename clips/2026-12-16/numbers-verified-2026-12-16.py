# Every number used in the 16 Dec 2026 clips, checked by calculation.
from fractions import Fraction as Fr
def pct(p,n): return Fr(p,100)*n
# Trick A: 18% = 20% - 2% (2% is a tenth of 20%)
for n in (650,500,1250,850):
    a=pct(20,n); b=a/10; assert pct(2,n)==b; assert a-b==pct(18,n); print(f"18% of {n}: 20%={a} 2%={b} -> {a-b}")
print("1180 minus 18% of 1180 =", float(1180-pct(18,1180)), "| 1180/1.18 =", Fr(1180)/Fr(118,100), "| 1000+18% =", 1000+pct(18,1000))
# Trick B: Fibonacci miles <-> km (1 mi = 1.609344 km, IEC 62720)
MI=1.609344
fib=[1,2,3,5,8,13,21,34,55,89,144]; nxt=dict(zip(fib,fib[1:])); prv={v:k for k,v in nxt.items()}
print("5 mi ->",nxt[5],"km, actual",round(5*MI,2)); print("21 mi ->",nxt[21],"km, actual",round(21*MI,2))
print("55 km ->",prv[55],"mi, actual",round(55/MI,2)); print("13 mi ->",nxt[13],"km actual",round(13*MI,2))
assert 89+8+3==100; print("100 km = 89+8+3 ->",prv[89]+prv[8]+prv[3],"mi, actual",round(100/MI,2))
assert 55+5==60; print("60 mi = 55+5 ->",nxt[55]+nxt[5],"km, actual",round(60*MI,2))
print("golden ratio",(1+5**.5)/2)
# Puzzle: 5 tailors 5 shirts 5 days -> 1 tailor makes 1 shirt in 5 days
rate=Fr(5,5*5) # shirts per tailor-day
print("10 tailors 10 shirts days:", Fr(10)/(10*rate)); print("your turn: 3 cats 3 mice 3 min; cats for 100 mice in 100 min:", Fr(100)/(Fr(3,3*3)*100))
