# clip134 last digit of powers
for b in (2,3,7): print(b, [pow(b,k,10) for k in range(1,9)])
print("2^10", 2**10, "last", 2**10%10, "10%4=",10%4)
print("3^20 last", pow(3,20,10), "20%4=",20%4, "3^4=",3**4)
print("7^50 last", pow(7,50,10), "50%4=",50%4)
print("2^100 last", pow(2,100,10), "100%4=",100%4)
# clip136 rule of 72
for r in (6,8,9,12,24,36):
    n=72/r; print(r, n, round((1+r/100)**n,3))
print("1L at 8% for 9 yrs", round(100000*1.08**9))
# 1 foot
print("3 ft in m", 3*0.3048)
# clip137 train
print((200+300)/10, 200/10*0+300/10, 100/10)
print("72 km/h ->", 72*5/18)
