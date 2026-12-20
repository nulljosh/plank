def inside(cr, ci)
  r = i = 0.0
  200.times do
    r, i = r * r - i * i + cr, 2.0 * r * i + ci
    return false if r * r + i * i > 4.0
  end
  true
end

n = 0
700.times do |y|
  700.times do |x|
    n += 1 if inside(x / 700.0 * 3.0 - 2.0, y / 700.0 * 3.0 - 1.5)
  end
end
puts n
