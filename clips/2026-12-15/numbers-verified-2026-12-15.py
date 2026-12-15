# clip139 sum 1..n (pairing trick)
for n in (100, 10, 50, 9, 20):
    print("1..%d" % n, sum(range(1, n+1)), "pairs:", n//2, "x", n+1, "=", (n//2)*(n+1) if n % 2 == 0 else None, "n(n+1)/2 =", n*(n+1)//2)
assert sum(range(1,101))==5050 and sum(range(1,11))==55 and sum(range(1,51))==1275 and sum(range(1,10))==45 and sum(range(1,21))==210
# clip141 average by guess + differences
def avg(xs, g):
    d=[x-g for x in xs]; return d, sum(d), g+sum(d)/len(xs), sum(xs)/len(xs)
for xs,g in (([72,75,78,71],70), ([46,52,49,57,51],50), ([87,92,78,95],90), ([83,79,88,76,84],80)):
    print(xs, g, avg(xs,g)); assert avg(xs,g)[2]==avg(xs,g)[3]
# clip142 puzzle: divide 30 by half and add 10
print(30/0.5+10, 30/2+10); assert 30/0.5+10==70
# clip140 temperature conversion (Smithsonian: air in nose ~96 F)
print("96 F =", round((96-32)*5/9,1), "C")
