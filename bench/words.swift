var parts: [String] = []
var x = 1
for _ in 0..<400_000 {
  x = x * 48271 % 2147483647
  parts.append("w\(x % 5000)")
}
let text = parts.joined(separator: " ")
var seen: [String: Int] = [:]
for w in text.split(separator: " ") {
  let word = w.uppercased()
  seen[word] = (seen[word] ?? 0) + 1
}
print(text.count, seen.count, seen["W7"]!)
