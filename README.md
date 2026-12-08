# Knapsack Blitz — exact 0/1 knapsack solver

![make.fun bounty](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)
![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/cryptokom-tech/knapsack-blitz-solver/rank.svg)
![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/cryptokom-tech/knapsack-blitz-solver/reward.svg)

An exact 0/1 knapsack solver in a single Python 3.13 program (`main.py`,
standard library only), entered in make.fun's
[0/1 Knapsack Blitz bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

## How it works

The program reads a batch of cases from `/input/<id>.in` and writes one
answer per case to `/output/<id>.out` (standard input is closed and standard
output is not read). For each case it picks the cheapest exact method the
case's shape allows:

- **All usable items fit** — the answer is their total value, no DP at all.
- **DP over capacities** when `n × W` is small, with the inner step written
  as a list comprehension over zipped slices so it stays fast.
- **DP over values** (minimum weight per value) when `n × total value`
  is small.
- **Meet in the middle** when `n ≤ 30`: enumerate both halves, prune the
  right half to its Pareto frontier, binary-search the best partner.
- **Pareto-frontier sweep** as a safety net for any other shape.

Items heavier than the capacity never help and value-0 items never change
the answer, so both are dropped before any method runs.

## Testing

Checked against all four public examples in the kit (all pass) and against
an independent brute-force reference (exhaustive subsets / textbook DP /
independent meet-in-the-middle) on ~2,000 generated cases covering every
hidden-test shape in the rules: edge cases, 1,500 small random cases,
15,000-item all-fit batches, N = 20,000 with W = 60 and W = 4,000,
meet-in-the-middle cases at n = 26/28/30, N = 150 with W = 8,000, and
N = 500 with values 1–4. Slowest generated batch runs in ~0.16 s locally
against 1.6 s caps.

## License

MIT — see [LICENSE](LICENSE).
