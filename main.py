#!/usr/bin/env python3
"""Single-source shortest path solver for make.fun's "Shortest Path Blitz".

Task: given a directed graph with non-negative integer edge weights
(0 <= w <= 10**12), answer Q queries (s, t) with the exact minimum total
weight of a directed path from s to t, or -1 when t is unreachable.

Grading I/O (per the bounty rules): the program reads one case from
/input/<id>.in and writes its answers to /output/<id>.out. Standard input
and output are not used in grading. For local use it also accepts
`main.py <input> <output>`, and falls back to stdin/stdout when no
/input/*.in file exists.

Method: Dijkstra with a binary heap, run once per distinct query source,
stopping as soon as every target asked from that source is settled.
All arithmetic is exact Python integers (path totals can pass 2**53),
weights of 0 and zero-weight cycles are handled, and parallel edges,
self-loops and repeated queries are all fine.
"""

import glob
import os
import sys
from heapq import heappop, heappush

# Larger than any possible path total (at most 24999 edges * 10**12 ~ 2.5e16).
INF = 1 << 62


def solve(data: bytes) -> str:
    """Solve one case given as raw input bytes; return the answer text."""
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    n, m, q = nums[0], nums[1], nums[2]

    adj = [[] for _ in range(n)]
    i = 3
    for _ in range(m):
        u = nums[i]
        v = nums[i + 1]
        w = nums[i + 2]
        i += 3
        adj[u].append((v, w))

    # Group queries by source so each source is searched once.
    by_source = {}
    for qi in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        lst = by_source.get(s)
        if lst is None:
            by_source[s] = [(t, qi)]
        else:
            lst.append((t, qi))

    ans = [-1] * q
    for s, queries in by_source.items():
        # Targets still unsettled, each with the query indices asking for it.
        pending = {}
        for t, qi in queries:
            lst = pending.get(t)
            if lst is None:
                pending[t] = [qi]
            else:
                lst.append(qi)
        # s == t is 0 without any search (even with a self-loop).
        same = pending.pop(s, None)
        if same is not None:
            for qi in same:
                ans[qi] = 0
        if not pending:
            continue

        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        remaining = len(pending)
        while heap and remaining:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            hit = pending.pop(u, None)
            if hit is not None:
                for qi in hit:
                    ans[qi] = d
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd, v))
    return "\n".join(map(str, ans)) + "\n"


def main(argv) -> int:
    in_path = out_path = None
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        inputs = sorted(glob.glob("/input/*.in"))
        if inputs:
            in_path = inputs[0]
            stem = os.path.splitext(os.path.basename(in_path))[0]
            out_path = os.path.join("/output", stem + ".out")
            os.makedirs("/output", exist_ok=True)
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
    else:
        data = sys.stdin.buffer.read()
    text = solve(data)
    if out_path is not None:
        with open(out_path, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
