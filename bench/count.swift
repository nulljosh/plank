var seen: [Int: Int] = [:]
var x = 1
for _ in 0..<2_000_000 {
  x = (x * 48271) % 2147483647
  let k = x % 50000
  seen[k] = (seen[k] ?? 0) + 1
}
print(seen.count, seen[7]!)
