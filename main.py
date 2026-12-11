import heapq
import os


def solve(data):
    # Header first: a lone vertex, or too few edges to connect, needs no parse.
    head = data.split(b"\n", 1)[0].split()
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    ints = list(map(int, data.split()))
    parent = [-1] * n  # root entries hold the negated component size
    total = 0
    taken = 0
    need = n - 1

    if m <= 8 * n and max(ints[4:4000:3]) < 1 << 20:
        # Small weights: sorting edge indices by weight (key extraction and
        # comparisons in C) beats building and sorting packed big ints,
        # whose many equal high parts make comparisons walk every limb.
        us = ints[2::3]
        vs = ints[3::3]
        ws = ints[4::3]
        for i in sorted(range(m), key=ws.__getitem__):
            ru = us[i]
            while parent[ru] >= 0:
                p = parent[ru]
                if parent[p] >= 0:
                    parent[ru] = parent[p]
                ru = p
            rv = vs[i]
            while parent[rv] >= 0:
                p = parent[rv]
                if parent[p] >= 0:
                    parent[rv] = parent[p]
                rv = p
            if ru != rv:
                if parent[ru] > parent[rv]:
                    ru, rv = rv, ru
                parent[ru] += parent[rv]
                parent[rv] = ru
                total += ws[i]
                taken += 1
                if taken == need:
                    return total
        return -1

    # Pack each edge into one int: weight in the high bits, then the two
    # endpoints (each below 2**16, since n <= 50000). Sorting these ints
    # sorts by weight; loops (u == v) are dropped by the union-find itself.
    it = iter(ints)
    next(it)
    next(it)
    edges = [w << 32 | u << 16 | v for u, v, w in zip(it, it, it)]
    if m > 8 * n:
        # Dense graph: the tree is found among the lightest few thousand
        # edges, so heapify (linear) and pop only until connected instead
        # of sorting every edge.
        heapq.heapify(edges)
        pop = heapq.heappop
        while edges:
            e = pop(edges)
            ru = (e >> 16) & 65535
            while parent[ru] >= 0:
                p = parent[ru]
                if parent[p] >= 0:
                    parent[ru] = parent[p]
                ru = p
            rv = e & 65535
            while parent[rv] >= 0:
                p = parent[rv]
                if parent[p] >= 0:
                    parent[rv] = parent[p]
                rv = p
            if ru != rv:
                if parent[ru] > parent[rv]:
                    ru, rv = rv, ru
                parent[ru] += parent[rv]
                parent[rv] = ru
                total += e >> 32
                taken += 1
                if taken == need:
                    return total
        return -1
    edges.sort()
    for e in edges:
        ru = (e >> 16) & 65535
        while parent[ru] >= 0:
            p = parent[ru]
            if parent[p] >= 0:
                parent[ru] = parent[p]
            ru = p
        rv = e & 65535
        while parent[rv] >= 0:
            p = parent[rv]
            if parent[p] >= 0:
                parent[rv] = parent[p]
            rv = p
        if ru != rv:
            if parent[ru] > parent[rv]:
                ru, rv = rv, ru
            parent[ru] += parent[rv]
            parent[rv] = ru
            total += e >> 32
            taken += 1
            if taken == need:
                return total
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    ans = solve(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write(str(ans) + "\n")


if __name__ == "__main__":
    main()
