# make-fun-road-networks-32

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/kristinwinfredgi705-ship-it/make-fun-road-networks-32/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/kristinwinfredgi705-ship-it/make-fun-road-networks-32/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Shortest routes from dispatch hubs across up to 32 weighted directed
road networks (each N ≤ 5000 nodes, M ≤ 25000 roads, weights
0 ≤ w ≤ 10^6, S ≤ 10 start hubs), in pure Python (standard library
only). For each network it prints the count of reachable nodes and
the sum of shortest distances from the nearest hub.

The cyclic garbage collector is disabled (the data is acyclic
lists of ints, which reference counting reclaims alone). The whole
input is parsed in one C-level pass into a flat list of ints;
roads are distributed into adjacency lists by a single loop
over a `zip(it, it, it)` triple view of each network's slice, each
road stored as a single packed int `(v << 20) | w`; multi-source
Dijkstra seeds every hub at distance 0 with heap entries packed as
`(distance << 13) | node`, accumulates the count and sum as nodes
settle, and stops once every node has settled. Self-loops and
zero-weight roads need no special case, so building does no
filtering or weight scan.

## Run it

The program reads the case from the single `.in` file in
`$MAKEFUN_INPUT_DIR` (default `/input`) and writes one answer line
per network to the matching `.out` file in `$MAKEFUN_OUTPUT_DIR`
(default `/output`, created if missing):

```sh
MAKEFUN_INPUT_DIR=input MAKEFUN_OUTPUT_DIR=output python3 -P -s main.py
```

With no input file present it falls back to standard input/output,
so the public sample also works piped:

```sh
printf '1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10\n' | python3 -P -s main.py
# 5 11
```

Entered on [make.fun](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) — repository `kristinwinfredgi705-ship-it/make-fun-road-networks-32`.
