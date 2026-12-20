final class Person {
  let number: Int
  let age: Int
  init(_ number: Int, _ age: Int) { self.number = number; self.age = age }
}

var people: [Person] = []
var x = 1
for i in 0..<300_000 {
  x = x * 48271 % 2147483647
  people.append(Person(i, x % 100))
}
people.sort { a, b in a.age < b.age || (a.age == b.age && a.number > b.number) }
print(people[0].number, people[150_000].number, people[people.count - 1].number)
