# Notes

## I/O format (from the bounty rules)

- Run as `python3 -P -s main.py`, Python 3.13, standard library only,
  no network. The single test file is `/input/<id>.in` (the only file
  in `/input`); the answer goes to `/output/<id>.out`. Stdin is empty
  and stdout is not read.
- Input: line 1 is `T` (1–32 maps). Each map: a line `N M S`
  (1 ≤ N ≤ 5000, 0 ≤ M ≤ 25000, 1 ≤ S ≤ 10), a line of `S` distinct
  hub indices, then `M` lines `u v w` — a one-way road `u → v` of
  length `w` (0 ≤ w ≤ 1,000,000). Self-loops and parallel roads are
  allowed. Plain decimal integers, single-space separated, LF line
  endings, no empty lines.
- Output: one line per map, in order: `<reachable count> <sum of
  shortest distances>`, two plain decimal integers separated by one
  space, LF-terminated. Hubs count as reachable at distance 0.
  Distances can exceed 2^32 and sums can exceed 10^13, so all
  arithmetic is exact Python integer arithmetic.
- Hidden tests: 14 tests of roughly 30,000–80,000 roads total each,
  0.75 s wall cap per test including Python startup; scored on CPU
  time net of a do-nothing control. Categories include chains with
  shortcuts, dense maps with many parallel roads, grids, separate
  parts, sparse maps, zero-length roads (mostly 0, rest 1–5), long
  roads, 1 hub, 10 hubs, 32 maps, and one largest map
  (5,000 nodes / 25,000 roads / 10 hubs).

## Algorithm

Multi-source Dijkstra per map (all hubs seeded at distance 0),
accumulating count and distance sum as nodes settle, stopping early
once every node has settled. Shortcuts: `M = 0` answers `S 0` and
`S = N` answers `N 0` without building anything.

Optimizations, each chosen by local interleaved benchmarks against the
alternatives (tuple adjacency, CSR counting sort, sorted-edge lists,
dense O(N²) selection, plain `heapq` import, `split()`+`int()` parse):

- **Parsing**: separators are translated to commas and the result is
  read as a JSON array by the C scanner (`_json.make_scanner`),
  ~45% faster than `list(map(int, data.split()))` on a 25,000-road
  map (5.5 ms vs 10.2 ms locally). Any failure falls back to
  `split()`/`int()`. A trailing `0` element absorbs the final
  separator and is never read.
- **Heap**: `_heapq` C functions directly, avoiding the `heapq.py`
  compile cost the rules warn about (~0.01 s on the graders), with
  fallback to `heapq`. Entries are packed integers
  `(distance << 13) | node` (N ≤ 5000 < 8192), so heap comparisons
  and pushes allocate no tuples. Stale entries are skipped by
  comparing against the distance array.
- **Road packing**: adjacency lists of packed integers, built with a
  `zip(it, it, it)` triple loop over the flat integer list. Sparse
  maps (`M ≤ 6N`) pack `(w << 13) | v`; road-heavy maps pack
  `(v << 20) | w`, which measured faster when relaxations dominate
  pushes. Adjacency lists are allocated with
  `list(map(list, [()] * n))`.
- **Dense maps** (`M > N²`, so N < 160): keep only the shortest road
  per ordered pair in a matrix, then Dijkstra with heap selection and
  row-scan relaxation. At N=50–150, M=25,000 this was 2.2–6.3 ms vs
  5.0–6.7 ms for relaxing every parallel road; it loses by N=200,
  hence the `M > N²` gate.
- **Small lengths**: if every road length is ≤ 5, Dial's algorithm
  with six circular buckets replaces the heap (tentative distances
  always lie in `[cur, cur+5]`). Detection is gated by a 48-road
  sample (`max` over a strided slice, C speed) so ordinary maps pay
  ~microseconds; only a passing sample triggers the full check.
  Roads pack as `(v << 3) | w` in this path. It beat the heap path on
  zero-heavy and small-weight grid maps (~15%); the known worst case
  is a pure chain of length-5 roads, where the bucket cursor scans
  empty distances — bounded and still far inside the time cap.

`main.py` was written twice: a complete first version (index-loop
build, `heapq` import, `split()` parse), then a full rewrite with the
measured optimizations above.

## Benchmarks (local, Python 3.12, end-to-end subprocess incl. startup)

Synthetic tests sized like the hidden ones (~30k–80k roads):

| test | maps | roads | min | median |
|---|---|---|---|---|
| largest-style (incl. 5000/25000/10 hubs) | 4 | 80,000 | 113 ms | 117 ms |
| 32 maps | 32 | 51,371 | 82 ms | 84 ms |
| dense (N=50/100/300) | 3 | 70,000 | 65 ms | 67 ms |
| zero-length (15 maps) | 15 | 60,000 | 79 ms | 81 ms |
| grids 70×70 ×3 | 3 | 57,960 | 78 ms | 82 ms |

All far inside the 0.75 s cap. Local CPU is noisy/shared, so figures
are indicative; relative variant rankings came from interleaved
min-of-rounds timing.

## Verification

- Brief's sample: output exactly `5 11\n`.
- Edge cases: single node, no roads, every node a hub, self-loops
  only, hub with no outgoing road, all-zero roads, parallel roads,
  long roads — all match a simple reference Dijkstra.
- 913 random maps across 60 input files (dense/matrix, zero/Dial,
  road-heavy, sparse, zero-heavy, and small-weight maps whose sample
  passes but full check fails), each file run end-to-end through
  `/input` → `/output` and compared byte-for-byte with the reference.
- Long chain: 5,000 nodes, roads of length 1,000,000 — sum
  12,497,500,000,000 (> 10^13) exact.
