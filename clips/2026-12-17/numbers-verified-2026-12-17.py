from fractions import Fraction
from decimal import Decimal, getcontext
# clip149: cross multiplication of two 2-digit numbers  ab x cd = a*c | a*d+b*c | b*d (with carries)
def cross(x, y):
    a, b = divmod(x, 10); c, d = divmod(y, 10)
    return a*c, a*d + b*c, b*d
for x, y, exp_parts, exp in [(21, 13, (2, 7, 3), 273), (32, 21, (6, 7, 2), 672), (23, 41, (8, 14, 3), 943), (34, 12, (3, 10, 8), 408)]:
    p = cross(x, y); assert p == exp_parts, (x, y, p)
    assert p[0]*100 + p[1]*10 + p[2] == x*y == exp, (x, y)
    print(f"{x} x {y}: parts {p} -> {x*y}")
# clip151: sevenths cycle 142857; n/7 starts at the n-th smallest digit (1,2,4,5,7,8)
getcontext().prec = 20
cyc = "142857"; order = sorted(cyc)
assert order == list("124578")
for n in range(1, 7):
    s = str(Decimal(n) / Decimal(7))[2:8]
    start = cyc.index(order[n-1]); rot = cyc[start:] + cyc[:start]
    assert s == rot, (n, s, rot); print(f"{n}/7 = 0.{s}... starts with {order[n-1]}")
assert str(Decimal(10)/Decimal(7))[:8] == "1.428571"; print("10/7 = 1.428571... (= 1 + 3/7)")
# clip150: look-and-say
def las(s):
    out, i = "", 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]: j += 1
        out += str(j - i) + s[i]; i = j
    return out
seq = ["1"]
for _ in range(5): seq.append(las(seq[-1]))
assert seq == ["1", "11", "21", "1211", "111221", "312211"]; print("look-and-say:", seq)
# months with 28 days: all 12 (Feb has 28 or 29; every other month has 30 or 31, which includes a 28th day)
import calendar
assert all(calendar.monthrange(2027, m)[1] >= 28 for m in range(1, 13)); print("all 12 months have a 28th day")
print("ALL OK")
