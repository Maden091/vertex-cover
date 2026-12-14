import os
import sys


def max_clique(adj, verts):
    """Size of a largest clique among verts; adj[v] is a neighbour bitmask."""
    best = [0]

    def colour_sort(p):
        order = []
        bounds = []
        colour = 0
        rest = p
        while rest:
            colour += 1
            avail = rest
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                order.append(v)
                bounds.append(colour)
                rest &= ~lsb
                avail &= ~lsb
                avail &= ~adj[v]
        return order, bounds

    def expand(size, p):
        order, bounds = colour_sort(p)
        for idx in range(len(order) - 1, -1, -1):
            if size + bounds[idx] <= best[0]:
                return
            v = order[idx]
            new_p = p & adj[v]
            if new_p:
                expand(size + 1, new_p)
            elif size + 1 > best[0]:
                best[0] = size + 1
            p &= ~(1 << v)

    mask = 0
    for v in verts:
        mask |= 1 << v
    # Seed the bound with a greedy clique so weak branches prune early.
    cand = mask
    seed = 0
    while cand:
        pick = min(
            (v for v in verts if cand >> v & 1),
            key=lambda v: (adj[v] & cand).bit_count(),
        )
        seed += 1
        cand &= adj[pick]
    best[0] = seed
    if mask:
        expand(0, mask)
    return best[0]


def cover_size(n, adj):
    """Minimum vertex cover = n - size of a maximum independent set.

    A maximum independent set of the graph is a maximum clique of its
    complement, so each connected component is solved that way.
    """
    seen = [False] * n
    total = 0
    for start in range(n):
        if seen[start] or not adj[start]:
            seen[start] = True
            continue
        comp = []
        stack = [start]
        seen[start] = True
        while stack:
            v = stack.pop()
            comp.append(v)
            nxt = adj[v]
            while nxt:
                lsb = nxt & -nxt
                u = lsb.bit_length() - 1
                if not seen[u]:
                    seen[u] = True
                    stack.append(u)
                nxt &= ~lsb
        if len(comp) == 2:
            total += 1
            continue
        comp_mask = 0
        for v in comp:
            comp_mask |= 1 << v
        complement = [0] * n
        for v in comp:
            complement[v] = comp_mask & ~adj[v] & ~(1 << v)
        total += len(comp) - max_clique(complement, comp)
    return total


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    answers = []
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
