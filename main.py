#!/usr/bin/env python3
"""Futoshiki batch solver."""
import os
import sys


def solve_puzzle(n, grid_vals, ineqs):
    nc = n * n
    full = (1 << n) - 1
    masks = [full] * nc
    for i, v in enumerate(grid_vals):
        if v:
            masks[i] = 1 << (v - 1)
    # peers: row and column cells
    peers = [[] for _ in range(nc)]
    for r in range(n):
        for c in range(n):
            i = r * n + c
            peers[i] = [r * n + j for j in range(n) if j != c] + [j * n + c for j in range(n) if j != r]
    # inequalities: (smaller, larger)
    cons = []
    for r1, c1, r2, c2 in ineqs:
        a = r1 * n + c1
        b = r2 * n + c2
        cons.append((a, b))
        for i in (0, 1):
            pass
    # bound helper
    def lo(m):
        return (m & -m).bit_length()
    def hi(m):
        return m.bit_length()

    def propagate(ms):
        changed = True
        while changed:
            changed = False
            for i in range(nc):
                m = ms[i]
                if m == 0:
                    return False
                if m & (m - 1) == 0:
                    for p in peers[i]:
                        pm = ms[p]
                        if pm & m:
                            pm &= ~m
                            if pm == 0:
                                return False
                            ms[p] = pm
                            changed = True
            for a, b in cons:
                ma = ms[a]
                mb = ms[b]
                if ma == 0 or mb == 0:
                    return False
                # a < b: a must be below max(b), b above min(a)
                hb = mb.bit_length()
                allow_a = (1 << (hb - 1)) - 1 if hb > 1 else 0
                na = ma & allow_a
                if na != ma:
                    if na == 0:
                        return False
                    ms[a] = ma = na
                    changed = True
                la = (ma & -ma).bit_length()
                allow_b = full & ~((1 << la) - 1)
                nb = mb & allow_b
                if nb != mb:
                    if nb == 0:
                        return False
                    ms[b] = nb
                    changed = True
        return True

    def search(ms):
        if not propagate(ms):
            return None
        # choose cell with fewest values > 1
        best = -1
        bestc = 99
        for i, m in enumerate(ms):
            c = m.bit_count()
            if 1 < c < bestc:
                bestc = c
                best = i
                if c == 2:
                    break
        if best < 0:
            return ms
        m = ms[best]
        while m:
            bit = m & -m
            m ^= bit
            nm = ms[:]
            nm[best] = bit
            res = search(nm)
            if res is not None:
                return res
        return None

    res = search(masks)
    return [[res[r * n + c].bit_length() for c in range(n)] for r in range(n)]


def main():
    inp_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    data = None
    try:
        names = [x for x in os.listdir(inp_dir) if x.endswith(".in")]
    except OSError:
        names = None
    if names:
        name = sorted(names)[0]
        with open(os.path.join(inp_dir, name)) as f:
            data = f.read()
        out_path = os.path.join(out_dir, name[:-3] + ".out")
    else:
        out_path = None
    if data is None:
        data = sys.stdin.read()
    toks = list(map(int, data.split()))
    pos = 0
    t = toks[pos]
    pos += 1
    out = []
    for _ in range(t):
        n = toks[pos]
        k = toks[pos + 1]
        pos += 2
        vals = toks[pos:pos + n * n]
        pos += n * n
        ineqs = []
        for _ in range(k):
            ineqs.append(tuple(toks[pos:pos + 4]))
            pos += 4
        sol = solve_puzzle(n, vals, ineqs)
        for row in sol:
            out.append(" ".join(map(str, row)))
    text = "\n".join(out) + "\n"
    if out_path is not None:
        with open(out_path, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
