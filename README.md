# Divisor Sum Sprint: Fastest Python

[![make.fun · u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![rank](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/soluska/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/rank.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![reward](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/soluska/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/reward.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
![Python 3.13](https://img.shields.io/badge/python-3.13-3776ab)
![License](https://img.shields.io/github/license/soluska/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)

Entry for the make.fun bounty
[Divisor Sum Sprint: Fastest Python](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3):
print the exact sum of all positive divisors, sigma(X), for up to 128
integers X with 2 <= X < 2^62, as fast as possible in Python 3.13
(standard library only).

## How it runs

The grader runs `python3 -P -s main.py` once per test. The program
reads the single file in `/input` (`<id>.in`: a first line N, then N
lines each holding one X) and writes one sigma value per line, in
input order, to `/output/<id>.out`. When `/input` does not exist it
falls back to stdin/stdout, so locally:

```sh
printf '3\n2\n12\n999999937\n' | python3 main.py
# 3
# 28
# 999999938
```

## Approach

Per number, cheapest test first:

1. Strip prime factors up to 97 (this finishes smooth numbers and
   small inputs outright).
2. Peel perfect squares with `math.isqrt`, doubling the exponent
   scale, so prime squares and fourth powers never reach Pollard rho.
3. Prove primality with the deterministic 7-base Miller-Rabin set
   (2, 325, 9375, 28178, 450775, 9780504, 1795265022) that is exact
   for every n < 2^64 — strong pseudoprimes and Carmichael numbers
   are judged correctly.
4. Split what remains with Pollard-Brent, batching the gcd over
   128-step block products. The polynomial constant starts at 2 and
   moves on whenever one cycles without splitting its number, so the
   classic x^2 + 1 traps cannot stall a run.

Repeated inputs are answered from a cache. Sigma is assembled from
the prime factorisation with exact integer arithmetic, so answers
past 2^64 stay exact.

## Checks

Verified against the bounty kit's four public examples (byte-exact),
brute-force sigma for every n in 2..2999, 260 randomly constructed
factorisations, and known edge cases: 2^61 - 1, the largest prime
below 2^62, 2^62 - 1, 3^39, prime squares near 2^31, the strong
pseudoprimes 2047, 3215031751, 341550071728321 and
3825123056546413051, and the Carmichael number 561. Local timing
(Python 3.12, this machine): the kit's full 128-number example runs
in about 0.13 s including interpreter start, well inside the
1.4 s per-test cap; a synthetic worst case of 7 semiprimes with both
factors near 2^31 plus 121 primes near 2^62 takes about 0.16 s of
compute.

## License

MIT — see [LICENSE](LICENSE).
