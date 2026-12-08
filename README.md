# knapsack-blitz

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/putriindahamelia28/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/putriindahamelia28/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in pure Python 3.13 (stdlib only), built for speed.
Per case it picks the cheapest exact method after fast paths:

- **All-fit fast path** — if every usable item fits, the answer is the sum
  of values (checked with C-speed `max`/`sum` over slices, no Python loop
  over items).
- **SWAR packed-int DP over capacity** — the whole DP table is one big int,
  one lane per capacity; each item costs a handful of C big-int ops
  (shift, add, lane-wise max via guard bits) instead of O(W) cell visits.
  Used when `n*W` is the cheapest cost and the packed int stays modest.
- **DP over values** — `dp[v]` = min weight for value `v`, textbook loops
  (measured faster than `map`-based DP for this shape); used when
  `n*sum(value)` is cheapest (e.g. values 1–4, huge weights).
- **Meet-in-the-middle** — subset enumeration with dominance pruning,
  sort + prefix-max + `bisect`; used for `n <= 30` when it beats both DPs.

Items heavier than `W` and zero-value items are dropped first; `N = 0`,
`W = 0`, `W = 10^18` and identical items are all handled.

## Run it

```sh
python3 main.py < input.in > output.out
```

On the grader the program reads the batch from `/input/<id>.in` (the only
file in `/input`) and writes answers to `/output/<id>.out`; with no
`/input` directory it falls back to stdin/stdout (handy for local tests).

## License

MIT — see [LICENSE](LICENSE).

---

<sub>Entered on [make.fun](https://make.fun/?ref=th2a97eh&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
