#!/usr/bin/env python3
"""Epoch FrontierMath, elliptic curves with a prescribed point count.

Request the fixed cardinality N = 1246400380200370128814080.
Invoke with two arguments p N. Uses Python 3.8+ and a local C++17 compiler.
The search is probabilistic. A certified hit is announced on stderr. On a
miss the final line is just a valid trial curve, as explained on stderr.

All source is in this file. At most one long search is budgeted across
20 calls. A tiny local cache tracks the challenge index and elapsed time.
The compiler and search run only in a private temporary directory.
"""

import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from math import isqrt, sqrt
from pathlib import Path

TARGET = 135135 << 63
BUDGET = 1730.0  # leave the remainder of 30 minutes for verifier overhead


def density(p, n):
    """Relative priority only. Truncate a class-number Euler product."""
    d = (p + 1 - n) ** 2 - 4 * p
    z = sqrt(-d / (4 * p))
    z *= 32 if p % 4 == 1 else 8
    z *= 1.5 if p % 3 == 2 else (4.5 if p % 9 == 1 else 9)
    for q in range(5, 2000, 2):
        if any(q % k == 0 for k in range(3, isqrt(q) + 1, 2)):
            continue
        r = d
        a = 1
        while r % (q * q) == 0:
            r //= q * q
            a *= q
        ch = pow(r, (q - 1) // 2, q)
        if ch > 1:
            ch = -1
        z *= (q - q / a) / (q - 1) + q / (q - ch) / a
    return z


# Elementary certificate using a point in the affine Weierstrass model.
def sqrt_mod(a, p):
    """Tonelli–Shanks, with a check for nonsquares."""
    a %= p
    if not a:
        return 0
    d = p - 1
    s = 0
    while not d & 1:
        s += 1
        d >>= 1
    z = 2
    while pow(z, (p - 1) // 2, p) == 1:
        z += 1
    c, b, x = pow(z, d, p), pow(a, d, p), pow(a, (d + 1) // 2, p)
    while b != 1:
        u, i = b, 0
        while u != 1 and i < s:
            i += 1
            u = u * u % p
        if i == s:
            raise ValueError("no square root")
        v = pow(c, 1 << (s - i - 1), p)
        c, s = v * v % p, i
        x, b = x * v % p, b * c % p
    return x


def certificate(w, p, n):
    # C: y^2 = x^3 + a*x^2 + b*x
    a = ((1 - w) ** 3 * (3 * w + 1) * pow(4 * w * w, -1, p) - 2 * w) % p
    b = w * w % p
    if not b or (a * a - 4 * b) % p == 0:
        return None
    x = b * b % p
    y = sqrt_mod(x * (x * x + a * x + b), p)
    if (y * y - x * (x * x + a * x + b)) % p:
        return None

    def plus(q, r):
        if q is None:
            return r
        if r is None:
            return q
        u, v = q
        h, k = r
        if u == h:
            if (v + k) % p == 0:
                return None
            m = (3 * u * u + 2 * a * u + b) * pow(2 * v, -1, p) % p
        else:
            m = (k - v) * pow(h - u, -1, p) % p
        t = (m * m - a - u - h) % p
        return t, (m * (u - t) - v) % p

    q = None
    odd = n // (n & -n)
    for bit in bin(odd)[2:]:
        q = plus(q, q)
        if bit == "1":
            q = plus(q, (x, y))
    order = 1
    while q is not None and order <= (n & -n):
        q = plus(q, q)
        order *= 2
    # q was killed by the least possible power of two, which divides
    # both the group order and n. A Hasse interval has length 4 sqrt(p).
    if (
        q is None
        and n % order == 0
        and order * order > 16 * p
        and (p + 1 - n) ** 2 < 4 * p
    ):
        return (0, a, 0, b, 0), order
    return None


CPP = r"""
// The input prime has exactly 81 bits. Each field element stores a
// Montgomery residue. Products are below P+100P^2/R < 1.001P. Each
// subtraction adds 4P first, and the subtrahend always fits in 4P.
#include <algorithm>
#include <atomic>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <random>
#include <vector>
#if defined(__x86_64__) || defined(__i386__)
#include <immintrin.h>
#endif
using namespace std;
using I = uint64_t;
using U = __uint128_t;
U P;
#if defined(__AVX512IFMA__) && !defined(SCALAR)
constexpr int lanes = 8, radix = 104;
using V = __m512i;
constexpr I B = 1ULL << 52, mask = B - 1;
struct F {
  V l, h;
};

V rep(I n) { return _mm512_set1_epi64(n); }
const V z0 = rep(0), msk = rep(mask);
V pl, ph, ni, ql, qh;

F cn(U x) { return {rep(x & mask), rep(x >> 52)}; }
void init(U p) {
  P = p;
  pl = rep(P & mask);
  ph = rep(P >> 52);
  I k = 1;
  for (int i = 0; i < 6; i++)
    k *= 2 - k * (I)P;
  ni = rep(-k);
  ql = rep(((4 * P) & mask) + B);
  qh = rep((4 * P >> 52) - 1);
}
inline V lo(V a, V b, V c) { return _mm512_madd52lo_epu64(a, b, c); }
inline V hi(V a, V b, V c) { return _mm512_madd52hi_epu64(a, b, c); }
inline V carry(V x) { return _mm512_srli_epi64(x, 52); }
inline F add(F a, F b) {
  V s = a.l + b.l;
  return {s & msk, a.h + b.h + carry(s)};
}
inline F sub(F a, F b) {
  V s = a.l + ql - b.l;
  return {s & msk, a.h + qh - b.h + carry(s)};
}
template <bool square = false> inline F mul(F a, F b) {
  V w0 = lo(z0, a.l, b.l), w1 = hi(z0, a.l, b.l), w2, w3;
  V m = lo(z0, w0, ni);
  V c1 = carry(lo(w0, m, pl));
  w1 = hi(w1, m, pl);
  w1 = lo(w1, m, ph);
  w2 = hi(z0, m, ph);
  if constexpr (square) {
    V t = lo(z0, a.l, a.h);
    w1 += t + t;
    V u = hi(z0, a.l, a.h);
    w2 += u + u;
  } else {
    w1 = lo(w1, a.l, b.h);
    w1 = lo(w1, a.h, b.l);
    w2 = hi(w2, a.l, b.h);
    w2 = hi(w2, a.h, b.l);
  }
  w1 += c1;
  w2 = lo(w2, a.h, b.h);
  w3 = hi(z0, a.h, b.h);
  m = lo(z0, w1, ni);
  V c2 = carry(lo(w1, m, pl));
  w2 = hi(w2, m, pl);
  w2 = lo(w2, m, ph);
  w3 = hi(w3, m, ph);
  w2 += c2;
  return {w2 & msk, w3 + carry(w2)};
}
inline F sq(F a) { return mul<true>(a, a); }

inline V load(const I *a) { return _mm512_loadu_si512(a); }
inline U get(F f, int i) { return (U(f.h[i]) << 52) + I(f.l[i]); }
#else
// Scalar Montgomery reduction with radix 2^64. P is an 81-bit prime.
// All factors are under 10P, so the cross terms fit in a 128-bit register.
constexpr int lanes = 1, radix = 128;
using F = U;
using V = I;
I ni;
void init(U p) {
  P = p;
  I k = 1;
  for (int i = 0; i < 6; i++)
    k *= 2 - k * (I)P;
  ni = -k;
}
inline F cn(U a) { return a; }
inline V rep(I a) { return a; }
inline V load(const I *a) { return *a; }
inline U get(F f, int) { return f; }
inline F add(F a, F b) { return a + b; }
inline F sub(F a, F b) { return a + 4 * P - b; }
inline F mul(F a, F b) {
  I al = a, bl = b, pl = P;
  I ah = a >> 64, bh = b >> 64, ph = P >> 64;
  U c = U(al) * bl;
  I m = I(c) * ni;
  U t = (c >> 64) + ((U(m) * pl) >> 64) + (I(c) != 0) + U(al) * bh + U(ah) * bl + U(m) * ph;
  m = I(t) * ni;
  return (t >> 64) + ((U(m) * pl) >> 64) + (I(t) != 0) + U(ah) * bh + U(m) * ph;
}
inline F sq(F a) { return mul(a, a); }

#endif
// Montgomery x-coordinate formulas. w here is (A+2)/4.
struct Point {
  F x, z;
};
inline Point dbl(Point a, F w) {
  F s = sq(add(a.x, a.z)), t = sq(sub(a.x, a.z)), d = sub(s, t);
  return {mul(s, t), mul(d, add(t, mul(w, d)))};
}
constexpr int batch = 128;
struct alignas(64) Lot {
  Point r[batch];
  F w[batch];
};
__attribute__((noinline)) void work(Lot &l, int bits) {
  for (int i = 0; i < batch; i += 4) {
    Point a = l.r[i], b = l.r[i + 1], c = l.r[i + 2], d = l.r[i + 3];
    for (int j = 0; j < bits; j++) {
      a = dbl(a, l.w[i]);
      b = dbl(b, l.w[i + 1]);
      c = dbl(c, l.w[i + 2]);
      d = dbl(d, l.w[i + 3]);
    }
    l.r[i] = a;
    l.r[i + 1] = b;
    l.r[i + 2] = c;
    l.r[i + 3] = d;
  }
}
F one, R2, sixteenth;
U pminus;
const int bound = 1 << 22;

const int limden = 24000000;

const int Ntab = 3 * limden + bound + 3;

vector<int> denom;
using Clock = chrono::steady_clock;
static Clock::time_point began;
double sec() { return chrono::duration<double>(Clock::now() - began).count(); }
U dblm(U a) {
  a += a;
  return a >= P ? a - P : a;
}
void initF(U p) {
  init(p);
  pminus = p - 2;
  U q = 1;
  for (int j = 1; j <= 2 * radix; j++) {
    q = dblm(q);
    if (j == radix - 4)
      sixteenth = cn(q);
    if (j == radix)
      one = cn(q);
    if (j == 2 * radix)
      R2 = cn(q);
  }
}
inline F fromvec(V x) {
#if defined(__AVX512IFMA__) && !defined(SCALAR)
  return mul({x, z0}, R2);
#else
  return mul(x, R2);
#endif
}
inline F cube(F a) { return mul(a, sq(a)); }
F invF(F a) {
  F s = a;
  for (int i = 79; i >= 0; i--) {
    s = sq(s);
    if (pminus >> i & 1)
      s = mul(s, a);
  }
  return s;
}
// Set up x=(u/v)^3 and A24=(v-u)^3(3u+v)/(16u^3 v)
// using one simultaneous inversion per batch, independently per lane.
void setup(Lot &l, int den, const I *nums) {
  F pref[batch], D[batch], tmp = one;
  F v = fromvec(rep(den)), v2 = sq(v), b = mul(v2, v);
  for (int k = 0; k < batch; k++) {
    F u = fromvec(load(nums + k * lanes));
    F a = cube(u);
    D[k] = mul(a, b);
    F threeU = add(add(u, u), u);
    l.w[k] = mul(mul(cube(sub(v, u)), add(threeU, v)), mul(v2, sixteenth));
    l.r[k] = {sq(a), one};
    pref[k] = tmp;
    tmp = mul(tmp, D[k]);
  }
  tmp = invF(tmp);
  for (int k = batch - 1; k >= 0; k--) {
    F t = mul(tmp, pref[k]);
    tmp = mul(tmp, D[k]);
    l.w[k] = mul(l.w[k], t);
    l.r[k].x = mul(l.r[k].x, t);
  }
}
// A Lucas differential chain: a,b and their difference d. An addition
// replaces one term by a+b and leaves the other as the new difference's
// counterpart. Reverse the subtractive Euclidean algorithm to get the chain.
inline Point both(Point a, Point b, Point d) {
  F u = mul(add(a.x, a.z), sub(b.x, b.z)), v = mul(sub(a.x, a.z), add(b.x, b.z));
  return {mul(sq(add(u, v)), d.z), mul(sq(sub(u, v)), d.x)};
}
int route[30], steps;
void chain(int odd) {
  int b = odd == 45045 ? 17102 : 29297, a = odd - b;
  for (steps = 0; a + b > 2; steps++) {
    route[steps] = a > b;
    if (a > b)
      a -= b;
    else
      b -= a;
  }
  assert(a == 1 && b == 1);
}
void pre(Lot &l) {
  constexpr int L = 2;
  for (int i = 0; i < batch; i += L) {
    Point a[L], b[L], d[L];
    for (int k = 0; k < L; k++) {
      b[k] = d[k] = l.r[i + k];
      a[k] = dbl(b[k], l.w[i + k]);
      if (!route[steps - 1])
        swap(a[k], b[k]);
    }
    for (int j = steps - 2; j >= 0; j--) {
      for (int k = 0; k < L; k++) {
        Point sum = both(a[k], b[k], d[k]);
        if (route[j]) {
          d[k] = a[k];
          a[k] = sum;
        } else {
          d[k] = b[k];
          b[k] = sum;
        }
      }
    }
    for (int k = 0; k < L; k++)
      l.r[i + k] = both(a[k], b[k], d[k]);
  }
}

inline int check(const Lot &l) {
  for (int i = 0; i < batch; i++) {
    F z = l.r[i].z;
#if defined(__AVX512IFMA__) && !defined(SCALAR)
    if (!(_mm512_cmpeq_epi64_mask(z.l, z0) | _mm512_cmpeq_epi64_mask(z.l, pl)))
      continue;
#endif
    for (int j = 0; j < lanes; j++) {
      U t = get(z, j);
      if (t == 0 || t == P)
        return lanes * i + j;
    }
  }
  return -1;
}
// Write small-integer characters as logs to a common base of
// order gcd(p-1,12). Only primes need an exponentiation.
unsigned char chi[Ntab];
int ord;
static F power(F a) {
  U e = (P - 1) / ord;
  F b = one;
  for (int k = 79; k >= 0; k--) {
    b = sq(b);
    if ((e >> k) & 1)
      b = mul(b, a);
  }
  return b;
}
void table() {
  ord = std::gcd(int(P % 12) - 1, 12);
  vector<uint16_t> small;
  vector<int> primes;
  small.resize(Ntab);
  for (unsigned i = 2; i < Ntab; i++) {
    if (!small[i]) {
      primes.push_back(i);
      if (i > bound && i <= limden)
        denom.push_back(i);
      if (i < 10000 && i * i <= Ntab)
        for (unsigned j = i * i; j < Ntab; j += i)
          if (!small[j])
            small[j] = i;
    }
  }
  U omega[12];
  for (int i = 2;; i++) {
    F a = power(fromvec(rep(i))), c = one;
    bool ok = true;
    for (int m = 0; m < ord; m++) {
      F e = mul(c, cn(1));
      U v = get(e, 0);
      v %= P;
      if (m && v == 1) {
        ok = false;
        break;
      }
      omega[m] = v;
      c = mul(c, a);
    }
    if (ok)
      break;
  }
  I nums[lanes];
  for (int k = 0; k < (int)primes.size(); k += lanes) {
    for (int i = 0; i < lanes; i++)
      nums[i] = k + i < primes.size() ? primes[k + i] : 1;
    F a = power(fromvec(load(nums)));
    F r = mul(a, cn(1));
    for (int i = 0; i < lanes; i++) {
      U v = get(r, i);
      if (v >= P)
        v -= P;
      if (v != 1) {
        for (int t = 1; t < ord; t++)
          if (omega[t] == v) {
            chi[nums[i]] = t;
            break;
          }
      }
    }
  }
  for (unsigned i = 4; i < Ntab; i++)
    if (small[i])
      chi[i] = (chi[small[i]] + chi[i / small[i]]) % ord;
}
// For j=3*q, 0<i<q and w=i/j the characters of 1±w and 1±3w
// involve only the table entries at j±i, q±i, j, and q.
alignas(64) unsigned char rev[64], rem3[64];
bool want3, want4, extra3;
// a,b,c,d,x are logarithms of 1-w,1+w,1+3w,1-3w,w respectively.
// The sieve() routine implements 64 copies of good() on byte vectors.
// Only the square and cube tests on w and w(1-w^2) are heuristic
// refinements. Any possible hits must pass the Python certificate.
struct Filter {
  int j, q, r, t;
  Filter(int prime) : j(3 * prime), q(prime), r(chi[j]), t(chi[q]) {}
  bool good(int i) const {
    int a = chi[j - i] - r, b = chi[j + i] - r, c = chi[q + i] - t, d = chi[q - i] - t,
        x = chi[i] - r;
    if ((a + c) & 1 || (b + d) & 1)
      return false;
    if (want4 && ((c + d - a - b) & 3 || (x & 1)))
      return false;
    if (want3 && ((c + d) % 3 || (extra3 == ((x + a + b) % 3 != 0))))
      return false;
    return true;
  }
  I sieve(int i) const {
#if defined(__AVX512VBMI__) && defined(__AVX512BW__)
    using Vec = __m512i;
    auto broadcast = [](int k) { return _mm512_set1_epi8(k); };
    auto get = [](int k) { return _mm512_loadu_si512(chi + k); };
    auto flip = [](Vec v) { return _mm512_permutexvar_epi8(_mm512_load_si512(rev), v); };
    auto div3 = [](Vec v) { return _mm512_permutexvar_epi8(v, _mm512_load_si512(rem3)); };
    Vec a = flip(get(j - i - 63)), b = get(j + i), c = get(q + i), d = flip(get(q - i - 63)),
        x = get(i);
    Vec ac = _mm512_add_epi8(a, c), cd = _mm512_add_epi8(c, d), ab = _mm512_add_epi8(a, b);
    Vec bad = (ac ^ broadcast(r + t)) & broadcast(1);
    Vec det = _mm512_sub_epi8(cd, ab);
    if (want4) {
      bad |= (det ^ broadcast(2 * (t - r))) & broadcast(3);
      bad |= (x ^ broadcast(r)) & broadcast(1);
    } else
      bad |= det & broadcast(1);
    if (want3) {
      bad |= div3(cd) ^ broadcast(2 * t % 3);
      Vec tr = div3(_mm512_add_epi8(ab, x));
      if (extra3)
        bad |= tr;
      else
        bad |= _mm512_maskz_set1_epi8(_mm512_cmpeq_epi8_mask(tr, _mm512_setzero_si512()), 1);
    }
    return _mm512_cmpeq_epi8_mask(bad, _mm512_setzero_si512());
#else
    I mask = 0;
    for (int k = 0; k < 64; k++)
      if (good(i + k))
        mask |= I(1) << k;
    return mask;
#endif
  }
};
// Test (4i²+5j² | p) via reciprocity and the binary Jacobi algorithm.
bool legendre(I n) {
  int k = __builtin_ctzll(n), s = (k & 1) & ((P ^ (P >> 1)) >> 1);
  n >>= k;
  s ^= ((n & I(P)) >> 1) & 1;
  I a = P % n;
  while (a) {
    int k = __builtin_ctzll(a);
    if (k & 1)
      s ^= ((n ^ (n >> 1)) >> 1) & 1;
    a >>= k;
    if (a < n) {
      s ^= ((a & n) >> 1) & 1;
      swap(a, n);
    }
    a -= n;
  }
  return !(s & 1);
}
#if defined(__AVX512CD__) && defined(__AVX512DQ__)
int select8(I j, const I *nums, I *out) {
  using Vec = __m512i;
  auto bc = [](I x) { return _mm512_set1_epi64(x); };
  auto shift = [&](Vec a) { return bc(63) - _mm512_lzcnt_epi64(a & (-a)); };
  Vec v = _mm512_loadu_si512(nums);
  Vec n = _mm512_mullo_epi64(v, v) * bc(4) + bc(5 * j * j);
  Vec k = shift(n), s = k & bc((P ^ (P >> 1)) >> 1);
  n = _mm512_srlv_epi64(n, k);
  s ^= _mm512_srli_epi64(n & bc(P), 1);
  Vec a;
  for (int h = 0; h < 8; h++)
    a[h] = P % I(n[h]);
  while (_mm512_test_epi64_mask(a, a)) {
    Vec u = shift(a);
    s ^= u & _mm512_srli_epi64(n ^ _mm512_srli_epi64(n, 1), 1);
    a = _mm512_srlv_epi64(a, u);
    auto m = _mm512_cmplt_epu64_mask(a, n);
    s ^= _mm512_maskz_srli_epi64(m, a & n, 1);
    Vec b = _mm512_max_epu64(a, n);
    n = _mm512_mask_min_epu64(n, _mm512_test_epi64_mask(a, a), a, n);
    a = b - n;
  }
  auto mask = _mm512_cmpeq_epi64_mask(s & bc(1), bc(0));
  _mm512_mask_compressstoreu_epi64(out, mask, v);
  return __builtin_popcount(mask);
}
#else
int select8(I j, const I *nums, I *out) {
  int t = 0;
  for (int k = 0; k < 8; k++)
    if (legendre(4 * nums[k] * nums[k] + 5 * j * j))
      out[t++] = nums[k];
  return t;
}
#endif
int main(int argc, char **argv) {
  if (argc != 3)
    return 2;
  began = Clock::now();
  U p = 0;
  for (char *c = argv[1]; *c; c++)
    p = p * 10 + *c - '0';
  // Rational E[2] always. With E[4] or E[3] rational, remove further
  // factors from N to test the exponent of the group.
  int odd = 135135, bits = 62;
  double lim = atof(argv[2]);
  initF(p);
  want4 = p % 4 == 1;
  want3 = p % 3 == 1;
  extra3 = p % 9 != 1;
  for (int i = 0; i < 64; i++)
    rev[i] = 63 - i, rem3[i] = i % 3;
  table();
  if (want3)
    odd /= 3;
  if (want4)
    bits--;
  chain(odd);
  fprintf(stderr, "Setup %.3fs\n", sec());
  atomic<long long> count = 0;
  atomic<bool> end = false;
  I num = 0, den = 0;
  shuffle(denom.begin(), denom.end(), mt19937_64(42));
#pragma omp parallel
  {
    Lot l;
    I nums[lanes * batch + 8], buf[64 + 8];

#pragma omp for schedule(dynamic, 1)
    for (int id = 0; id < 5 * (int)denom.size(); id++) {
      if (end)
        continue;
      int block = id / denom.size();
      Filter f(denom[id % denom.size()]);
      int stop = min({(block + 1) * bound, f.q - 1, Ntab - 1 - f.j});
      stop -= stop % 64;
      int j = f.j, k = 0, n = 0;

      for (int i = block * bound + 1; i <= stop && !end; i += 64) {
        I flags = f.sieve(i);
        while (flags) {
          buf[n++] = i + __builtin_ctzll(flags);
          flags &= flags - 1;
        }
        if (n < 8)
          continue;
        for (int off = 0; off + 8 <= n; off += 8) {
          k += select8(j, buf + off, nums + k);
          if (k < lanes * batch)
            continue;

          setup(l, j, nums);
          pre(l);
          work(l, bits);
          int idx = check(l);
          if (idx >= 0) {
#pragma omp critical
            {
              if (!end) {
                num = nums[idx];
                den = j;
                end = true;
              }
            }
          }

          count += lanes * batch;
          k -= lanes * batch;
          for (int h = 0; h < k; h++)
            nums[h] = nums[lanes * batch + h];
          if (sec() > lim)
            end = true;
          if (end)
            break;
        }
        int r = n & 7;
        for (int h = 0; h < r; h++)
          buf[h] = buf[n - r + h];
        n = r;
      }
    }
  }
  fprintf(stderr, "%lld tests in %.3fs (%.0f/s)\n", count.load(), sec(), count.load() / sec());
  printf("%lu %lu\n", num, den);
}
"""


def run_state():
    """Position and start time of this sequence of consecutive calls.

    Keep a tiny counter across the verifier's fresh processes. No curve
    parameters, search results, binaries, or challenge inputs are cached.
    """
    now = time.monotonic()
    start, idx = now, 0
    try:
        root = Path(tempfile.gettempdir()) / f"pointcount-v1-{os.getuid()}"
        root.mkdir(mode=0o700, exist_ok=True)
        s = root.lstat()
        if not stat.S_ISDIR(s.st_mode) or s.st_uid != os.getuid() or s.st_mode & 0o077:
            return idx, start, None
        path = root / "round"
        try:
            fields = path.read_text().split()
            old, begin, prev = int(fields[0]), float(fields[1]), float(fields[2])
            if 0 <= old < 19 and 0 <= now - prev < 180 and 0 <= now - begin < 1800:
                idx, start = old + 1, begin
        except (ValueError, OSError, IndexError):
            pass
        return idx, start, path
    except (AttributeError, OSError):
        return 0, now, None


def short_search(p, n):
    """Check a few inexpensive curves even on lower-priority primes."""
    example = None
    for w in range(2, 1000):
        if pow((1 - w) * (3 * w + 1), (p - 1) // 2, p) != 1:
            continue
        if pow((1 + w) * (1 - 3 * w), (p - 1) // 2, p) != 1:
            continue
        if pow(4 * w * w + 5, (p - 1) // 2, p) != 1:
            continue
        if example is None:
            a = ((1 - w) ** 3 * (3 * w + 1) * pow(4 * w * w, -1, p) - 2 * w) % p
            example = (0, a, 0, w * w % p, 0)
        ans = certificate(w, p, n)
        if ans is not None:
            return ans, example
    return None, example or (0, 1)


def long_search(p, n, deadline):
    compiler = shutil.which("g++") or shutil.which("c++")
    if not compiler:
        raise RuntimeError("C++17 compiler unavailable")
    with tempfile.TemporaryDirectory(prefix="pointcount-") as tmp:
        src = Path(tmp) / "search.cpp"
        exe = Path(tmp) / "search"
        src.write_text(CPP, encoding="utf-8")
        cmd = [compiler, "-std=c++17", "-O3", "-march=native", str(src), "-o", str(exe)]
        if subprocess.run(
            cmd + ["-fopenmp"], check=False, cwd=tmp, timeout=80
        ).returncode:
            subprocess.run(cmd, cwd=tmp, check=True, timeout=80)
        left = deadline - time.monotonic()
        if left < 1:
            return None
        proc = subprocess.run(
            [str(exe), str(p), str(left)],
            cwd=tmp,
            check=True,
            stdout=subprocess.PIPE,
            text=True,
            timeout=left + 5,
        )
        i, j = map(int, proc.stdout.split())
        if not i:
            return None
        print(f"Checking i={i} j={j}", file=sys.stderr)
        return certificate(i * pow(j, -1, p) % p, p, n)


def main():
    p, n = map(int, sys.argv[1:])
    if n != TARGET or p.bit_length() != 81 or (p + 1 - n) ** 2 >= 4 * p:
        raise ValueError(f"Request fixed N={TARGET} with compatible prime p")
    idx, start, state = run_state()
    # Under the at-most-20-challenges rule, spend most of the budget on
    # one promising prime. Lower the threshold as opportunities run out.
    cutoffs = [340] * 6 + [300] * 5 + [235] * 3 + [175] * 2 + [110] * 2 + [64, 0]
    rank = density(p, n)
    print(
        f"Challenge {idx + 1}, priority {rank:.2f}, cutoff {cutoffs[idx]}",
        file=sys.stderr,
    )
    ans, example = short_search(p, n)
    deadline = start + BUDGET
    if ans is None and rank >= cutoffs[idx] and deadline - time.monotonic() > 20:
        try:
            ans = long_search(p, n, deadline)
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as err:
            print(f"Native search unavailable: {err}", file=sys.stderr)
    if state is not None:
        try:
            state.write_text(f"{idx} {start} {time.monotonic()}")
        except OSError:
            pass
    if ans is None:
        print("Miss. The output is a trial curve with no certificate.", file=sys.stderr)
        print(*example)
    else:
        curve, order = ans
        print(f"Certified #E = {n}, witness of exact order {order}", file=sys.stderr)
        print(*curve)


if __name__ == "__main__":
    main()
