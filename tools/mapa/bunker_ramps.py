"""What is walked on, in the solid blocks of the bunker: bunker_ramps.py solids.json [out.json], or tidy(blocks).

In the game a flight has a ramp that is not seen, because its steps are too high to climb, and a grate is one block. What
bunker_solids.py takes from the meshes are the steps and the bars, one by one: here they are ramps and floors again.
A block is [x, y, z, width, height, depth] and, if it is turned, its nine numbers more.
"""

import collections
import json
import math
import sys


def decks(blocks):
    """Bars side by side at the same height: one floor."""
    groups, out = collections.defaultdict(list), []
    for b in blocks:
        for k, m in ((0, 2), (2, 0)):  # Across, and along.
            if len(b) == 6 and b[3 + k] <= 0.35 and b[4] <= 0.6 and b[3 + m] >= 2:
                groups[k, round(b[1] + b[4] / 2, 1), round(b[m], 1), round(b[3 + m], 1), round(b[3 + k], 2)].append(b)
                break
        else:
            out.append(b)
    count = 0
    for (k, *_), some in groups.items():
        some.sort(key=lambda b: b[k])
        run = [some[0]]
        for b in some[1:] + [None]:
            if b and b[k] - run[-1][k] <= 1.4:
                run.append(b)
                continue
            if len(run) >= 5:
                one = list(run[0])
                one[k] = round((run[0][k] + run[-1][k]) / 2, 2)
                one[3 + k] = round(run[-1][k] - run[0][k] + run[0][3 + k], 2)
                out.append(one)
                count += 1
            else:
                out += run
            run = [b]
    return out, count


def ramps(blocks):
    """Steps that go up one after another: a ramp from the floor to the last one, as Kit.Flight makes it."""
    steps, gone, new = collections.defaultdict(list), set(), []
    for i, b in enumerate(blocks):
        for k, m in ((0, 2), (2, 0)):  # The way it goes, and its width.
            if len(b) == 6 and 0.3 <= b[4] <= 0.8 and 1.2 <= b[3 + k] <= 5.5 and b[3 + m] >= max(4, b[3 + k] * 1.3):
                steps[k, round(b[m], 1), round(b[3 + m], 1), round(b[3 + k], 1)].append(i)
    top = lambda i: blocks[i][1] + blocks[i][4] / 2
    for (k, across, width, _), some in steps.items():
        some.sort(key=top)
        left = set(some)
        for first in some:
            if first not in left:
                continue
            best = []
            for way in (-1, 1):
                chain = [first]
                while True:
                    a = blocks[chain[-1]]
                    following = [i for i in left if 1.2 < top(i) - top(chain[-1]) < 2.1 and 0.6 * a[3 + k] < way * (blocks[i][k] - a[k]) < 1.15 * a[3 + k]]
                    if not following:
                        break
                    chain.append(min(following, key=lambda i: abs(blocks[i][k] - a[k])))
                if len(chain) > len(best):
                    best, side = chain, way
            if len(best) < 3:
                continue
            left -= set(best)
            gone |= set(best)
            a, b, n = blocks[best[0]], blocks[best[-1]], len(best) - 1
            depth, rise = abs(b[k] - a[k]) / n, (top(best[-1]) - top(best[0])) / n
            run, high = depth * (n + 1), rise * (n + 1)
            start, low = a[k] - side * depth / 2, top(best[0]) - rise
            slope = math.atan2(high, run)
            c, s = math.cos(slope), math.sin(slope)
            middle = [0, 0, 0]
            middle[k] = start + side * (run / 2 + 0.5 * s)
            middle[1] = low + high / 2 - 0.5 * c
            middle[2 - k] = a[2 - k]
            size = [width, 1, math.hypot(run, high)]
            along = [0, s, 0]
            along[k] = side * c
            up = [0, c, 0]
            up[k] = -side * s
            across_ = [up[1] * along[2] - up[2] * along[1], up[2] * along[0] - up[0] * along[2], up[0] * along[1] - up[1] * along[0]]
            new.append([*(round(v, 3) for v in (*middle, *size)), *(round(q[i], 5) for i in range(3) for q in (across_, up, along))])
            z0, z1 = sorted((start, start + side * run))
            for i, q in enumerate(blocks):  # The edges of its steps.
                if len(q) == 6 and q[4] < 0.3 and q[3 + k] < 0.6 and abs(q[2 - k] - a[2 - k]) < 0.2 and abs(q[5 - k] - width) < 0.4 and z0 - 0.5 < q[k] < z1 + 0.5 and low - 0.5 < q[1] < low + high + 0.5:
                    gone.add(i)
    return [b for i, b in enumerate(blocks) if i not in gone] + new, len(new)


def tidy(blocks):
    was = len(blocks)
    blocks, floors = decks(blocks)
    blocks, flights = ramps(blocks)
    print("TIDY", was, "->", len(blocks), "floors", floors, "flights", flights)
    return blocks


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    data["blocks"] = tidy(data["blocks"])
    with open(sys.argv[-1], "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))
