/* What Plank's IR calls straight from libc, with the types the IR gives it: an int is 64 bits. Built into
   site/live/runtime.wasm with the runtime by tools/gen-live.py; compiler/wasm.pk (libc) lists the same names. */
#include <ctype.h>
#include <math.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#define C(name) __attribute__((export_name("c_" #name)))
C(strlen) long long c_strlen(const char *s) { return strlen(s); }
C(strcmp) int c_strcmp(const char *a, const char *b) { return strcmp(a, b); }
C(strstr) char *c_strstr(const char *a, const char *b) { return strstr(a, b); }
C(abs) long long c_abs(long long v) { return v < 0 ? -(unsigned long long)v : v; }
C(toupper) long long c_toupper(long long c) { return toupper(c); }
C(pow) double c_pow(double a, double b) { return pow(a, b); }
C(fmod) double c_fmod(double a, double b) { return fmod(a, b); }
C(fflush) long long c_fflush(long long f) { return fflush((FILE *)(long)f); }
C(isatty) int c_isatty(long long f) { return 0; }
C(write) long long c_write(long long f, const char *p, long long n) { return write(f, p, n); }
C(system) long long c_system(const char *cmd) { return 127 << 8; }
C(fopen) long long c_fopen(const char *path, const char *mode) { return (long)fopen(path, mode); }
C(fputc) long long c_fputc(long long c, long long f) { return fputc(c, (FILE *)(long)f); }
C(fclose) long long c_fclose(long long f) { return fclose((FILE *)(long)f); }
C(printf) int c_printf(const char *how, char *values) { return vprintf(how, *(va_list *)&values); }
__attribute__((export_name("malloc"))) void *live_malloc(unsigned long n) { return malloc(n); }
