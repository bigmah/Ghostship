"""Which corner of a collision triangle comes first.

The game keeps floors in a list sorted by the height of each triangle's FIRST corner and takes the first one that Mario is over, not the
highest. If a sloping floor starts with a high corner and passes under another floor, Mario sinks through the upper floor onto it (ceilings:
the same upside down). Turning a triangle's corners round changes its place in the list and nothing else, so pick the corner that hides the
least: the highest one, then change those that still hide something."""
from collections import defaultdict

import numpy as np

STEP = 16


def _pairs(tris, sign):
    """{(over, under): number of grid points}; sign -1 looks at ceilings from below."""
    cells, heights, owner = [], [], []
    for i, (a, b, c) in tris.items():
        lo, hi = np.min((a, b, c), 0), np.max((a, b, c), 0)
        gx, gz = np.meshgrid(np.arange(-(-lo[0] // STEP), hi[0] // STEP + 1), np.arange(-(-lo[2] // STEP), hi[2] // STEP + 1))
        gx, gz = gx.ravel(), gz.ravel()
        x, z = gx * STEP, gz * STEP
        inside = np.ones(len(x), bool)
        for p, q in ((a, b), (b, c), (c, a)):
            inside &= sign * ((p[2] - z) * (q[0] - p[0]) - (p[0] - x) * (q[2] - p[2])) >= 0
        if not inside.any():
            continue
        n = np.cross(np.subtract(b, a), np.subtract(c, a))
        x, z = x[inside], z[inside]
        cells.append((gx[inside] + 4096) * 8192 + gz[inside] + 4096)
        heights.append(sign * (a[1] - ((x - a[0]) * n[0] + (z - a[2]) * n[2]) / n[1]))
        owner.append(np.full(len(x), i))
    found = defaultdict(int)
    if not cells:
        return found
    cells, heights, owner = map(np.concatenate, (cells, heights, owner))
    order = np.lexsort((-heights, cells))
    cells, heights, owner = cells[order], heights[order], owner[order]
    for d in range(1, len(cells)):
        same = cells[d:] == cells[:-d]
        if not same.any():
            break
        m = same & (heights[:-d] - heights[d:] > 1.5)
        for pair in zip(owner[:-d][m].tolist(), owner[d:][m].tolist()):
            found[pair] += 1
    return found


def first_corners(tris):
    """tris: [(a, b, c) integer points] in the order of loading -> (index of the first corner for each, points still hidden)"""
    first, left = [0] * len(tris), 0
    ny = [float(np.cross(np.subtract(b, a), np.subtract(c, a))[1] / (np.linalg.norm(np.cross(np.subtract(b, a), np.subtract(c, a))) or 1)) for a, b, c in tris]
    for sign in (1, -1):
        part = {i: t for i, t in enumerate(tris) if ny[i] * sign > 0.01}
        pairs, near = _pairs(part, sign), defaultdict(list)
        for i, t in part.items():
            first[i] = max(range(3), key=lambda k: sign * t[k][1])
        for (u, l), n in pairs.items():
            near[u].append((u, l, n))
            near[l].append((u, l, n))

        def rank(i, k=None):
            return sign * tris[i][first[i] if k is None else k][1], -i

        def hidden(i, k):
            return sum(n for u, l, n in near[i] if (rank(u, k if u == i else None) < rank(l, k if l == i else None)))
        for _ in range(12):
            changed = False
            for i in near:
                cost = [hidden(i, k) for k in range(3)]
                if min(cost) < cost[first[i]]:
                    first[i], changed = cost.index(min(cost)), True
            if not changed:
                break
        left += sum(n for (u, l), n in pairs.items() if rank(u) < rank(l))
    return first, left
