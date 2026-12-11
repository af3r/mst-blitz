# Minimum Spanning Tree Blitz: fastest exact MST solver.
#
# Reads one undirected weighted graph from <input>/<id>.in (the only file in
# <input>) and writes one line to <output>/<id>.out: the total weight of a
# minimum spanning tree, or -1 when the graph is not connected. A single
# vertex is connected and answers 0. If <input> holds no .in file (e.g. the
# listing's free-sample check), reads stdin and writes stdout instead.
#
# <input> and <output> come from the sandbox contract's mount variables
# MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR (in a container they are /input
# and /output; on the process driver they are the host directories the
# grader staged the case in), falling back to /input and /output when the
# variables are unset. Reading the literal /input path alone breaks under
# the process driver, where /input is not the staged case directory.
#
# Input format (guaranteed by the rules): first line "n m", then m lines
# "u v w" with 0 <= u, v < n <= 50,000, 0 <= m <= 100,000 and
# 0 <= w < 2^62, plain decimal with no sign or leading zero, single
# spaces, LF line ends. Loops and repeated edges occur; equal weights are
# common. The answer can pass 2^63, so all arithmetic is exact Python int.
#
# Python 3.13, standard library only, no network.
#
# Speed design (Kruskal either way; the scan stops as soon as n - 1 edges
# are taken, so a dense graph never looks at its heaviest edges):
#   * Parsing dominates, so large inputs are parsed with the C JSON
#     scanner: the guaranteed format is already a comma-separated list of
#     plain decimal integers once spaces and newlines become commas, and
#     json.loads on that is roughly twice as fast as split + map(int).
#     Small inputs keep split + map(int) and skip the json import, whose
#     cost would swamp a small case. Both give exact Python ints.
#   * Sparse graphs (m <= 1.3 n, where the scan examines nearly every
#     edge anyway) pack each edge into one int, (w << 32) | (u << 16) | v
#     (u, v < 50,000 < 2^16), so ordering by weight is a single C-level
#     sort of plain ints and the scan loop only shifts and masks.
#   * Denser graphs sort edge indexes by weight instead
#     (sorted(range(m), key=weights.__getitem__)): no per-edge packing
#     loop over edges the scan will never reach, which wins when the
#     tree completes long before the heaviest edges.
#   * Union-find with union by size and path halving, inlined in both
#     scan loops (hence the duplicated loop body), with a fast path for
#     vertices that are already roots. Loops need no special case: both
#     ends find the same root and the edge is skipped.

import os
import sys

# Maps the two separators of the guaranteed input format to commas, so a
# large input becomes a JSON array of integers after wrapping in brackets.
_TO_COMMAS = bytes.maketrans(b" \n", b",,")


def solve(data):
    """Return the MST total weight (or -1) for one graph given as bytes."""
    # The header alone settles trivial cases without parsing every edge.
    nl = data.find(b"\n")
    head = (data if nl < 0 else data[:nl]).split()
    n = int(head[0])
    if n == 1:
        return 0
    m = int(head[1])
    if m < n - 1:
        return -1

    if len(data) > 200000:
        from json import loads

        nums = loads(b"[" + data.rstrip().translate(_TO_COMMAS) + b"]")
    else:
        nums = list(map(int, data.split()))

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1

    if m * 10 <= n * 13:
        # Sparse: pack every edge into one int and sort those.
        it = iter(nums)
        next(it)
        next(it)
        edges = [(w << 32) | (u << 16) | v for u, v, w in zip(it, it, it)]
        edges.sort()
        par = parent
        siz = size
        for e in edges:
            u = (e >> 16) & 65535
            v = e & 65535
            ru = par[u]
            if ru != u:
                while par[ru] != ru:
                    par[ru] = par[par[ru]]
                    ru = par[ru]
                par[u] = ru
            rv = par[v]
            if rv != v:
                while par[rv] != rv:
                    par[rv] = par[par[rv]]
                    rv = par[rv]
                par[v] = rv
            if ru == rv:
                continue
            if siz[ru] < siz[rv]:
                ru, rv = rv, ru
            par[rv] = ru
            siz[ru] += siz[rv]
            total += e >> 32
            taken += 1
            if taken == need:
                break
    else:
        # Denser: sort edge indexes by weight; endpoints stay in nums.
        weights = nums[4::3]
        order = sorted(range(m), key=weights.__getitem__)
        par = parent
        siz = size
        for i in order:
            j = 3 * i + 2
            u = nums[j]
            v = nums[j + 1]
            ru = par[u]
            if ru != u:
                while par[ru] != ru:
                    par[ru] = par[par[ru]]
                    ru = par[ru]
                par[u] = ru
            rv = par[v]
            if rv != v:
                while par[rv] != rv:
                    par[rv] = par[par[rv]]
                    rv = par[rv]
                par[v] = rv
            if ru == rv:
                continue
            if siz[ru] < siz[rv]:
                ru, rv = rv, ru
            par[rv] = ru
            siz[ru] += siz[rv]
            total += weights[i]
            taken += 1
            if taken == need:
                break

    return total if taken == need else -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    in_name = None
    try:
        for name in os.listdir(in_dir):
            if name.endswith(".in"):
                in_name = name
                break
    except OSError:
        in_name = None
    if in_name is not None:
        with open(in_dir + "/" + in_name, "rb") as f:
            data = f.read()
        result = solve(data)
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError:
            pass
        with open(out_dir + "/" + in_name[:-3] + ".out", "w") as f:
            f.write(str(result))
            f.write("\n")
    else:
        data = sys.stdin.buffer.read()
        if data:
            sys.stdout.write(str(solve(data)))
            sys.stdout.write("\n")


if __name__ == "__main__":
    main()
