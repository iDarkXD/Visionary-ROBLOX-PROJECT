"""What one steps on and what stops one in the rock of the quarry and of its mine, in blocks: its skin is a mesh, and a mesh of a cave cannot be
trusted to collide as it looks. From the same field the skin came from. Also the water of the lakes, in cells of the terrain."""

import math

import numpy as np

import lake
import mine
import pit
import plan
from field import Way

TOL = 0.45  # Studs between a floor and its block.


def fit(p):
    a = np.column_stack([p[:, 0], p[:, 1], np.ones(len(p))])
    q, *_ = np.linalg.lstsq(a, p[:, 2], rcond=None)
    return q, abs(a @ q - p[:, 2]).max()


def plate(x0, y0, x1, y1, q, thick):
    """A block whose top is the plane z = q0 x + q1 y + q2 over that rectangle."""
    a, b, c = q
    n = np.array((-a, -b, 1.0))
    n /= np.linalg.norm(n)
    u = np.array((1.0, 0, a))
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    size = ((x1 - x0) * math.hypot(1, a) + 0.1, (y1 - y0) * math.hypot(1, b) + 0.1, thick)
    return np.array((x, y, a * x + b * y + c)) - n * thick / 2, np.column_stack([u, v, n]), size


def floors(f, axes, keep):
    """Blocks under each place where there is rock below and air over it."""
    xs, ys, zs = axes
    step = float(xs[1] - xs[0])
    here = (f[:, :, :-1] > 0) & (f[:, :, 1:] <= 0)
    i, j, k = np.nonzero(here)
    a, b = f[i, j, k], f[i, j, k + 1]
    z = zs[k] + (zs[1] - zs[0]) * a / (a - b)
    ok = keep(xs[i], ys[j], z)
    # Room for a leg over it: what is less is a crack.
    tall = np.minimum(k + 3, f.shape[2] - 1)
    ok &= f[i, j, tall] <= 0
    i, j, z = i[ok], j[ok], z[ok]
    out, BIG = [], 16
    groups = {}
    for n, key in enumerate(zip((i // BIG).tolist(), (j // BIG).tolist())):
        groups.setdefault(key, []).append(n)

    def cut(cells, i0, j0, size):
        """cells: {(i, j): z}, of one sheet."""
        if not cells:
            return
        ks = np.array([(a, b, q) for (a, b), q in cells.items()], float)
        a0, b0, a1, b1 = ks[:, 0].min(), ks[:, 1].min(), ks[:, 0].max(), ks[:, 1].max()
        if len(cells) == (a1 - a0 + 1) * (b1 - b0 + 1):
            p = np.column_stack([xs[0] + ks[:, 0] * step, ys[0] + ks[:, 1] * step, ks[:, 2]])
            if len(cells) >= 3 and a1 > a0 and b1 > b0:
                q, bad = fit(p)
            else:
                q, bad = (0.0, 0.0, float(p[:, 2].mean())), np.ptp(p[:, 2]) / 2
            if bad < TOL or len(cells) == 1:
                out.append(plate(p[:, 0].min() - step / 2, p[:, 1].min() - step / 2, p[:, 0].max() + step / 2, p[:, 1].max() + step / 2, q, 1.0 if len(cells) > 4 else 2.4))
                return
        half = size // 2
        parts = {}
        for (a, b), q in cells.items():
            parts.setdefault((a >= i0 + half, b >= j0 + half), {})[a, b] = q
        for (u, v), some in parts.items():
            cut(some, i0 + half * u, j0 + half * v, half)

    for (gi, gj), ns in groups.items():
        cells = {}
        for n in ns:
            cells.setdefault((int(i[n]), int(j[n])), []).append(float(z[n]))
        left = {(a, b, q) for (a, b), qs in cells.items() for q in qs}
        while left:  # Sheet by sheet: a gallery may go over another.
            start = left.pop()
            sheet, todo = {start[:2]: start[2]}, [start]
            while todo:
                a, b, q = todo.pop()
                for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (a + da, b + db) in sheet:
                        continue
                    for r in cells.get((a + da, b + db), ()):
                        if abs(r - q) < 1.3 and (a + da, b + db, r) in left:
                            left.discard((a + da, b + db, r))
                            sheet[a + da, b + db] = r
                            todo.append((a + da, b + db, r))
                            break
            cut(sheet, gi * BIG, gj * BIG, BIG)
    return out


def walls(f, axes, keep):
    """The rock beside and over the air, in cubes of two steps joined in long blocks."""
    xs, ys, zs = axes
    n = [q // 2 for q in f.shape]
    g = f[: n[0] * 2, : n[1] * 2, : n[2] * 2].reshape(n[0], 2, n[1], 2, n[2], 2)
    full = (g > 0).sum((1, 3, 5)) >= 5
    air = ~full
    near = np.zeros_like(full)
    for axis in (0, 1):
        for s in (1, -1):
            moved = np.roll(air, s, axis)
            edge = [slice(None)] * 3
            edge[axis] = 0 if s == 1 else -1
            moved[tuple(edge)] = False
            near |= moved
    under = np.zeros_like(full)  # A roof: air below.
    under[:, :, 1:] = air[:, :, :-1]
    top = np.zeros_like(full)  # Its upper side is a floor: that is of floors().
    top[:, :, :-1] = air[:, :, 1:]
    skin = full & (near | under) & ~top
    ci = [a[: m * 2].reshape(m, 2).mean(1) for a, m in zip((xs, ys, zs), n)]
    x, y, z = np.meshgrid(*ci, indexing="ij")
    skin &= keep(x, y, z)
    d = [2 * float(a[1] - a[0]) for a in (xs, ys, zs)]
    out, left = [], skin.copy()
    for a, b, c in np.argwhere(skin):
        if not left[a, b, c]:
            continue
        e = c
        while e + 1 < n[2] and left[a, b, e + 1]:
            e += 1
        a1 = a
        while a1 + 1 < n[0] and left[a1 + 1, b, c : e + 1].all():
            a1 += 1
        b1 = b
        while b1 + 1 < n[1] and left[a : a1 + 1, b1 + 1, c : e + 1].all():
            b1 += 1
        left[a : a1 + 1, b : b1 + 1, c : e + 1] = False
        low = [ci[0][a] - d[0] / 2, ci[1][b] - d[1] / 2, ci[2][c] - d[2] / 2]
        high = [ci[0][a1] + d[0] / 2, ci[1][b1] + d[1] / 2, ci[2][e] + d[2] / 2]
        out.append(((np.array(low) + high) / 2, np.eye(3), np.array(high) - low))
    return out


def lakes(f, axes, tunnel):
    """Boxes of water, over the cells of the terrain (4 studs): where there is air under the level of each lake, and a cell more into the rock."""
    xs, ys, zs = axes
    x, y = np.meshgrid(xs, ys, indexing="ij")
    out = []
    basins = [(plan.LAKE[0], plan.LAKE[1], plan.LAKE[2])] + [(plan.ROOMS[n][0], plan.ROOMS[n][1], plan.WATER) for n in plan.SHORES]
    spots = [(np.hypot((x - m[0]) / r[0], (y - m[1]) / r[1]) < 1.45, level) for m, r, level in basins]
    p = tunnel.p
    near = np.full(x.shape, 1e9)
    for a, b in zip(p, p[1:]):
        d = b[:2] - a[:2]
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1)
        near = np.minimum(near, np.hypot(x - a[0] - d[0] * t, y - a[1] - d[1] * t))
    spots.append((near < 9, plan.WATER))
    for spot, level in spots:
        wet = (f <= 0) & spot[:, :, None] & (zs[None, None, :] < level)
        i, j, k = np.nonzero(wet)
        cells = {}
        for a, b, z in zip(np.floor(xs[i] / 4).astype(int).tolist(), np.floor(ys[j] / 4).astype(int).tolist(), zs[k].tolist()):
            cells[a, b] = min(cells.get((a, b), 1e9), z)
        wide = dict(cells)
        for (a, b), z in cells.items():
            for da in (-1, 0, 1):
                for db in (-1, 0, 1):
                    wide[a + da, b + db] = min(wide.get((a + da, b + db), 1e9), z)
        for (a, b), z in wide.items():
            low = math.floor(z / 4) * 4
            out.append(((a * 4 + 2, b * 4 + 2, (low + level) / 2), (4, 4, level - low)))
    # In rows, to fill them at once.
    rows = {}
    for (a, b, c), (_, _, h) in out:
        rows.setdefault((b, round(c, 3), round(h, 3)), set()).add(a)
    joined = []
    for (b, c, h), some in rows.items():
        some = sorted(some)
        start = last = some[0]
        for a in some[1:] + [1e9]:
            if a != last + 4:
                joined.append((((start + last) / 2, b, c), (last - start + 4, 4, h)))
                start = a
            last = a
    return joined


def make(store):
    px, py = plan.PORTAL

    def of_pit(x, y, z):
        return (np.hypot(x, y) < plan.EDGE) & ~((x < px - 9) & (abs(y - py) < 12) & (z < -60))

    def of_mine(x, y, z):
        return (x < mine.START) | (z < -100) | (y > 100)

    f, axes = store.pit
    out = floors(f, axes, of_pit)
    print("pit floors", len(out), flush=True)
    out += walls(f, axes, of_pit)
    print("and walls", len(out), flush=True)
    f, axes = store.mine
    some = floors(f, axes, of_mine)
    print("mine floors", len(some), flush=True)
    more = walls(f, axes, of_mine)
    print("mine walls", len(more), flush=True)
    wet = lakes(f, axes, Way(plan.WAYS["Sifon"][0]))
    print("water", len(wet), flush=True)
    return out + some + more, wet
