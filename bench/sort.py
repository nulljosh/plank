from dataclasses import dataclass
from functools import cmp_to_key


@dataclass
class Person:
    number: int
    age: int


people = []
x = 1
for i in range(300000):
    x = x * 48271 % 2147483647
    people.append(Person(i, x % 100))
people.sort(key=cmp_to_key(lambda a, b: a.age - b.age or b.number - a.number))
print(people[0].number, people[150000].number, people[-1].number)
