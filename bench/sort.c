#include <stdio.h>
#include <stdlib.h>

typedef struct { long long number, age; } Person;

static int before(const void *x, const void *y) {
  const Person *a = *(Person *const *)x, *b = *(Person *const *)y;
  if (a->age != b->age) return a->age < b->age ? -1 : 1;
  return a->number > b->number ? -1 : a->number < b->number;
}

int main(void) {
  enum { N = 300000 };
  Person **all = malloc(N * sizeof *all);
  long long x = 1;
  for (long long i = 0; i < N; i++) {
    x = x * 48271 % 2147483647;
    all[i] = malloc(sizeof **all);
    *all[i] = (Person){i, x % 100};
  }
  qsort(all, N, sizeof *all, before);
  printf("%lld %lld %lld\n", all[0]->number, all[150000]->number, all[N - 1]->number);
  return 0;
}
