import os

try:
    from _heapq import heappush, heappop, heapify
except ImportError:
    from heapq import heappush, heappop, heapify

try:
    from _json import make_scanner
except ImportError:
    make_scanner = None

INF = 1 << 62


class _Ctx:
    pass


def parse(data):
    # The input is plain decimal integers separated by single spaces and
    # newlines. Turning the separators into commas makes it a JSON array,
    # which the C scanner in _json reads much faster than split()+int().
    # A trailing 0 is appended so the final separator becomes a comma
    # before it; that extra integer is never read. Any failure falls
    # back to the plain split()/int() parse.
    if make_scanner is not None:
        try:
            ctx = _Ctx()
            ctx.object_hook = None
            ctx.object_pairs_hook = None
            ctx.parse_float = float
            ctx.parse_int = int
            ctx.parse_constant = float
            ctx.strict = True
            ctx.memo = {}
            scan = make_scanner(ctx)
            return scan("[" + data.decode().translate({32: 44, 10: 44}) + "0]", 0)[0]
        except Exception:
            pass
    return list(map(int, data.split()))


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        a = parse(f.read())
    push = heappush
    pop = heappop
    inf = INF
    p = 1
    out = []
    for _ in range(a[0]):
        n = a[p]
        m = a[p + 1]
        s = a[p + 2]
        p += 3
        hubs = a[p:p + s]
        p += s
        if m == 0:
            out.append(f"{s} 0")
            continue
        if s == n:
            p += 3 * m
            out.append(f"{n} 0")
            continue
        dist = [inf] * n
        for h in hubs:
            dist[h] = 0
        count = 0
        total = 0
        if m > n * n:
            # Dense map: many parallel roads. Keep only the shortest road
            # for each ordered pair in a matrix, then run Dijkstra with a
            # heap for selection and a row scan for relaxation. This beats
            # relaxing every parallel road when m > n*n.
            mat = list(map(list, [[inf] * n] * n))
            it = iter(a[p:p + 3 * m])
            p += 3 * m
            for u, v, w in zip(it, it, it):
                row = mat[u]
                if w < row[v]:
                    row[v] = w
            heap = hubs
            heapify(heap)
            while heap:
                key = pop(heap)
                u = key & 8191
                d = key >> 13
                if d != dist[u]:
                    continue
                count += 1
                total += d
                if count == n:
                    break
                for v, w in enumerate(mat[u]):
                    if w < inf:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            push(heap, (nd << 13) | v)
        elif max(a[p + 2:p + 2 + 3 * (m if m < 48 else 48):3]) <= 5 and (
            m <= 48 or max(a[p + 2:p + 3 * m:3]) <= 5
        ):
            # All road lengths are at most 5 (a 48-road sample gates the
            # full check, so ordinary maps pay almost nothing for this).
            # Dial's algorithm: tentative distances always lie within
            # [cur, cur + 5], so six circular buckets replace the heap.
            adj = list(map(list, [()] * n))
            it = iter(a[p:p + 3 * m])
            p += 3 * m
            for u, v, w in zip(it, it, it):
                adj[u].append((v << 3) | w)
            buckets = [hubs, [], [], [], [], []]
            pending = s
            cur = 0
            while pending:
                b = buckets[cur % 6]
                if not b:
                    cur += 1
                    continue
                u = b.pop()
                pending -= 1
                if dist[u] != cur:
                    continue
                count += 1
                total += cur
                if count == n:
                    break
                for e in adj[u]:
                    v = e >> 3
                    nd = cur + (e & 7)
                    if nd < dist[v]:
                        dist[v] = nd
                        buckets[nd % 6].append(v)
                        pending += 1
        elif m > 6 * n:
            # Many roads per node: pack each road as (v << 20) | w.
            adj = list(map(list, [()] * n))
            it = iter(a[p:p + 3 * m])
            p += 3 * m
            for u, v, w in zip(it, it, it):
                adj[u].append((v << 20) | w)
            heap = hubs
            heapify(heap)
            while heap:
                key = pop(heap)
                u = key & 8191
                d = key >> 13
                if d != dist[u]:
                    continue
                count += 1
                total += d
                if count == n:
                    break
                for e in adj[u]:
                    v = e >> 20
                    nd = d + (e & 1048575)
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        else:
            # Sparse map: pack each road as (w << 13) | v. Heap entries
            # are packed too, as (distance << 13) | node, in every path;
            # node indices fit in 13 bits because n <= 5000 < 8192.
            adj = list(map(list, [()] * n))
            it = iter(a[p:p + 3 * m])
            p += 3 * m
            for u, v, w in zip(it, it, it):
                adj[u].append((w << 13) | v)
            heap = hubs
            heapify(heap)
            while heap:
                key = pop(heap)
                u = key & 8191
                d = key >> 13
                if d != dist[u]:
                    continue
                count += 1
                total += d
                if count == n:
                    break
                for e in adj[u]:
                    v = e & 8191
                    nd = d + (e >> 13)
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        out.append(f"{count} {total}")
    with open("/output/" + name[:-2] + "out", "w") as f:
        f.write("\n".join(out) + "\n")


main()
