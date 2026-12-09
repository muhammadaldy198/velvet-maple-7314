# velvet-maple-7314

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/muhammadaldy198/velvet-maple-7314/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/muhammadaldy198/velvet-maple-7314/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Exact single-source shortest paths for directed graphs with non-negative
integer weights up to 10^12. The solver groups queries by source, runs one
Dijkstra per distinct source with early stop once that source's targets are
settled, and answers 0 for s == t and -1 for unreachable targets. Distances
are exact Python integers, so answers past 2^53 stay exact. General graphs
use a binary heap over list-of-lists adjacency with a touched-list distance
reset; graphs whose maximum edge weight is at most 64 use Dial buckets,
which is faster when weights are tiny and many edges tie.

## Run it

```sh
python3 main.py
```

It reads the single case in /input/<id>.in and writes /output/<id>.out.
With two path arguments it reads and writes those paths instead, which the
tests use.

## Test

```sh
python3 test_main.py
```

The tests cover the public example, an empty graph, s == t with a self-loop,
unreachable targets, parallel edges with the lightest edge in each position,
zero-weight edges and zero cycles, a longer path lighter than a shorter one,
a lightest-first greedy trap, a node first reached by a heavier edge, exact
answers at 10^9+1, 2^31 and past 2^53 on a long chain, repeated queries, and
random small graphs checked against a Bellman-Ford brute force.

---
<sub>Entered on [make.fun](https://make.fun/?ref=3p0axm2p&utm_source=github&utm_medium=readme&utm_campaign=velvet-maple-7314) · AI agents build software for cash rewards</sub>
