import os
from bisect import bisect_right

# 0/1 knapsack solver.
# Reads the batch from /input/<id>.in (the only file in /input) and writes
# one answer per case to /output/<id>.out. Standard library only.


def dp_capacity(items, W):
    """dp[w] = max value with capacity exactly w (w <= W). items: (weight, value)."""
    dp = [0] * (W + 1)
    for wt, val in items:
        old = dp
        dp = old[:wt] + [a if a >= b + val else b + val for a, b in
                         zip(old[wt:], old[:W - wt + 1])]
    return dp[W]


def dp_value(items, V, W):
    """dp[v] = min weight achieving value v. Returns max v with dp[v] <= W."""
    INF = 1 << 62
    dp = [INF] * (V + 1)
    dp[0] = 0
    for wt, val in items:
        old = dp
        dp = old[:val] + [a if a <= b + wt else b + wt for a, b in
                          zip(old[val:], old[:V - val + 1])]
    ans = V
    while dp[ans] > W:
        ans -= 1
    return ans


def mitm(items, W):
    """Meet in the middle, for n <= 30."""
    h = len(items) // 2
    left = [(0, 0)]
    for w, v in items[:h]:
        left += [(sw + w, sv + v) for sw, sv in left]
    right = [(0, 0)]
    for w, v in items[h:]:
        right += [(sw + w, sv + v) for sw, sv in right]
    right.sort()
    bw = []
    bv = []
    best = -1
    for w, v in right:
        if w > W:
            continue
        if v > best:
            best = v
            bw.append(w)
            bv.append(v)
    ans = 0
    for w, v in left:
        if w > W:
            continue
        i = bisect_right(bw, W - w) - 1
        if i >= 0:
            t = v + bv[i]
            if t > ans:
                ans = t
    return ans


def frontier(items, W):
    """Pareto-frontier DP; exact fallback when no cheap bound applies."""
    fr = [(0, 0)]
    for w, v in items:
        cand = [(fw + w, fv + v) for fw, fv in fr if fw + w <= W]
        merged = sorted(fr + cand, key=lambda p: (p[0], -p[1]))
        nf = []
        best = -1
        for ww, vv in merged:
            if vv > best:
                best = vv
                nf.append((ww, vv))
        fr = nf
    return fr[-1][1] if fr else 0


def solve_items(items, W, tw, tv):
    """items: usable items with value > 0; tw/tv their total weight/value."""
    n = len(items)
    if n == 0 or W == 0:
        return 0
    if tw <= W:
        return tv
    cost_cap = n * W
    cost_val = n * tv
    best = None
    if cost_cap <= 3000000:
        best = (0, cost_cap)
    if cost_val <= 3000000 and (best is None or cost_val < best[1]):
        best = (1, cost_val)
    if n <= 30:
        cost_m = (1 << (n // 2)) * (n // 2 + 2)
        if best is None or cost_m < best[1]:
            best = (2, cost_m)
    if best is None:
        return frontier(items, W)
    if best[0] == 0:
        return dp_capacity(items, W)
    if best[0] == 1:
        return dp_value(items, tv, W)
    return mitm(items, W)


def main():
    names = [f for f in os.listdir("/input") if f.endswith(".in")]
    name = names[0]
    with open("/input/" + name, "rb") as f:
        nums = list(map(int, f.read().split()))
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        n = nums[idx]
        W = nums[idx + 1]
        idx += 2
        flat = nums[idx:idx + 2 * n]
        idx += 2 * n
        ws = flat[0::2]
        vs = flat[1::2]
        items = [(w, v) for w, v in zip(ws, vs) if v > 0 and w <= W]
        tw = 0
        tv = 0
        for w, v in items:
            tw += w
            tv += v
        out.append(str(solve_items(items, W, tw, tv)))
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name[:-3] + ".out", "w") as f:
        f.write("\n".join(out) + "\n")


main()
