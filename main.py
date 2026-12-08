import sys
from bisect import bisect_right


def swar_dp(items, cap, total_v):
    # Pack dp[c] (best value within capacity c) into fixed-width fields of
    # one big int; each item is a shift + add + parallel fieldwise max,
    # all executed in C by CPython's bignum code.
    bits = total_v.bit_length() + 1
    fields = cap + 1
    total_mask = (1 << (fields * bits)) - 1
    repunit = total_mask // ((1 << bits) - 1)
    guard = repunit << (bits - 1)
    dp = 0
    for w, v in items:
        cand = ((dp + v * repunit) << (w * bits)) & total_mask
        t = (dp + guard) - cand
        m = t & guard
        mask = (m - (m >> (bits - 1))) | m
        dp = (dp & mask) | (cand & ~mask)
    return (dp >> (cap * bits)) & ((1 << bits) - 1)


def meet_in_middle(items, cap):
    n = len(items)
    half = n // 2

    def enumerate_half(part):
        ws = [0]
        vs = [0]
        for w, v in part:
            ws += [x + w for x in ws]
            vs += [x + v for x in vs]
        return ws, vs

    w1, v1 = enumerate_half(items[:half])
    w2, v2 = enumerate_half(items[half:])
    pairs = sorted(zip(w2, v2))
    pw = []
    pv = []
    best = -1
    for w, v in pairs:
        if w > cap:
            break
        if v > best:
            best = v
            pw.append(w)
            pv.append(v)
    ans = 0
    for w, v in zip(w1, v1):
        if w <= cap:
            i = bisect_right(pw, cap - w) - 1
            tot = v + pv[i]
            if tot > ans:
                ans = tot
    return ans


def branch_and_bound(items, cap, node_cap=1500000):
    # Ratio-sorted DFS with fractional-knapsack bound via prefix sums.
    # Returns None if the node budget is exhausted (caller falls back).
    items = sorted(items, key=lambda x: x[1] / x[0], reverse=True)
    n = len(items)
    ws = [w for w, v in items]
    vs = [v for w, v in items]
    pref_w = [0] * (n + 1)
    pref_v = [0] * (n + 1)
    for i in range(n):
        pref_w[i + 1] = pref_w[i] + ws[i]
        pref_v[i + 1] = pref_v[i] + vs[i]
    # Greedy incumbent.
    best = 0
    room = cap
    for w, v in items:
        if w <= room:
            room -= w
            best += v
    for w, v in items:
        if v > best:
            best = v
    nodes = 0
    stack = [(0, 0, 0)]
    while stack:
        i, cw, cv = stack.pop()
        nodes += 1
        if nodes > node_cap:
            return None
        if cv > best:
            best = cv
        if i >= n:
            continue
        room = cap - cw
        # Fractional bound: fill whole items from i, then a fraction.
        j = bisect_right(pref_w, pref_w[i] + room, i + 1, n + 1) - 1
        bound = cv + (pref_v[j] - pref_v[i])
        if j < n:
            left = room - (pref_w[j] - pref_w[i])
            if left:
                bound += left * vs[j] / ws[j]
        if bound <= best:
            continue
        # Exclude branch pushed first so include is explored first.
        stack.append((i + 1, cw, cv))
        if ws[i] <= room:
            stack.append((i + 1, cw + ws[i], cv + vs[i]))
    return best


def solve_case(items, cap):
    base = 0
    kept = []
    for w, v in items:
        if v <= 0:
            continue
        if w <= 0:
            base += v
        elif w <= cap:
            kept.append((w, v))
    if not kept or cap <= 0:
        return base
    total_w = 0
    total_v = 0
    sum_ww = 0
    sum_vv = 0
    sum_wv = 0
    for w, v in kept:
        total_w += w
        total_v += v
        sum_ww += w * w
        sum_vv += v * v
        sum_wv += w * v
    if total_w <= cap:
        return base + total_v
    cap = min(cap, total_w)
    n = len(kept)
    # Estimated SWAR work: bignum limbs touched per item.
    swar_cost = n * (cap + 1) * (total_v.bit_length() + 1) // 30
    mitm_cost = (1 << (n // 2 + 1)) if n <= 46 else None
    if swar_cost <= 300000:
        return base + swar_dp(kept, cap, total_v)
    # Strongly weight/value-correlated instances defeat the fractional
    # bound; packed DP handles them in predictable C-speed time.
    if swar_cost <= 3000000 and n > 2:
        cov = n * sum_wv - total_w * total_v
        var_w = n * sum_ww - total_w * total_w
        var_v = n * sum_vv - total_v * total_v
        if cov > 0 and var_w > 0 and var_v > 0 and cov * cov > 0.81 * var_w * var_v:
            return base + swar_dp(kept, cap, total_v)
    # Branch-and-bound is usually far faster on large random instances;
    # it has a node budget and exact fallbacks below.
    ans = branch_and_bound(kept, cap, node_cap=400000)
    if ans is not None:
        return base + ans
    if mitm_cost is not None and n <= 42:
        return base + meet_in_middle(kept, cap)
    return base + swar_dp(kept, cap, total_v)


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    t = data[0]
    pos = 1
    out = []
    for _ in range(t):
        if pos + 1 >= len(data):
            break
        n = data[pos]
        cap = data[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            if pos + 1 >= len(data):
                break
            items.append((data[pos], data[pos + 1]))
            pos += 2
        out.append(str(solve_case(items, cap)))
    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    main()
