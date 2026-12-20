def inside(cr, ci):
    r = i = 0.0
    for _ in range(200):
        r, i = r * r - i * i + cr, 2.0 * r * i + ci
        if r * r + i * i > 4.0:
            return False
    return True


n = 0
for y in range(700):
    for x in range(700):
        if inside(x / 700.0 * 3.0 - 2.0, y / 700.0 * 3.0 - 1.5):
            n += 1
print(n)
