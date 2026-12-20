Person = Struct.new(:number, :age)
people = []
x = 1
300_000.times do |i|
  x = x * 48271 % 2147483647
  people << Person.new(i, x % 100)
end
people.sort! { |a, b| a.age == b.age ? b.number <=> a.number : a.age <=> b.age }
puts "#{people[0].number} #{people[150_000].number} #{people[-1].number}"
