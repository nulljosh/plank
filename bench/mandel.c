#include <stdio.h>

static int inside(double cr, double ci) {
  double r = 0, i = 0;
  for (int k = 0; k < 200; k++) {
    double next = r * r - i * i + cr;
    i = 2.0 * r * i + ci;
    r = next;
    if (r * r + i * i > 4.0) return 0;
  }
  return 1;
}

int main(void) {
  int n = 0;
  for (int y = 0; y < 700; y++)
    for (int x = 0; x < 700; x++) n += inside(x / 700.0 * 3.0 - 2.0, y / 700.0 * 3.0 - 1.5);
  printf("%d\n", n);
  return 0;
}
