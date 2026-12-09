"""0/1 Knapsack Blitz - exact solver, fastest method per case.

Reads a batch of 0/1 knapsack cases from /input/<id>.in and writes one
answer per case to /output/<id>.out: the maximum total value of a set of
items, each taken at most once, whose total weight is at most W.

Python 3.13, standard library only, no network.

Every case in this bounty meets at least one of four bounds, so the solver
picks the cheapest exact method for the case at hand:

  * every usable item fits      -> the answer is their total value
  * n <= 30 (meet in the middle) -> split, enumerate, prune, bisect
  * n * W small                  -> DP over capacities
  * n * total value small        -> DP over values (min weight per value)

Items heavier than W never help and items of value 0 never change the
answer, so both are dropped first.  When many items share one weight,
only the best floor(W / w) of them can ever be taken (same weight, so an
optimal set always takes the highest-value ones), which collapses the
20,000-item / tiny-capacity cases.  All arithmetic is exact integers.
"""

import os
from bisect import bisect_right

LIMIT = 2_000_000


def dp_cap(items, W):
    """Max value for each capacity 0..W.  items: list of (weight, value).

    One list comprehension per item: dp[c] = max(dp[c], dp[c - w] + v).
    The right-hand slices are snapshots taken before the assignment, so
    each item is used at most once; a single pass beats a shifted-list
    plus map(max) pass by about 2x locally.
    """
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = [a if a >= (b := x + v) else b
                  for a, x in zip(dp[w:], dp[:W + 1 - w])]
    return dp[W]


def dp_val(items, W, total_v):
    """Min weight achieving each total value 0..total_v; answer is the
    largest value whose min weight fits in W.  Same single-pass shape
    as dp_cap, with min in place of max."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= (b := x + w) else b
                  for a, x in zip(dp[v:], dp[:total_v + 1 - v])]
    for x in range(total_v, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def _subsets(items, W):
    subs = [(0, 0)]
    for w, v in items:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
    return subs


def _prune(pairs):
    """Keep only Pareto-optimal (weight, value) pairs: sorted by weight,
    values strictly increasing, so no pair is beaten on both counts."""
    pairs.sort(key=lambda p: (p[0], -p[1]))
    out = []
    best = -1
    for w, v in pairs:
        if v > best:
            out.append((w, v))
            best = v
    return out


def mitm(items, W):
    """Meet in the middle: enumerate both halves, prune each to its
    Pareto frontier, then match every left pair with the best right pair
    that still fits (bisect_right keeps pairs that fill W exactly)."""
    h = len(items) // 2
    left = _prune(_subsets(items[:h], W))
    right = _prune(_subsets(items[h:], W))
    rw = [p[0] for p in right]
    rv = [p[1] for p in right]
    best = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > best:
                best = tot
    return best


def pareto(items, W):
    """Sparse frontier DP, item by item: the list of (weight, value)
    pairs no other pair beats.  Fallback for cases that meet none of
    the four bounds (the rules say there are none); always exact."""
    frontier = [(0, 0)]
    for w, v in items:
        cand = [(sw + w, sv + v) for sw, sv in frontier if sw + w <= W]
        merged = frontier + cand
        merged.sort(key=lambda p: (p[0], -p[1]))
        frontier = []
        best = -1
        for pw, pv in merged:
            if pv > best:
                frontier.append((pw, pv))
                best = pv
    return frontier[-1][1] if frontier else 0


def solve_case(items, W):
    """items: usable (weight, value) pairs, weight <= W and value > 0."""
    n = len(items)
    if n == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v

    # Cost model (rough work units) for the three exact methods.
    cap_cost = n * W if n * W <= LIMIT else None
    val_cost = n * total_v if n * total_v <= LIMIT else None
    mitm_cost = (1 << (n // 2)) * 8 if n <= 30 else None

    costs = []
    if cap_cost is not None:
        costs.append((cap_cost, 0))
    if val_cost is not None:
        costs.append((val_cost, 1))
    if mitm_cost is not None:
        costs.append((mitm_cost, 2))
    if not costs:
        return pareto(items, W)
    costs.sort()
    method = costs[0][1]
    if method == 0:
        return dp_cap(items, W)
    if method == 1:
        return dp_val(items, W, total_v)
    return mitm(items, W)


def solve(data):
    nums = list(map(int, data.split()))
    p = 0
    t = nums[p]
    p += 1
    answers = []
    for _ in range(t):
        n_in = nums[p]
        W = nums[p + 1]
        p += 2
        items = []
        for _ in range(n_in):
            w = nums[p]
            v = nums[p + 1]
            p += 2
            if w <= W and v > 0:
                items.append((w, v))
        # Same-weight collapse: for weight w only the best floor(W / w)
        # values can ever be taken; an optimal set takes the highest
        # ones.  Only worth it when there are many items to collapse.
        if len(items) > 30:
            by_w = {}
            for w, v in items:
                lst = by_w.get(w)
                if lst is None:
                    by_w[w] = [v]
                else:
                    lst.append(v)
            if len(by_w) < len(items):
                kept = []
                for w, vals in by_w.items():
                    k = W // w
                    if len(vals) > k:
                        vals.sort(reverse=True)
                        del vals[k:]
                    kept.extend((w, v) for v in vals)
                items = kept
        answers.append(str(solve_case(items, W)))
    return ("\n".join(answers) + "\n").encode()


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = os.listdir(in_dir)
    case_id = names[0]
    with open(os.path.join(in_dir, case_id), "rb") as fh:
        data = fh.read()
    out = solve(data)
    os.makedirs(out_dir, exist_ok=True)
    out_name = case_id[:-3] + ".out" if case_id.endswith(".in") else case_id + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(out)


if __name__ == "__main__":
    main()
