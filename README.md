[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/ddd121982/makefun-crack-128-factorer/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/ddd121982/makefun-crack-128-factorer/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

# Crack 128 Big Numbers: Fastest Python Factorer

Entry for the make.fun bounty [Crack 128 Big Numbers: Fastest Python Factorer](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb).

Reads `/input/<id>.in` (N, then N integers up to 2^62 − 1) and writes
`/output/<id>.out`, one line per number with its prime factors in
non-decreasing order.

How it stays fast:

1. **Batch-gcd screening** — one gcd against the primorial of all primes
   under 1000 strips every small factor at once, instead of ~168 trial
   divisions per number.
2. **Deterministic Miller-Rabin** for 64-bit inputs (known 7-base set),
   so primes, prime powers and strong pseudoprimes are settled exactly
   and never reach rho.
3. **Brent's rho with batched gcd** (one gcd per 128 steps, block replay
   on overshoot, polynomial restarts) for the hard semiprimes.
4. Memoised repeats, perfect-square shortcut, stdlib only.

Verified locally against all four public examples under the exact
grader contract (`python3 -P -s main.py`, `/input` → `/output`):
all outputs byte-identical to the reference.
