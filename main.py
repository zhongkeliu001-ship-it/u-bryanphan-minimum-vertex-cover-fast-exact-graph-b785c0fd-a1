"""Minimum vertex cover size for a batch of graphs (N <= 40).

Exact kernel: component split, Koenig matching for bipartite parts, and
bitset branch-and-bound (complement maximum clique) for the rest.

Reads the only file in /input (<id>.in) and writes one answer per graph
to /output/<id>.out.

Method, per connected component:
  * bipartite component -> Koenig's theorem: cover = maximum matching
    (Kuhn's augmenting-path algorithm);
  * otherwise -> cover = size - alpha, where alpha (maximum independent
    set) is the maximum clique of the complement graph, found with a
    bitset branch-and-bound (Tomita-style BBMC): greedy colouring of the
    candidate set gives the upper bound, vertices are branched on in
    decreasing colour order.  Adjacency is held in Python int bitmasks.
"""

import os
import sys

sys.setrecursionlimit(10000)


def alpha_bbmc(adj, comp):
    """Maximum independent set size of the component given by mask `comp`.

    Runs a maximum-clique search on the complement graph restricted to
    `comp`, keeping original vertex labels in the bitmasks.
    """
    # Complement adjacency within the component.
    cadj = [0] * 40
    m = comp
    while m:
        b = m & -m
        v = b.bit_length() - 1
        cadj[v] = comp & ~adj[v] & ~b
        m ^= b
    best = [0]

    def expand(cand, depth):
        # Greedy colouring of cand (in the complement graph): a colour
        # class is a clique of the original graph, so the colour number
        # bounds how many more independent vertices cand can contribute.
        order = []  # entries pack (colour << 6) | vertex
        colour = 0
        p = cand
        while p:
            colour += 1
            avail = p
            base = colour << 6
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                order.append(base | v)
                p ^= lsb
                avail &= ~(cadj[v] | lsb)
        rest = cand
        for i in range(len(order) - 1, -1, -1):
            e = order[i]
            if depth + (e >> 6) <= best[0]:
                return
            v = e & 63
            new_cand = rest & cadj[v]
            if new_cand:
                expand(new_cand, depth + 1)
            elif depth + 1 > best[0]:
                best[0] = depth + 1
            rest ^= 1 << v

    expand(comp, 0)
    return best[0]


def bipartite_cover(adj, comp):
    """Minimum vertex cover of a bipartite component, or -1 if the
    component is not bipartite."""
    # Two-colour by bitset BFS from the lowest vertex.
    start = comp & -comp
    side_a = start
    side_b = 0
    frontier = start
    seen = start
    while frontier:
        nb = 0
        f = frontier
        while f:
            b = f & -f
            nb |= adj[b.bit_length() - 1]
            f ^= b
        nb &= comp
        if frontier & side_a:
            # neighbours of A must lie in B
            if nb & side_a:
                return -1
            new = nb & ~seen
            side_b |= new
        else:
            if nb & side_b:
                return -1
            new = nb & ~seen
            side_a |= new
        seen |= new
        frontier = new
    # Maximum matching (Kuhn) from side A to side B.
    match_b = [-1] * 40

    def augment(u, visited):
        nb = adj[u] & comp
        while nb:
            b = nb & -nb
            w = b.bit_length() - 1
            nb ^= b
            if visited[w]:
                continue
            visited[w] = True
            if match_b[w] < 0 or augment(match_b[w], visited):
                match_b[w] = u
                return True
        return False

    matching = 0
    m = side_a
    while m:
        b = m & -m
        if augment(b.bit_length() - 1, [False] * 40):
            matching += 1
        m ^= b
    return matching


def cover_size(adj, n):
    """Minimum vertex cover size of the graph with adjacency bitmasks."""
    remaining = 0
    for v in range(n):
        if adj[v]:
            remaining |= 1 << v
    total = 0
    while remaining:
        # Extract one connected component by bitset flood fill.
        seed = remaining & -remaining
        comp = seed
        frontier = seed
        remaining ^= seed
        while frontier:
            nb = 0
            f = frontier
            while f:
                b = f & -f
                nb |= adj[b.bit_length() - 1]
                f ^= b
            nb &= remaining
            comp |= nb
            remaining &= ~nb
            frontier = nb
        size = comp.bit_count()
        if size == 2:
            total += 1
            continue
        bip = bipartite_cover(adj, comp)
        if bip >= 0:
            total += bip
        else:
            total += size - alpha_bbmc(adj, comp)
    return total


def main():
    names = os.listdir("/input")
    name = names[0]
    with open(os.path.join("/input", name), "rb") as fh:
        nums = list(map(int, fh.read().split()))
    it = iter(nums)
    t = next(it)
    answers = []
    for _ in range(t):
        n = next(it)
        m = next(it)
        adj = [0] * n
        for _ in range(m):
            u = next(it)
            v = next(it)
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        answers.append(str(cover_size(adj, n)))
    os.makedirs("/output", exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join("/output", out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
