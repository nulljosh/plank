seen = {}
x = 1
2_000_000.times do
  x = (x * 48271) % 2147483647
  k = x % 50_000
  seen[k] = seen.fetch(k, 0) + 1
end
puts "#{seen.size} #{seen[7]}"
