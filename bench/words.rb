parts = []
x = 1
400_000.times do
  x = x * 48271 % 2147483647
  parts << "w#{x % 5000}"
end
text = parts.join(" ")
seen = {}
text.split(" ").each do |w|
  word = w.upcase
  seen[word] = seen.fetch(word, 0) + 1
end
puts "#{text.size} #{seen.size} #{seen["W7"]}"
