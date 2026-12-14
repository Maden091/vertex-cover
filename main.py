"""Exact minimum vertex cover for a batch of graphs.

A minimum cover is the complement of a maximum independent set, and an
independent set in a graph is a clique in its complement. Each connected
component is therefore handed to a branch-and-bound maximum-clique search
(bitmask adjacency, greedy colouring bounds, greedy clique as the seed).
"""

import os
import sys


def colour_order(adj, cand):
    """Greedily colour the candidate set; return vertices + colour bounds."""
    order, bound, colour, left = [], [], 0, cand
    while left:
        colour += 1
        free = left
        while free:
            bit = free & -free
            v = bit.bit_length() - 1
            order.append(v)
            bound.append(colour)
            left &= ~bit
            free &= ~bit & ~adj[v]
    return order, bound


def largest_clique(adj, verts):
    """Size of a biggest clique inside `verts` (adj[v] = neighbour mask)."""
    full = 0
    for v in verts:
        full |= 1 << v
    # Greedy seed: repeatedly keep the least-connected candidate's neighbours.
    cand, best = full, 0
    while cand:
        pick = min(
            (v for v in verts if cand >> v & 1),
            key=lambda v: (adj[v] & cand).bit_count(),
        )
        best += 1
        cand &= adj[pick]

    def search(depth, cand):
        nonlocal best
        order, bound = colour_order(adj, cand)
        for idx in range(len(order) - 1, -1, -1):
            if depth + bound[idx] <= best:
                return
            v = order[idx]
            deeper = cand & adj[v]
            if deeper:
                search(depth + 1, deeper)
            elif depth + 1 > best:
                best = depth + 1
            cand &= ~(1 << v)

    if full:
        search(0, full)
    return best


def components(n, adj):
    """Yield each connected component that contains at least one edge."""
    unseen = set(range(n))
    while unseen:
        start = unseen.pop()
        if not adj[start]:
            continue
        comp, stack = [start], [start]
        while stack:
            v = stack.pop()
            nbrs = adj[v]
            while nbrs:
                bit = nbrs & -nbrs
                u = bit.bit_length() - 1
                if u in unseen:
                    unseen.discard(u)
                    comp.append(u)
                    stack.append(u)
                nbrs &= ~bit
        yield comp


def cover_size(n, adj):
    total = 0
    for comp in components(n, adj):
        if len(comp) == 2:
            total += 1
            continue
        mask = 0
        for v in comp:
            mask |= 1 << v
        complement = [0] * n
        for v in comp:
            complement[v] = mask & ~adj[v] & ~(1 << v)
        total += len(comp) - largest_clique(complement, comp)
    return total


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos, answers = 1, []
    for _ in range(nums[0]):
        n, m = nums[pos], nums[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u, v = nums[pos], nums[pos + 1]
            pos += 2
            if u != v:
                adj[u] |= 1 << v
                adj[v] |= 1 << u
        answers.append(str(cover_size(n, adj)))
    return "\n".join(answers) + "\n"


def main():
    names = os.listdir("/input") if os.path.isdir("/input") else []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            result = solve(fh.read())
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open("/output/" + out_name, "w", encoding="ascii") as fh:
            fh.write(result)
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
