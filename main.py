"""0/1 Knapsack Blitz solver (acct_02 / muse005).

Adaptive exact solver: per case it picks the cheapest exact method -
SWAR packed-int DP over capacity, textbook-loop DP over value, or
meet-in-the-middle - after C-speed fast paths (all items fit / nothing
usable). Reads one batch from /input/<id>.in, writes /output/<id>.out.

SWAR idea: dp packed into one big int, one lane per capacity 0..W.
Lane width B = (2*sumV).bit_length()+1 bits: value bits + 1 guard bit.
Lane value = best value with weight <= w (prefix semantics, 0 = unreachable,
which is safe: any value stored at lane w is achievable with weight <= w).
Transition per item (w, v):
  cand = ((dp << w*B) + v*ONES) masked to lanes >= w
  dp   = lane-wise max(dp, cand)
Lane-wise max via guard-bit compare (no borrow can cross a lane because
a_lane + 2**(B-1) - b_lane is in [1, 2**B) for lanes < 2**(B-1)):
  cmp = ((a | M) - b) & M          # guard bit set iff a_lane >= b_lane
  sel = (cmp >> (B-1)) * (2**B - 1)  # expand 1 bit/lane to all-ones/lane
  max = (a & sel) | (b & ~sel)
Answer = max lane, extracted by repeatedly folding the packed int in half
with the same lane-wise max.
"""
import sys
from bisect import bisect_right
from operator import itemgetter


def _mitm(items, W):
    def enum(part):
        subs = [(0, 0)]
        for w, v in part:
            n = len(subs)
            for i in range(n):
                sw, sv = subs[i]
                if sw + w <= W:
                    subs.append((sw + w, sv + v))
        subs.sort()
        pr = []
        best = -1
        m = len(subs)
        for i, (w, v) in enumerate(subs):
            if i + 1 < m and subs[i + 1][0] == w:
                continue  # same weight: only the max value survives
            if v > best:
                best = v
                pr.append((w, v))
        return pr

    h = len(items) // 2
    L = enum(items[:h])
    R = enum(items[h:])
    rw = [w for w, _ in R]
    rv = [v for _, v in R]
    ans = 0
    for w, v in L:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            s = v + rv[i]
            if s > ans:
                ans = s
    return ans


def _dp_cap_map(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        src = dp[:W + 1 - w]
        dp[w:] = [x if x > y + v else y + v for x, y in zip(dp[w:], src)]
    return dp[W]


def _dp_cap_swar(items, W, sv):
    B = (2 * sv).bit_length() + 1
    lanes = W + 1
    ALL = (1 << (lanes * B)) - 1
    lane_mask = (1 << B) - 1
    ONES = ALL // lane_mask
    M = ONES << (B - 1)
    dp = 0
    for w, v in items:
        sh = w * B
        cand = ((dp << sh) + v * ONES) & ALL
        if sh:
            cand &= ALL ^ ((1 << sh) - 1)
        cmp_ = ((dp | M) - cand) & M
        sel = (cmp_ >> (B - 1)) * lane_mask
        dp = (dp & sel) | (cand & (ALL ^ sel))
    # fold: max over all lanes -> lane 0 (k = ceil(lanes/2) each round so the
    # top lane is never dropped when lanes is odd)
    k = (lanes + 1) // 2
    while lanes > 1:
        sh = k * B
        other = dp >> sh
        cmp_ = ((dp | M) - other) & M
        sel = (cmp_ >> (B - 1)) * lane_mask
        dp = ((dp & sel) | (other & (ALL ^ sel))) & ((1 << (k * B)) - 1)
        lanes = k
        k = (lanes + 1) // 2
    return dp & lane_mask


def _best_value(dp, W, S):
    chunk = 4096
    v = S
    while v >= 0:
        lo = v - chunk + 1
        if lo < 0:
            lo = 0
        if min(dp[lo:v + 1]) <= W:
            for i in range(v, lo - 1, -1):
                if dp[i] <= W:
                    return i
        v = lo - 1
    return 0


def _dp_val(items, W, S):
    INF = W + 1
    dp = [INF] * (S + 1)
    dp[0] = 0
    for w, v in items:
        for s in range(S, v - 1, -1):
            nv = dp[s - v] + w
            if nv < dp[s]:
                dp[s] = nv
    return _best_value(dp, W, S)


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        N = nums[idx]
        W = nums[idx + 1]
        idx += 2
        if N == 0:
            out.append("0")
            continue
        ws = nums[idx:idx + 2 * N:2]
        vs = nums[idx + 1:idx + 2 * N + 1:2]
        idx += 2 * N
        if W >= max(ws):
            if sum(ws) <= W:
                out.append(str(sum(vs)))
                continue
        items = [(w, v) for w, v in zip(ws, vs) if w <= W and v]
        n = len(items)
        if n == 0:
            out.append("0")
            continue
        _g0 = itemgetter(0)
        _g1 = itemgetter(1)
        tw = sum(map(_g0, items))
        sv = sum(map(_g1, items))
        if tw <= W:
            out.append(str(sv))
            continue
        cc = n * (W + 1)
        cv = n * (sv + 1)
        if n <= 30 and (1 << (n // 2)) * 20 < min(cc, cv):
            ans = _mitm(items, W)
        elif cc <= cv:
            # SWAR when the packed int stays modest and there is real work
            B = (2 * sv).bit_length() + 1
            if cc >= 2000 and (W + 1) * B <= 1000000:
                ans = _dp_cap_swar(items, W, sv)
            else:
                ans = _dp_cap_map(items, W)
        else:
            ans = _dp_val(items, W, sv)
        out.append(str(ans))
    return ("\n".join(out) + "\n").encode()


def main():
    import os
    # Process driver (grade-local) passes the mounts as env vars;
    # the server mounts them at /input and /output directly.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
        name = names[0]
        with open(in_dir + "/" + name, "rb") as f:
            data = f.read()
        os.makedirs(out_dir, exist_ok=True)
        with open(out_dir + "/" + name[:-3] + ".out", "wb") as f:
            f.write(solve(data))
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
