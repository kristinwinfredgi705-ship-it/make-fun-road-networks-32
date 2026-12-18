"""Shortest routes from dispatch hubs across up to 32 road networks.

Each network is a weighted directed graph (N <= 5000 nodes,
M <= 25000 roads with weights 0 <= w <= 10**6, S <= 10 start hubs).
For every network the answer is one line: how many nodes are reachable
from the nearest hub, and the sum of those shortest distances.

Speed choices, all standard library:
  * the cyclic garbage collector is disabled: the program builds
    only acyclic lists of ints, which reference counting reclaims
    on its own, so generational collection passes over millions of
    containers would be pure overhead (about a sixth of the solve
    time at maximum size);
  * the whole input is parsed in one C-level pass into a flat list
    of ints, and the networks are walked by index: small inputs use
    bytes.split + map(int, ...); large ones rewrite each whitespace
    byte to a comma and let the json module's C parser read the
    integers as one array (about twice as fast, and any input it
    rejects -- repeated whitespace, say -- falls back to split);
  * roads are distributed into the adjacency lists by one plain
    loop over a zip(it, it, it) triple view of the network's slice
    of the flat list -- no stride slices, no per-road tuples, and
    no throwaway list of Nones from a comprehension used for its
    side effects;
  * a road is stored as one int, (v << 20) | w (w < 2**20), in a
    per-node adjacency list, so relaxing an edge is two bit
    operations;
  * multi-source Dijkstra with every hub seeded at distance 0; heap
    entries are single ints, (distance << 13) | node (N <= 5000 <
    2**13), so heap comparisons never touch tuples;
  * a node's distance is final the first time it leaves the heap, so
    the reachable count and the distance sum are accumulated at pop
    time and the search stops as soon as every node has settled.
    Self-loops and zero-weight roads need no special case: neither
    can ever strictly improve a settled distance, so the heap
    search handles them (an all-zero network pushes each node at
    most once) and building does no filtering or weight scan.
"""

import gc
import os
from heapq import heappop, heappush

_WEIGHT_MASK = (1 << 20) - 1
_NODE_MASK = (1 << 13) - 1
_INF = 1 << 62
# Every whitespace byte becomes a comma, turning the input into the
# body of a JSON array of integers.
_TO_COMMAS = bytes.maketrans(b" \t\n\r\x0b\x0c", b",,,,,,")


def _solve(data):
    """data: flat list of ints. Return the output text."""
    if not data:
        return ""
    pos = 1
    out = []
    append_out = out.append
    for _ in range(data[0]):
        n = data[pos]
        m = data[pos + 1]
        s = data[pos + 2]
        pos += 3
        hubs = data[pos:pos + s]
        pos += s

        adj = [[] for _ in range(n)]
        end = pos + 3 * m
        it = iter(data[pos:end])
        for u, v, w in zip(it, it, it):
            adj[u].append((v << 20) | w)
        pos = end

        dist = [_INF] * n
        heap = []
        push = heappush
        for hub in hubs:
            if dist[hub]:
                dist[hub] = 0
                push(heap, hub)  # (0 << 13) | hub
        pop = heappop
        mask = _WEIGHT_MASK
        node_mask = _NODE_MASK
        remaining = n
        total = 0
        while heap:
            entry = pop(heap)
            u = entry & node_mask
            d = entry >> 13
            if d != dist[u]:
                continue  # stale entry, a shorter route settled u
            remaining -= 1
            total += d
            if not remaining:
                break
            for code in adj[u]:
                v = code >> 20
                nd = d + (code & mask)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        append_out(f"{n - remaining} {total}")
    return "\n".join(out) + "\n"


def main():
    gc.disable()  # acyclic data only; refcounting reclaims it
    # The mounted case: /input/<id>.in in, /output/<id>.out out (the
    # directories the grader hands over in the environment).
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    try:
        names = [name for name in os.listdir(in_dir)
                 if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = min(names)
        with open(os.path.join(in_dir, name), "rb") as fh:
            raw = fh.read()
    else:
        # No mounted case (local run / public sample): standard input.
        import sys

        name = None
        raw = sys.stdin.buffer.read()

    data = None
    if len(raw) > 1048576:
        # Large input: the json C parser beats split + map(int, ...)
        # by enough to pay for importing json (~8 ms). It only
        # accepts the regular layout (one whitespace byte between ints);
        # anything else raises and falls through to the split parse.
        try:
            from json import loads

            data = loads(b"[" + raw.strip().translate(_TO_COMMAS)
                         + b"]")
        except ValueError:
            data = None
    if data is None:
        data = list(map(int, raw.split()))
    text = _solve(data)

    if name is not None:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
            fh.write(text)
    else:
        import sys

        sys.stdout.write(text)


if __name__ == "__main__":
    main()
