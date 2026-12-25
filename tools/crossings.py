"""T178, T179: where Saltmere's small bridges stand, and the land each stands on (gen_world.py calls this; the pieces are
render_bridges.py's PIECES). A bridge lies over running water: under its deck the map's rows say water ('~') and the heights are the
river's bed; world.gd opens the deck's tiles and elevation.gd gives whoever walks there the deck's height.

A crossing is cut to its piece, tile for tile (`section`): straight water under the deck and a tile past it on both sides, the rims
level with each other, the near bank climbing CAP_M a tile. While gen_world.py works the deck's tiles over water are '+', which
every step there knows for a way across water; `written` turns them into water in the rows it writes."""
import math

from render_bridges import DECK, PIECES, section, tiles_of

# the footprint's top-left tile (its far rim), the piece and its look, why there
AT = [
    ((80, 142), "bridge_clapper_x:0", "the west track over the Oak Brook"),
    ((60, 153), "bridge_clapper_x:1", "the wreckers' path over the West Burn"),
    ((45, 229), "bridge_clapper_x:0", "the wreckers' path over the West Burn at its cove, clear of the wreck's mast"),
    ((226, 73), "bridge_clapper_x:1", "the heath path over the Millburn, a beck there with hardly a bank"),
    ((189, 211), "bridge_clapper_y:0", "the coast road over the marsh's creek"),
    ((185, 203), "bridge_clapper_y:1", "the coast road over the creek's head"),
    ((140, 30), "bridge_logs_x:0", "the Hollow track over the Salt, between its falls"),
    ((146, 87), "bridge_logs_x:1", "the herders' way over the Salt"),
    ((160, 124), "bridge_logs_y:0", "the gibbet's crossroads: the valley road over the Millburn"),
    ((164, 158), "bridge_packhorse:0", "T179: the trade road over the Salt in the meadows"),
    ((173, 227), "bridge_trestle:0", "T179: the coast road over the Salt's mouth"),
]
LINK = [(51, 232), (52, 232), (51, 233), (52, 233), (50, 233), (53, 233)]      # road from a rim to the path it carries
OLD = [(46, 233), (45, 234), (46, 234), (44, 234), (49, 233), (49, 234)]       # and road that led to a crossing no longer there: the bank again
BACK = 2                 # tiles of road level with the rim behind each end
BANK = 1.2               # T179: metres a bank past the rims may be raised to over the water beside it (steeper, it is a step: geo_check.py)
EASE = 5                 # tiles more the land takes to come up or down to it
ROCKS = {at: pid for at, pid, _ in AT}
MADE = {}                # tile of water `cut` adds past a crossing, where the river would meet it on one -> the crossing's


def frame(at, pid):
    """(s, t) of the piece -> the map's tile: s along it from the far rim, t across it (0 to DECK - 1 the deck)."""
    al = PIECES[pid.split(":")[0]]["axis"] == "x"
    return (lambda s, t: (at[0] + s, at[1] + t)) if al else (lambda s, t: (at[0] + t, at[1] + s))


def spans(pid):
    p = pid.split(":")[0]
    return PIECES[p]["banks"][0], PIECES[p]["banks"][0] + PIECES[p]["water"], tiles_of(p)


def decks():
    """Every deck tile, over water and on the banks."""
    return {frame(at, pid)(s, t) for at, pid, _ in AT for s in range(spans(pid)[2]) for t in range(DECK)}


def sides():
    """The bank tiles beside a bridge with rails or parapets: no one steps on or off through them (world.gd place_rocks shuts them)."""
    return {frame(at, pid)(s, t) for at, pid, _ in AT if "clapper" not in pid for s in range(spans(pid)[2]) for t in (-1, DECK)}


def cut(big, base, town, props):
    """The rows: the old planks go (water again), each crossing's water straight under its deck, its rims road, nothing standing
    on them or before them (a crown hides six tiles behind it). town(x, y): the stamp, never touched; props: what stands on a tile."""
    h, w = len(big), len(big[0])
    gone = 0
    for y in range(h):
        for x in range(w):
            if big[y][x] == "+" and not town(x, y):
                big[y][x] = base[y][x] = "~"
                gone += 1
    wet = lambda x, y: big[y][x] == "~"
    for at, pid, _ in AT:
        f = frame(at, pid)
        a, b, n = spans(pid)
        for t in range(-1, DECK + 1):
            deck = 0 <= t < DECK
            for s in range(-BACK - 1, n + BACK + 1):
                x, y = f(s, t)
                assert not town(x, y), ("a bridge in the town", pid, at)
                if a <= s < b:
                    big[y][x] = base[y][x] = "+" if deck else "~"
                elif deck or wet(x, y) and -1 <= s <= n:
                    big[y][x] = base[y][x] = "," if deck else "&"
        for t in (-2, DECK + 1):                      # the river past it meets that water on two tiles at least
            here = [s for s in range(a, b) if wet(*f(s, t))]
            row = [s for s in range(a - 3, b + 3) if wet(*f(s, t))]
            if row and len(here) < 2:
                for s in ((a, a + 1) if sum(row) / len(row) < (a + b - 1) / 2 else (b - 2, b - 1)):
                    x, y = f(s, t)
                    if big[y][x] != "~":
                        MADE[x, y] = at
                    big[y][x] = base[y][x] = "~"
        c = f((n - 1) / 2, (DECK - 1) / 2)
        for y in range(int(c[1]) - 12, int(c[1]) + 13):
            for x in range(int(c[0]) - 12, int(c[0]) + 13):
                if not (0 <= x < w and 0 <= y < h) or town(x, y) or big[y][x] not in props:
                    continue
                s, t = (x - at[0], y - at[1]) if f(1, 0)[0] != at[0] else (y - at[1], x - at[0])
                u, v = (x - y) - (c[0] - c[1]), (x + y) - (c[0] + c[1])
                near = -4 <= s <= n + 3 and -3 <= t <= DECK + 2
                if near or big[y][x] in "TP" and -1 <= v <= 14 and abs(u) <= n / 2 + 4:
                    big[y][x] = base[y][x] if base[y][x] not in "^" + props else "."
    for x, y in LINK:
        assert big[y][x] not in "~+" and not town(x, y), ("no road over water", x, y)
        big[y][x] = base[y][x] = ","
    for x, y in OLD:
        if big[y][x] == ",":
            big[y][x] = base[y][x] = "&"
    print("T178: %d tiles of planks lifted, %d bridges, %d deck tiles over water" % (
        gone, len(AT), sum(big[y][x] == "+" for x, y in decks())))


def level(H, big, water, fixed, town, faces=()):
    """The heights: one level of water under each deck, the banks as its piece was built, the road eased onto the rims. Returns the
    tiles it set for good and prints how far the land moved."""
    h, w = len(big), len(big[0])
    done = set()
    for at, pid, why in AT:
        f = frame(at, pid)
        a, b, n = spans(pid)
        sec = section(pid.split(":")[0])
        beds = [H[y][x] for s in range(a, b) for t in (-1, DECK) for x, y in [f(s, t)] if (x, y) in water]
        lvl = sum(beds) / len(beds)
        rim = lvl + sec[0]
        want = {}
        for t in range(-1, DECK + 1):
            for s in range(-BACK, n + BACK):
                q = f(s, t)
                if not 0 <= s < n and q in water:            # (the river past a rim keeps its own level)
                    continue
                if 0 <= s < n and (0 <= t < DECK or a <= s < b or q not in faces) or q not in fixed:       # (a face's foot stays at its own height)
                    want[f(s, t)] = lvl + (sec[min(max(s, 0), n - 1)])
        clash = [c for c in want if c in fixed and abs(H[c[1]][c[0]] - want[c]) > 0.02]
        moved = max(abs(H[y][x] - want[x, y]) for x, y in want if (x, y) not in water and big[y][x] not in "+~")
        for x, y in want:
            H[y][x] = want[x, y]
        for (x, y), o in MADE.items():
            if o == at:
                H[y][x] = lvl
                done.add((x, y))
        done |= set(want)
        for y in range(at[1] - 14, at[1] + 22):              # the land round the rims comes to them over EASE tiles
            for x in range(at[0] - 14, at[0] + 22):
                if not (0 <= x < w and 0 <= y < h) or (x, y) in want or (x, y) in water or (x, y) in fixed or town(x, y) or big[y][x] in "~+":
                    continue
                s, t = (x - at[0], y - at[1]) if f(1, 0)[0] != at[0] else (y - at[1], x - at[0])
                if a <= s < b:
                    continue
                e = math.hypot(max(-BACK - s, s - (n - 1 + BACK), 0), max(-1 - t, t - DECK, 0))
                if e < EASE:
                    q = e / EASE
                    to = H[y][x] + (rim - H[y][x]) * (1 - q * q * (3 - 2 * q))
                    by = [H[y + b_][x + a_] for a_, b_ in ((1, 0), (0, 1), (-1, 0), (0, -1)) if (x + a_, y + b_) in water]
                    H[y][x] = min(to, max(H[y][x], min(by) + BANK)) if by else to
        print("  T178 %-20s %-10s water %.2f m, rims %.2f, the land moved %.2f m at most%s" % (
            pid, at, lvl, rim, moved, ", FIXED BEFORE: %s" % clash[:4] if clash else ""))
    return done


def clear(rocks):
    """The rivers' stones that would stand on a deck, under it, or in its way."""
    off = {(x + a, y + b) for x, y in decks() for a in (-1, 0, 1) for b in (-1, 0, 1)}
    for at, pid, _ in AT:
        off |= {frame(at, pid)(s, t) for s in range(-BACK - 1, spans(pid)[2] + BACK + 1) for t in range(DECK)}
    n = 0
    for k in list(rocks):
        keep = [q for q in rocks[k] if not (q[0].startswith(("bank_", "stream_", "outcrop_")) and k in off
                                           or q[0].startswith("riffle") and any((k[0] + a, k[1] + b) in off for a in range(3) for b in range(2)))]
        n += len(rocks[k]) - len(keep)
        if keep:
            rocks[k] = keep
        else:
            del rocks[k]
    print("  T178: %d stones cleared from the crossings" % n)


def check(H, big, water, faces=()):
    """After every other step: each piece's land is still its own, to 2 cm."""
    for at, pid, _ in AT:
        f, sec = frame(at, pid), section(pid.split(":")[0])
        lvl = H[f(spans(pid)[0], 0)[1]][f(spans(pid)[0], 0)[0]]
        off = [(f(s, t), round(H[f(s, t)[1]][f(s, t)[0]] - lvl - z, 2)) for s, z in enumerate(sec) for t in range(-1, DECK + 1)
               if (0 <= t < DECK or f(s, t) not in faces) and abs(H[f(s, t)[1]][f(s, t)[0]] - lvl - z) > 0.02]
        assert not off, ("T178: a bridge's land moved", pid, at, off)


def written(big):
    """The rows as the game reads them: water under every deck."""
    out = [r[:] for r in big]
    for x, y in decks():
        if out[y][x] == "+":
            out[y][x] = "~"
    return out
