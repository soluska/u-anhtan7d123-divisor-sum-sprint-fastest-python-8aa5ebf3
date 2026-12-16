"""Divisor Sum Sprint: exact sigma(X) for up to 128 integers below 2^62.

Reads N then N integers from the single file in /input and writes one
sigma value per line to the matching file in /output (stdin/stdout are
used only when /input does not exist, for local runs).

Method, per number: strip prime factors up to 97, peel perfect squares,
prove primality with the deterministic 7-base Miller-Rabin set that is
exact below 2^64, and split what is left with Pollard-Brent (batched
gcd, one block product at a time).  A polynomial that cycles without
splitting its number is abandoned for the next constant, so no single
trap stalls the run; the constant starts at 2 rather than 1,
sidestepping the classic x^2 + 1 traps.  Repeated inputs are answered
from a cache.
"""

import os
import sys
from math import gcd, isqrt

SMALL_PRIMES = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61,
    67, 71, 73, 79, 83, 89, 97,
)

# Deterministic for every n < 2^64.
MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)

BRENT_CONSTANTS = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 1)
BLOCK = 128


def is_prime(n):
    """Exact primality for n < 2^64 (n odd, no factor <= 97, n > 97)."""
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in MR_BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def brent(n):
    """Return a proper factor of composite n via Pollard-Brent."""
    for c in BRENT_CONSTANTS:
        y = 2
        r = 1
        g = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                q = 1
                lim = BLOCK if r - k > BLOCK else r - k
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += BLOCK
            r <<= 1
            if r > (1 << 20):
                break
        if g == n:
            # Backtrack through the last block one step at a time.
            g = 1
            steps = 0
            while g == 1 and steps <= BLOCK:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
                steps += 1
        if 1 < g < n:
            return g
        # This constant cycled without splitting n; try the next one.
    raise ArithmeticError("could not factor %d" % n)


def classify(n, scale, factors, hard):
    """Record n's prime factors, or queue it as a hard job.

    n has no prime factor <= 97.  `scale` multiplies every exponent
    found under n (it doubles each time a perfect square is peeled).
    A hard job is [n, scale, factors] with n composite, not a square.
    """
    while n > 1:
        root = isqrt(n)
        if root * root == n:
            n = root
            scale *= 2
            continue
        if is_prime(n):
            factors[n] = factors.get(n, 0) + scale
            return
        hard.append([n, scale, factors])
        return


def process_hard(hard):
    while hard:
        n, scale, factors = hard.pop()
        d = brent(n)
        classify(d, scale, factors, hard)
        classify(n // d, scale, factors, hard)


def sigma_all(numbers):
    """Exact sum of positive divisors for each number, in order."""
    pending_factors = {}
    hard = []
    for value in numbers:
        if value in pending_factors:
            continue
        factors = {}
        pending_factors[value] = factors
        m = value
        for p in SMALL_PRIMES:
            if m == 1:
                break
            if p * p > m:
                factors[m] = factors.get(m, 0) + 1
                m = 1
                break
            if m % p == 0:
                e = 0
                while m % p == 0:
                    m //= p
                    e += 1
                factors[p] = e
        if m > 1:
            classify(m, 1, factors, hard)
    process_hard(hard)
    answers = {}
    for value, factors in pending_factors.items():
        total = 1
        for p, e in factors.items():
            if e == 1:
                total *= p + 1
            else:
                total *= (p ** (e + 1) - 1) // (p - 1)
        answers[value] = total
    return [answers[value] for value in numbers]


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read().split()
        numbers = list(map(int, data[1:1 + int(data[0])])) if data else []
        text = "\n".join(map(str, sigma_all(numbers))) + "\n"
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        try:
            with open(os.path.join("/output", out_name), "w") as fh:
                fh.write(text)
        except OSError:
            os.makedirs("/output", exist_ok=True)
            with open(os.path.join("/output", out_name), "w") as fh:
                fh.write(text)
    else:
        data = sys.stdin.buffer.read().split()
        numbers = list(map(int, data[1:1 + int(data[0])])) if data else []
        sys.stdout.write("\n".join(map(str, sigma_all(numbers))) + "\n")


if __name__ == "__main__":
    main()
