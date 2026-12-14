# Minimum Vertex Cover: Fast Exact Graph Kernel

[![Minimum Vertex Cover](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![Rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/zhongkeliu001-ship-it/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd-a1/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![Reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/zhongkeliu001-ship-it/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd-a1/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Reads the batch from the only file in `/input` (`<id>.in`) and writes the
minimum vertex cover size of each graph, one per line, to
`/output/<id>.out`. Run as `python3 -P -s main.py` (Python 3.13,
standard library only).

## Algorithm

Adjacency is stored as Python integer bitmasks. Each graph is split into
connected components, and each component is solved exactly:

- **Bipartite components** (trees, grids, crowns, complete bipartite
  graphs, ...): by Koenig's theorem the minimum vertex cover equals a
  maximum matching, found with Kuhn's augmenting-path algorithm after a
  bitset two-colouring.
- **General components**: minimum vertex cover = `size - alpha`, where
  `alpha` is the maximum independent set size, i.e. the maximum clique
  of the complement graph. That is computed with a bitset
  branch-and-bound (Tomita-style BBMC): the candidate set is greedily
  coloured (a colour class in the complement is a clique of the original
  graph, so colour numbers bound the achievable independent set), and
  vertices are branched on in decreasing colour order, pruning whenever
  `depth + colour` cannot beat the incumbent.

Duplicate and reversed edge lines collapse naturally in the bitmasks;
isolated vertices never enter a component. Output is deterministic.

## Verification

- All three kit examples (`ex1-brief`, `ex2-edges`, `p1-practice`)
  reproduce the reference outputs exactly.
- 800 random small graphs (n <= 16, densities 0-1, including bipartite
  instances) match brute-force enumeration.
- Stress: 64 graphs of 40 vertices each — random 3-regular ~0.09 s,
  6/7/10/13-regular 0.03-0.07 s, G(40, p) for p = 0.2/0.3/0.44/0.6
  0.01-0.04 s, planted-cover and circulant batches under 0.02 s
  (solver time, local machine); end-to-end including interpreter start
  and file I/O about 0.11 s for the 3-regular batch.
