"""reach.py <x> <y> [...]: the nearest tile a player can walk to from the plaza, for each tile; its walking distance."""
import collections, json, os, sys
S = os.environ.get("WORK", "/tmp/seam_sweep")      # run.sh writes solid.json there
D = json.load(open(S + "/solid.json")); G = D["solid"]; H, W = len(G), len(G[0])
def walk(start):
    q = collections.deque([start]); d = {start: 0}
    while q:
        x, y = q.popleft()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                n = (x + dx, y + dy)
                if n in d or not (0 <= n[0] < W and 0 <= n[1] < H) or G[n[1]][n[0]] == "#": continue
                if dx and dy and (G[y][n[0]] == "#" or G[n[1]][x] == "#"): continue
                d[n] = d[(x, y)] + 1; q.append(n)
    return d
R = walk(tuple(D["start"]))
for k, v in walk((168, 256)).items(): R.setdefault(k, v + 60)     # the island, by the ferry
def near(x, y): return min(R, key=lambda t: (max(abs(t[0] - x), abs(t[1] - y)), abs(t[0] - x) + abs(t[1] - y)))
if __name__ == "__main__":
    a = list(map(int, sys.argv[1:]))
    for x, y in zip(a[::2], a[1::2]):
        t = near(x, y); print(f"({x},{y}) -> stand at ({t[0]},{t[1]}), {max(abs(t[0]-x),abs(t[1]-y))} tiles off, {R[t]} tiles' walk from the plaza")
