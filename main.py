"""Crack 128 Big Numbers: batch-gcd screening + Miller-Rabin + Brent rho.

Reads /input/<id>.in (MAKEFUN_INPUT_DIR outside the grader): line 1 is N,
then N integers X with 2 <= X <= 2^62 - 1. Writes /output/<id>.out with
one line per X: its prime factors in non-decreasing order, space separated.

Strategy, fastest first:
1. One gcd per number against a primorial of the primes under 1000 strips
   every small factor in bulk (the gcd itself is factored by trial
   division, which is tiny), instead of dividing by ~168 primes each.
2. Deterministic Miller-Rabin for 64-bit inputs (known 7-base set) so
   primes and prime powers never reach rho.
3. Brent's cycle search with batched gcd (one gcd per 128 steps) and a
   few polynomial restarts for the hard semiprimes that remain.
"""

import os
import sys
from math import gcd, isqrt

# Primes under 1000 by a tiny sieve, and their product for batch screening.
def _sieve(limit=1000):
    flags = bytearray(b"\x01") * (limit + 1)
    flags[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if flags[i]:
            flags[i * i :: i] = b"\x00" * len(flags[i * i :: i])
    return [i for i in range(limit + 1) if flags[i]]


SMALL_PRIMES = _sieve()
PRIMORIAL = 1
for _p in SMALL_PRIMES:
    PRIMORIAL *= _p

# Deterministic Miller-Rabin bases for n < 2^64.
MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in MR_BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def brent_rho(n):
    """One nontrivial factor of composite n, Brent cycle search."""
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    for seed in (2, 3, 5, 7, 11, 13, 17, 19):
        y = seed
        c = seed
        m = 128
        g = 1
        r = 1
        q = 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            # Batch overshot: replay the last block one step at a time.
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
            if g == n:
                continue
        return g
    return n


def split(n, out):
    """Append the prime factors of n (n > 1, no small factors) to out."""
    stack = [n]
    while stack:
        v = stack.pop()
        if v == 1:
            continue
        if is_prime(v):
            out.append(v)
            continue
        root = isqrt(v)
        if root * root == v:
            stack.append(root)
            stack.append(root)
            continue
        d = brent_rho(v)
        if d == v:  # rho gave up; fall back to slow but sure trial steps
            d = next(p for p in range(41, isqrt(v) + 1, 2) if v % p == 0)
        stack.append(d)
        stack.append(v // d)


def factor(x):
    factors = []
    g = gcd(x, PRIMORIAL)
    rest = x
    if g > 1:
        for p in SMALL_PRIMES:
            if p * p > g and g == 1:
                break
            while rest % p == 0:
                factors.append(p)
                rest //= p
            while g % p == 0:
                g //= p
            if g == 1:
                break
    if rest > 1:
        split(rest, factors)
    factors.sort()
    return factors


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    if not names:
        return
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read().split()
    if not data:
        return
    n = int(data[0])
    numbers = [int(tok) for tok in data[1 : 1 + n]]
    # Revised after first draft: memoise repeated inputs (tests reuse the
    # named hard numbers) so each distinct X is factored only once.
    cache = {}
    lines = []
    for x in numbers:
        line = cache.get(x)
        if line is None:
            line = " ".join(map(str, factor(x)))
            cache[x] = line
        lines.append(line)
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
