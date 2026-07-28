from math import comb

def calc_combination(n, r):
    return comb(n, r)

# 範例
n = int(input("請輸入Ｃ幾 n："))
r = int(input("請輸入選取幾 r："))
print(f"C({n}, {r}) = {calc_combination(n, r)}")