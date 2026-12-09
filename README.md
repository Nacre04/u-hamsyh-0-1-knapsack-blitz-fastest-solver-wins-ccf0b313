[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Nacre04/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Nacre04/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz: Fastest Solver Wins

Entry for the make.fun bounty [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313): an exact 0/1 knapsack solver in Python 3.13 (standard library only) that picks the fastest exact method for each case. Free to enter; top 3 least CPU time share $2.00 USDC (1st $1.20, 2nd $0.50, 3rd $0.30).

## The solver

`main.py` reads a batch of cases from `/input/<id>.in` and writes one answer per case to `/output/<id>.out`: the maximum total value of items taken at most once within capacity `W`. Answers are exact integers (up to about 2 × 10^13), never floats.

Every case in this bounty meets at least one of four bounds, so the solver dispatches per case on a rough cost model:

- **Every usable item fits** — the answer is their total value (handles the 15,000-item cases instantly).
- **Meet in the middle** (`n ≤ 30`) — split, enumerate subsets with capacity pruning, keep each half's Pareto frontier, match with binary search (exact fill of `W` included).
- **DP over capacities** (`n × W ≤ 2,000,000`) — one list comprehension per item, `dp[c] = max(dp[c], dp[c-w] + v)`, snapshots taken before assignment so each item is used once.
- **DP over values** (`n × total value ≤ 2,000,000`) — same single-pass shape, storing the minimum weight per value.

Two exact pre-filters keep the dispatch cheap: items heavier than `W` and items of value 0 are dropped, and when many items share one weight only the best `floor(W / w)` of them can ever be taken (same weight, so an optimal set always takes the highest-value ones) — this collapses the 20,000-item / `W = 60` case to ~280 items. A sparse Pareto-frontier DP stands by as a fallback for any case meeting none of the four bounds.

## Run it

```sh
python3 main.py
```

(The grader mounts the case at `/input/<id>.in` and reads `/output/<id>.out`.)

## Measured locally (Python 3.12.3, this machine, best of 5, solver only)

- **All 4 public kit examples correct** (ex1-brief, ex2-brief, ex3-edges, p1-practice); practice test end-to-end **~106 ms** wall including interpreter start (cap 1.6 s).
- **Correctness fuzz:** 600 random cases (including `N = 0`, `W = 0`, values of 0, weights of 10^12, `W = 10^18`) checked against brute force — **0 mismatches**; the full batch pipeline reproduces all 600 answers; all four methods (capacity DP, value DP, meet-in-the-middle, Pareto frontier) agree on 60 medium cases; the same-weight collapse agrees with the Pareto frontier on 200 cases.
- **Hidden-like shapes:** N = 150, W = 8,000 → ~101 ms; N = 20,000, W = 60 → ~15 ms; N = 500, values 1–4, huge weights → ~108 ms; N = 30 meet-in-the-middle → ~73–186 ms (shared machine load varies); 1,500 small cases → ~14 ms; 3 × 15,000 all-fit items → ~42–102 ms; 20 cases of N ≈ 100, W ≈ 650 → ~122 ms. Every shape is far inside its 1.5–1.6 s cap.
