"""Exact 0/1 knapsack solver for the make.fun "0/1 Knapsack Blitz" bounty.

Reads one batch from /input/<id>.in and writes one answer per case to
/output/<id>.out.  Standard input is closed and standard output is not read,
so all I/O goes through those files.

Per case the solver picks the cheapest exact method the case's shape allows:
  * all usable items fit -> their total value (no DP at all);
  * DP over capacities when n*W is small, using list comprehensions over
    zipped slices so the inner loop stays fast;
  * DP over values (min weight per value) when n*total_value is small;
  * meet-in-the-middle when n is at most 30;
  * a Pareto-frontier (best weight/value pairs) sweep as a safety net.
Items heavier than W never help and value-0 items never change the answer,
so both are dropped before any method runs.
"""

import os
from bisect import bisect_right

INF = 10 ** 19


def _cap_dp(items, W):
    """Max value with capacity W.  dp[c] = best value for capacity c.

    The inner step is a list comprehension over zipped slices: the old
    table (for "skip") against the old table shifted by w plus v (for
    "take").  Both slices are snapshots of the previous table, so the
    0/1 rule holds, and the comprehension runs at C-ish speed.
    """
    dp = [0] * (W + 1)
    width = W + 1
    for w, v in items:
        dp[w:] = [a if a >= b else b
                  for a, b in zip(dp[w:], map(v.__add__, dp[:width - w]))]
    return dp[W]


def _val_dp(items, total_v, W):
    """Min weight per value.  dp[v] = lightest weight reaching value v."""
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    width = total_v + 1
    for w, v in items:
        dp[v:] = [a if a <= b else b
                  for a, b in zip(dp[v:], map(w.__add__, dp[:width - v]))]
    ok = [wt <= W for wt in dp]
    return len(ok) - 1 - ok[::-1].index(True)


def _mitm(items, W):
    """Meet in the middle: split, enumerate subsets, prune, binary search."""
    half = len(items) // 2
    left_items = items[:half]
    right_items = items[half:]

    def gen(part):
        subs = [(0, 0)]
        for w, v in part:
            subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
        return subs

    left = gen(left_items)
    right = gen(right_items)
    right.sort()
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            rw.append(w)
            rv.append(v)
            best = v
    ans = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            s = v + rv[i]
            if s > ans:
                ans = s
    return ans


def _frontier(items, W):
    """Pareto frontier of (weight, value) pairs, built item by item.

    Safety net for any case shape: always correct, used only when no
    bound above applies (the bounty guarantees one always does).
    """
    pairs = [(0, 0)]
    for w, v in items:
        cand = [(pw + w, pv + v) for pw, pv in pairs if pw + w <= W]
        merged = []
        i = j = 0
        lp = len(pairs)
        lc = len(cand)
        while i < lp and j < lc:
            if pairs[i][0] <= cand[j][0]:
                merged.append(pairs[i])
                i += 1
            else:
                merged.append(cand[j])
                j += 1
        merged += pairs[i:]
        merged += cand[j:]
        pairs = []
        best = -1
        for pw, pv in merged:
            if pv > best:
                pairs.append((pw, pv))
                best = pv
    return pairs[-1][1] if pairs else 0


def _solve_case(raw, W):
    # Keep usable items only; value-0 items cannot raise the answer.
    items = []
    total_w = 0
    total_v = 0
    for w, v in raw:
        if w <= W and v:
            items.append((w, v))
            total_w += w
            total_v += v
    n = len(items)
    if n == 0:
        return 0
    if total_w <= W:
        return total_v
    cap_cost = n * W
    val_cost = n * total_v
    # C-level map ops cost ~1 unit per cell; MITM subset work is Python-level
    # and sorting, so weight it ~8x per subset before comparing.
    mitm_cost = (1 << ((n + 1) // 2)) * 8 if n <= 34 else None
    if cap_cost <= 2000000 and (val_cost > 2000000 or cap_cost <= val_cost) \
            and (mitm_cost is None or cap_cost <= mitm_cost):
        return _cap_dp(items, W)
    if val_cost <= 2000000 and (mitm_cost is None or val_cost <= mitm_cost):
        return _val_dp(items, total_v, W)
    if mitm_cost is not None:
        return _mitm(items, W)
    if cap_cost <= 2000000:
        return _cap_dp(items, W)
    if val_cost <= 2000000:
        return _val_dp(items, total_v, W)
    return _frontier(items, W)


def main():
    # The harness mounts the case at /input and expects answers at /output;
    # it also sets MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR to those paths
    # (in a container: /input and /output themselves; on the process driver:
    # the host directories).  Read the variables first so the program works
    # under either driver.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    in_path = os.path.join(in_dir, names[0])
    stem = names[0][:-3] if names[0].endswith(".in") else names[0]
    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))
    if not nums:
        answers = []
    else:
        t = nums[0]
        idx = 1
        answers = []
        for _ in range(t):
            n = nums[idx]
            W = nums[idx + 1]
            idx += 2
            raw = []
            for _ in range(n):
                raw.append((nums[idx], nums[idx + 1]))
                idx += 2
            answers.append(_solve_case(raw, W))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w") as f:
        f.write("\n".join(map(str, answers)))
        if answers:
            f.write("\n")


if __name__ == "__main__":
    main()
