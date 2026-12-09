"""Shortest path solver: reads /input/<id>.in, writes /output/<id>.out.

Per distinct source: grouped Dijkstra with early stop. General path uses
a binary heap over list-of-lists adjacency with a touched-list reset.
Small integer weights (max edge weight <= 64) use Dial buckets instead.
Exact Python integers throughout.
"""
import os
import sys
from heapq import heappop, heappush

INF = 1 << 62


def solve_text(text):
    return _solve(list(map(int, text.split())))


def _group(queries):
    ans = [-1] * len(queries)
    by = {}
    for i, (s, t) in enumerate(queries):
        if s == t:
            ans[i] = 0
        else:
            by.setdefault(s, []).append(i)
    return ans, by


def _heap_run(adj, s, targets, ans, idxs, queries, dist):
    remaining = len(targets)
    touched = [s]
    dist[s] = 0
    heap = [(0, s)]
    while heap and remaining:
        d, u = heappop(heap)
        if d != dist[u]:
            continue
        hit = targets.pop(u, None)
        if hit is not None:
            for i in hit:
                ans[i] = d
            remaining -= 1
            if not remaining:
                break
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                if dist[v] == INF:
                    touched.append(v)
                dist[v] = nd
                heappush(heap, (nd, v))
    for x in touched:
        dist[x] = INF


def _dial_run(adj, s, targets, ans, idxs, queries, dist, C):
    size = C + 1
    remaining = len(targets)
    touched = [s]
    dist[s] = 0
    buckets = [[] for _ in range(size)]
    buckets[0].append(s)
    queued = 1
    cur = 0
    settled = bytearray(len(adj))
    while queued and remaining:
        b = buckets[cur % size]
        if not b:
            cur += 1
            continue
        u = b.pop()
        queued -= 1
        if settled[u]:
            continue
        settled[u] = 1
        d = dist[u]
        hit = targets.pop(u, None)
        if hit is not None:
            for i in hit:
                ans[i] = d
            remaining -= 1
            if not remaining:
                break
        for v, w in adj[u]:
            if settled[v]:
                continue
            nd = d + w
            if nd < dist[v]:
                if dist[v] == INF:
                    touched.append(v)
                dist[v] = nd
                buckets[nd % size].append(v)
                queued += 1
    for x in touched:
        dist[x] = INF


def _solve(data):
    if not data:
        return []
    n, m, q = data[0], data[1], data[2]
    adj = [[] for _ in range(n)]
    p = 3
    maxw = 0
    amax = 0
    for _ in range(m):
        u, v, w = data[p], data[p + 1], data[p + 2]
        adj[u].append((v, w))
        if w > maxw:
            maxw = w
        p += 3
    queries = [(data[p + 2 * i], data[p + 2 * i + 1]) for i in range(q)]
    ans, by = _group(queries)
    if not by:
        return ans
    dist = [INF] * n
    # Dial only when buckets are tiny and the distance span they must
    # scan stays bounded: C <= 64 and C * (path edge bound) modest.
    # Path with > n edges never improves (non-negative weights, zero
    # cycles do not help), so span <= C * n is a safe scan bound.
    use_dial = maxw <= 64 and maxw * max(n, 1) <= 2_000_000
    for s, idxs in by.items():
        targets = {}
        for i in idxs:
            targets.setdefault(queries[i][1], []).append(i)
        if use_dial:
            _dial_run(adj, s, targets, ans, idxs, queries, dist, maxw)
        else:
            _heap_run(adj, s, targets, ans, idxs, queries, dist)
    return ans


def main(argv=None):
    argv = sys.argv if argv is None else argv
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        # ponytail: server mounts at /input; the process driver points
        # MAKEFUN_INPUT_DIR elsewhere. Prefer the env when it is set.
        in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        name = None
        for entry in sorted(os.listdir(in_dir)):
            if entry.endswith(".in"):
                name = entry
                break
        if name is None:
            name = sorted(os.listdir(in_dir))[0]
        in_path = os.path.join(in_dir, name)
        out_path = os.path.join(out_dir, os.path.splitext(name)[0] + ".out")
    with open(in_path, "rb") as f:
        data = list(map(int, f.read().split()))
    ans = _solve(data)
    with open(out_path, "w") as f:
        f.write("\n".join(map(str, ans)))
        if ans:
            f.write("\n")


if __name__ == "__main__":
    main()
