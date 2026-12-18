# road-networks-shortest-paths

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/mkini5700-lang/road-networks-shortest-paths/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/mkini5700-lang/road-networks-shortest-paths/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard)

Fastest-Python entry for the make.fun bounty "32 Road Networks: Fastest
Python Shortest Paths". Each test holds 1–32 directed road networks
(up to 5,000 nodes and 25,000 one-way roads per map, road lengths
0–1,000,000, up to 10 dispatch hubs per map). For every map the program
writes one line: the number of nodes reachable from any hub and the sum
of their shortest distances from the nearest hub.

The solver is a multi-source Dijkstra tuned per map shape: a C JSON
scanner for parsing (with a `split()`/`int()` fallback), packed-integer
heap entries and packed roads, a shortest-road matrix for dense maps
with many parallel roads, and Dial's circular-bucket algorithm when
every road length is at most 5. Standard library only, single file.

## Run

The grader places one test at `/input/<id>.in` and reads the answer
from `/output/<id>.out`:

```sh
python3 -P -s main.py
```

Input format: line 1 is `T`, the number of maps. Each map is a line
`N M S`, a line of `S` hub indices, then `M` lines `u v w` for a
one-way road from `u` to `v` of length `w`. Output is one
`count sum` line per map, in input order.

<sub>Entered on [make.fun](https://make.fun/?ref=yjkvqd23&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>
