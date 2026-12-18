"""Futoshiki solver: bitmask domains, bound propagation, MRV search.

Each cell domain is a bitmask (bit v set means value v possible).
Propagation: singletons remove their value from row/column peers;
an inequality a < b trims a to values below max(b) and b to values
above min(a), repeatedly until stable. Search picks the smallest
domain larger than one (minimum remaining values). Reads /input/<id>.in,
writes solved grids to /output/<id>.out.
"""
import os
import sys
sys.setrecursionlimit(10000)


def solve_one(n, grid, ineq):
    size = n * n
    full = (1 << (n + 1)) - 2  # bits 1..n
    peers = []
    for i in range(size):
        r, c = divmod(i, n)
        p = [r * n + j for j in range(n) if j != c]
        p += [j * n + c for j in range(n) if j != r]
        peers.append(p)
    less = [[] for _ in range(size)]     # cells that must be greater
    greater = [[] for _ in range(size)]  # cells that must be smaller
    for a, b in ineq:
        less[a].append(b)
        greater[b].append(a)

    def propagate(dom):
        # Returns False on contradiction. Mutates dom.
        changed = True
        while changed:
            changed = False
            for i in range(size):
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:  # singleton
                    for p in peers[i]:
                        if dom[p] & d:
                            if dom[p] == d:
                                return False
                            dom[p] &= ~d
                            if dom[p] == 0:
                                return False
                            changed = True
                # i < j  =>  i <= max(j)-1, j >= min(i)+1
                for j in less[i]:
                    dj = dom[j]
                    if dj == 0:
                        return False
                    maxj = dj.bit_length() - 1
                    keep = (1 << maxj) - 2  # bits 1..maxj-1
                    if dom[i] & ~keep:
                        dom[i] &= keep
                        if dom[i] == 0:
                            return False
                        changed = True
                    mini = (dom[i] & -dom[i]).bit_length() - 1
                    keepj = full & ~((1 << (mini + 1)) - 1)  # bits > mini
                    if dom[j] & ~keepj:
                        dom[j] &= keepj
                        if dom[j] == 0:
                            return False
                        changed = True
        return True

    def search(dom):
        if not propagate(dom):
            return None
        # MRV: smallest domain with >1 candidate
        best = -1
        best_bits = 99
        for i in range(size):
            bits = bin(dom[i]).count("1")
            if 1 < bits < best_bits:
                best_bits = bits
                best = i
                if bits == 2:
                    break
        if best == -1:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nxt = dom[:]
            nxt[best] = bit
            got = search(nxt)
            if got is not None:
                return got
        return None

    dom = [full] * size
    for i, v in enumerate(grid):
        if v:
            dom[i] = 1 << v
    solved = search(dom)
    out = []
    for r in range(n):
        row = []
        for c in range(n):
            row.append(str(solved[r * n + c].bit_length() - 1))
        out.append(" ".join(row))
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = sorted(os.listdir(in_dir))[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))
    it = iter(nums)
    t = next(it)
    lines = []
    for _ in range(t):
        n = next(it)
        k = next(it)
        grid = [next(it) for _ in range(n * n)]
        ineq = []
        for _ in range(k):
            r1 = next(it); c1 = next(it); r2 = next(it); c2 = next(it)
            ineq.append((r1 * n + c1, r2 * n + c2))
        lines.extend(solve_one(n, grid, ineq))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
