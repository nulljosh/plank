func inside(_ cr: Double, _ ci: Double) -> Bool {
  var r = 0.0, i = 0.0
  for _ in 0..<200 {
    (r, i) = (r * r - i * i + cr, 2.0 * r * i + ci)
    if r * r + i * i > 4.0 { return false }
  }
  return true
}

var n = 0
for y in 0..<700 {
  for x in 0..<700 {
    if inside(Double(x) / 700.0 * 3.0 - 2.0, Double(y) / 700.0 * 3.0 - 1.5) { n += 1 }
  }
}
print(n)
