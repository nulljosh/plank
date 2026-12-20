parts = []
x = 1
for _ in range(400000):
    x = x * 48271 % 2147483647
    parts.append(f"w{x % 5000}")
text = " ".join(parts)
seen = {}
for w in text.split(" "):
    word = w.upper()
    seen[word] = seen.get(word, 0) + 1
print(len(text), len(seen), seen["W7"])
