#!/usr/bin/env python3
"""Fast exact 0/1 knapsack solver.

Reads a batch of cases from /input/<id>.in and writes one answer per case
to /output/<id>.out. When /input does not exist, falls back to reading
stdin and writing stdout (handy for local testing).

Method, chosen per case (n = usable items, i.e. weight <= W, value > 0):
  * all items fit            -> sum of values
  * n * W small              -> DP over capacities (list-comprehension inner loop)
  * n * total_value small    -> DP over values (min weight per value)
  * n <= 30                  -> meet in the middle
  * many items, tiny W       -> DP over capacities grouped by equal weight
    (items of one weight are taken as top-k by value; exact, and far
    cheaper than n * W when n >> W)
  * (defensive only) neither DP affordable -> Pareto-frontier solve, so an
    out-of-spec case degrades instead of allocating a giant table
Only the standard library is used. No network.
"""

import os
import sys
from bisect import bisect_right

INF = 1 << 62


def dp_weight(items, W):
    """Max value with total weight <= W. dp[c] = best value using weight <= c."""
    dp = [0] * (W + 1)
    for w, v in items:
        # dp[w:] = max(dp[w:], dp[:W+1-w] + v), one comprehension, one pass.
        # (Walrus form benchmarks ~20% faster than a two-step version.)
        dp[w:] = [a if a >= (b := x + v) else b
                  for a, x in zip(dp[w:], dp[:W + 1 - w])]
    return dp[W]


def dp_weight_grouped(items, W):
    """DP over capacities, items grouped by equal weight.

    Within a weight group only the top-k values matter (take k of them,
    the k most valuable), so a group contributes prefix sums pref[k].
    Exact, and cheap when many items share few distinct weights.
    """
    groups = {}
    for w, v in items:
        g = groups.get(w)
        if g is None:
            groups[w] = [v]
        else:
            g.append(v)
    dp = [0] * (W + 1)
    for w, vals in groups.items():
        vals.sort(reverse=True)
        kmax = len(vals)
        if kmax > W // w:
            kmax = W // w
        pref = [0] * (kmax + 1)
        s = 0
        for k in range(kmax):
            s += vals[k]
            pref[k + 1] = s
        if kmax == 0:
            continue
        new = dp[:]
        # new[c] = max over k of dp[c - k*w] + pref[k]
        for k in range(1, kmax + 1):
            kw = k * w
            pk = pref[k]
            # c runs kw..W; dp is the previous round's array, new the target
            for c in range(kw, W + 1):
                cand = dp[c - kw] + pk
                if cand > new[c]:
                    new[c] = cand
        dp = new
    return dp[W]


def dp_value(items, total_v, W):
    """Min weight to reach each value; answer is the largest value with
    weight <= W. dp[v] = min weight achieving value v (INF if impossible)."""
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b else b
                  for a, b in zip(dp[v:], [x + w for x in dp[:total_v + 1 - v]])]
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _subsets(part, W):
    """All (weight, value) pairs of subsets of part with weight <= W."""
    res = [(0, 0)]
    for w, v in part:
        res += [(sw + w, sv + v) for sw, sv in res if sw + w <= W]
    return res


def mitm(items, W):
    """Meet in the middle for n <= 30."""
    h = len(items) // 2
    left = _subsets(items[:h], W)
    right = _subsets(items[h:], W)
    right.sort()
    # Pareto frontier of right: strictly increasing value by weight.
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > ans:
                ans = tot
    return ans


def frontier_solve(items, W):
    """Pareto-frontier exact solve (list of (weight, value) pairs no other
    beats). Last resort for cases meeting none of the four bounds (the
    spec guarantees this never happens); memory stays proportional to the
    frontier, never to W or to the total value."""
    states = [(0, 0)]
    for w, v in items:
        cand = [(sw + w, sv + v) for sw, sv in states if sw + w <= W]
        if not cand:
            continue
        merged = sorted(states + cand)
        pruned = []
        best = -1
        for sw, sv in merged:
            if sv > best:
                best = sv
                pruned.append((sw, sv))
        states = pruned
    return states[-1][1] if states else 0


def solve_one(items, W, total_w, total_v):
    """items: usable (weight <= W), positive-value (weight, value) pairs."""
    n = len(items)
    if n == 0:
        return 0
    if total_w <= W:
        return total_v
    cost_w = n * W
    cost_v = n * total_v
    if n <= 30:
        # Meet in the middle costs roughly a few times 2**(n/2) elementary
        # steps (enumeration plus sorting the larger half); measured n=30
        # MITM ~= 1M DP cells. Only pick it when both DPs cost more.
        cost_m = (1 << (n // 2 + 4)) + (1 << (n - n // 2 + 4))
        if cost_m < cost_w and cost_m < cost_v:
            return mitm(items, W)
    # Many items, tiny capacity: grouping by weight beats n * W.
    if W <= 2000 and n > 10 * W:
        return dp_weight_grouped(items, W)
    # Neither DP is affordable: the case meets none of the four bounds
    # (the spec guarantees this never happens). Fall back to the
    # Pareto frontier instead of allocating a giant DP table.
    if cost_w > 10_000_000 and cost_v > 10_000_000:
        return frontier_solve(items, W)
    if cost_w <= cost_v:
        return dp_weight(items, W)
    return dp_value(items, total_v, W)


def solve_nums(a):
    """a: flat list of ints from the input. Returns list of answer ints."""
    t = a[0]
    p = 1
    out = []
    for _ in range(t):
        n_in = a[p]
        W = a[p + 1]
        p += 2
        items = []
        total_w = 0
        total_v = 0
        for _ in range(n_in):
            w = a[p]
            v = a[p + 1]
            p += 2
            if w <= W and v:
                items.append((w, v))
                total_w += w
                total_v += v
        out.append(solve_one(items, W, total_w, total_v))
    return out


def main():
    in_dir = os.environ.get("KNAPSACK_INPUT_DIR", "/input")
    out_dir = os.environ.get("KNAPSACK_OUTPUT_DIR", "/output")
    in_path = None
    out_id = None
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = None
    if names:
        for name in names:
            if name.endswith(".in"):
                in_path = os.path.join(in_dir, name)
                out_id = name[:-3]
                break
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
        answers = solve_nums(list(map(int, data.split())))
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, out_id + ".out"), "w") as f:
            f.write("\n".join(map(str, answers)))
            f.write("\n")
    else:
        data = sys.stdin.buffer.read()
        if not data:
            return
        answers = solve_nums(list(map(int, data.split())))
        sys.stdout.write("\n".join(map(str, answers)))
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
