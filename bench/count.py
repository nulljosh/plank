seen = {}
x = 1
for _ in range(2000000):
    x = (x * 48271) % 2147483647
    k = x % 50000
    seen[k] = seen.get(k, 0) + 1
print(len(seen), seen[7])
