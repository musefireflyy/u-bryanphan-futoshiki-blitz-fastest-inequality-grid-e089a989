import os
import sys


_STRUCTURE = {}


def _structure(n):
    # peers/units depend only on n; batches repeat sizes, so cache them
    cached = _STRUCTURE.get(n)
    if cached is None:
        peers = []
        for r in range(n):
            for c in range(n):
                p = [r * n + cc for cc in range(n) if cc != c]
                p += [rr * n + c for rr in range(n) if rr != r]
                peers.append(p)
        units = [[r * n + c for c in range(n)] for r in range(n)]
        units += [[r * n + c for r in range(n)] for c in range(n)]
        cached = (peers, units)
        _STRUCTURE[n] = cached
    return cached


def solve_puzzle(n, grid, ineq):
    cells = n * n
    full = (1 << (n + 1)) - 2  # bits 1..n
    # peers[i]: row+column neighbours; less[i]: cells that must be > i;
    # greater[i]: cells that must be < i
    peers, units = _structure(n)
    less = [[] for _ in range(cells)]
    greater = [[] for _ in range(cells)]
    for a, b in ineq:
        less[a].append(b)
        greater[b].append(a)

    # masks for trimming: below[v] = bits < v, above[v] = bits > v
    below = [0] * (n + 2)
    above = [0] * (n + 2)
    for v in range(1, n + 1):
        below[v] = (1 << v) - 2
        above[v] = full ^ ((1 << (v + 1)) - 2)

    def propagate(dom, stack):
        # queue-driven: stack holds cells whose domain just shrank
        inqueue = bytearray(cells)
        for i in stack:
            inqueue[i] = 1
        while True:
            while stack:
                i = stack.pop()
                inqueue[i] = 0
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:
                    # singleton: remove from peers
                    for j in peers[i]:
                        if dom[j] & d:
                            nd = dom[j] & ~d
                            if nd == 0:
                                return False
                            dom[j] = nd
                            if not inqueue[j]:
                                inqueue[j] = 1
                                stack.append(j)
                # inequality bounds through this cell
                lo = (d & -d).bit_length() - 1
                hi = d.bit_length() - 1
                for j in less[i]:  # i < j, so j > lo
                    nd = dom[j] & above[lo]
                    if nd != dom[j]:
                        if nd == 0:
                            return False
                        dom[j] = nd
                        if not inqueue[j]:
                            inqueue[j] = 1
                            stack.append(j)
                for j in greater[i]:  # j < i, so j < hi
                    nd = dom[j] & below[hi]
                    if nd != dom[j]:
                        if nd == 0:
                            return False
                        dom[j] = nd
                        if not inqueue[j]:
                            inqueue[j] = 1
                            stack.append(j)
            # hidden singles in rows/columns
            changed = False
            for unit in units:
                seen_once = 0
                seen_twice = 0
                for i in unit:
                    d = dom[i]
                    seen_twice |= seen_once & d
                    seen_once |= d
                if seen_once != full:
                    return False
                singles = seen_once & ~seen_twice
                if singles:
                    for i in unit:
                        hit = dom[i] & singles
                        if hit and dom[i] != hit:
                            if hit & (hit - 1):
                                return False
                            dom[i] = hit
                            changed = True
                            if not inqueue[i]:
                                inqueue[i] = 1
                                stack.append(i)
            if not changed:
                return True

    def search(dom):
        # MRV branch
        best = -1
        best_cnt = n + 1
        for i, d in enumerate(dom):
            cnt = d.bit_count()
            if cnt > 1 and cnt < best_cnt:
                best_cnt = cnt
                best = i
                if cnt == 2:
                    break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            if propagate(nd, [best]):
                res = search(nd)
                if res is not None:
                    return res
        return None

    dom = [full] * cells
    stack = []
    for i, v in enumerate(grid):
        if v:
            dom[i] = 1 << v
            stack.append(i)
    # seed inequality trimming even where no givens touch them
    for a, b in ineq:
        stack.append(a)
        stack.append(b)
    if not propagate(dom, stack):
        return None
    return search(dom)


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    it = iter(nums)
    t = next(it)
    out_lines = []
    for _ in range(t):
        n = next(it)
        k = next(it)
        grid = [next(it) for _ in range(n * n)]
        ineq = []
        for _ in range(k):
            r1 = next(it); c1 = next(it); r2 = next(it); c2 = next(it)
            ineq.append((r1 * n + c1, r2 * n + c2))
        dom = solve_puzzle(n, grid, ineq)
        for r in range(n):
            row = []
            for c in range(n):
                row.append(str(dom[r * n + c].bit_length() - 1))
            out_lines.append(" ".join(row))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = []
    if os.path.isdir(in_dir):
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            result = solve_batch(data)
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
                fh.write(result)
    else:
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.write(solve_batch(data))


if __name__ == "__main__":
    main()
