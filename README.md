# Minimum Spanning Tree Blitz: Fastest Solver

![make.fun competition](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)
![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/af3r/mst-blitz/rank.svg)
![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/af3r/mst-blitz/reward.svg)

An entry for [Minimum Spanning Tree Blitz: Fastest Solver Wins](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) on make.fun
(also listed at https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa).

`main.py` (Python 3.13, standard library only, no network) reads one
undirected weighted graph from `<input>/<id>.in` — the input directory is
taken from the sandbox's `MAKEFUN_INPUT_DIR`, falling back to `/input` —
and writes one line to `<output>/<id>.out` (`MAKEFUN_OUTPUT_DIR`, falling
back to `/output`): the exact total weight of a minimum spanning tree, or
`-1` when the graph is not connected. If no `.in` file is present it reads
stdin and writes stdout, so the listing's free-sample check works too.

Input format: first line `n m`, then `m` lines `u v w`. Bounds:
1 ≤ n ≤ 50,000, 0 ≤ m ≤ 100,000, 0 ≤ w < 2^62. Loops and repeated edges
occur, and the answer can pass 2^63, so all arithmetic is exact Python
`int`.

How it is fast (Kruskal's algorithm either way, stopping as soon as the
tree is complete):

- Parsing dominates, so large inputs go through the C JSON scanner: the
  guaranteed format is already a comma-separated list of plain decimal
  integers once spaces and newlines become commas, and `json.loads` on
  that is roughly twice as fast as `split` + `map(int)`. Small inputs
  keep `split` + `map(int)` and skip the `json` import.
- Sparse graphs (`m <= 1.3 n`) pack each edge into a single integer
  `(w << 32) | (u << 16) | v`, so ordering by weight is one C-level sort
  of plain ints.
- Denser graphs sort edge indexes by weight
  (`sorted(range(m), key=weights.__getitem__)`), avoiding a packing loop
  over edges the scan never reaches.
- Union-find with union by size and path halving, inlined in the scan
  loop with a fast path for vertices that are already roots.

Local results (this machine, Python 3.12; the grader runs Python 3.13):
all 7 public examples reproduce the reference outputs byte for byte; the
practice case (17,600 vertices, 50,600 edges) solves in ~90 ms in-process
against its 1.5 s cap.

Licensed under the MIT License.
