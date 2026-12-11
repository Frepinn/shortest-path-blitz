#!/usr/bin/env python3
"""Tests for main.py: public examples, random cases vs. an independent
reference (Floyd-Warshall on small graphs, plain Dijkstra on large ones),
hand-made edge cases, and performance benchmarks."""
import random
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MAIN = ROOT / "main.py"
KIT = Path.home() / "workspace/goals/make-fun/kit-shortest-path" / \
    "u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6-kit"


def run_solver(inp: bytes) -> str:
    r = subprocess.run([sys.executable, str(MAIN)],
                       input=inp, capture_output=True, timeout=120)
    assert r.returncode == 0, r.stderr.decode()
    return r.stdout.decode()


def run_solver_file(inp_path: Path, out_path: Path) -> str:
    r = subprocess.run([sys.executable, str(MAIN), str(inp_path), str(out_path)],
                       capture_output=True, timeout=300)
    assert r.returncode == 0, r.stderr.decode()
    return out_path.read_text()


def reference(n, edges, queries):
    """Independent reference: Floyd-Warshall (exact ints, small n only)."""
    INF = float("inf")
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        if w < d[u][v]:
            d[u][v] = w
    for k in range(n):
        dk = d[k]
        for i in range(n):
            dik = d[i][k]
            if dik == INF:
                continue
            di = d[i]
            for j in range(n):
                nd = dik + dk[j]
                if nd < di[j]:
                    di[j] = nd
    out = []
    for s, t in queries:
        v = d[s][t]
        out.append("-1" if v == float("inf") else str(v))
    return "\n".join(out) + "\n"


def reference_dijkstra(n, edges, queries):
    """Independent reference: plain Dijkstra per source, no early stop."""
    import heapq
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    INF = 1 << 62
    out = []
    cache = {}
    for s, t in queries:
        if s not in cache:
            dist = [INF] * n
            dist[s] = 0
            heap = [(0, s)]
            while heap:
                du, u = heapq.heappop(heap)
                if du != dist[u]:
                    continue
                for v, w in adj[u]:
                    nd = du + w
                    if nd < dist[v]:
                        dist[v] = nd
                        heapq.heappush(heap, (nd, v))
            cache[s] = dist
        v = cache[s][t]
        out.append("-1" if v == INF else str(v))
    return "\n".join(out) + "\n"


def to_input(n, edges, queries):
    lines = [f"{n} {len(edges)} {len(queries)}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    lines += [f"{s} {t}" for s, t in queries]
    return ("\n".join(lines) + "\n").encode()


def test_public_examples():
    ex_in = KIT / "examples" / "input"
    ex_out = KIT / "examples" / "reference"
    for case in ["ex1-brief", "ex2-edges", "ex3-single", "p1-practice"]:
        got = run_solver_file(ex_in / f"{case}.in", ROOT / "tests" / f"{case}.out")
        want = (ex_out / f"{case}.out").read_text()
        assert got == want, f"{case}: got {got[:200]!r} want {want[:200]!r}"
        print(f"public example {case}: OK")


def test_random_small():
    rng = random.Random(20261211)
    for trial in range(300):
        n = rng.randint(1, 12)
        m = rng.randint(0, 30)
        edges = []
        for _ in range(m):
            u = rng.randrange(n)
            v = rng.randrange(n)
            w = rng.choice([0, 0, 1, 2, 3, 10, 10**9, 10**12,
                            2**31 - 1, 2**31, 10**12])
            edges.append((u, v, w))
        q = rng.randint(1, 20)
        queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(q)]
        got = run_solver(to_input(n, edges, queries))
        want = reference(n, edges, queries)
        assert got == want, f"trial {trial}: {got!r} != {want!r}\n{n} {edges} {queries}"
    print("300 random small cases vs Floyd-Warshall: OK")


def test_random_medium():
    rng = random.Random(777)
    for trial in range(30):
        n = rng.randint(50, 300)
        m = rng.randint(0, 3 * n)
        edges = [(rng.randrange(n), rng.randrange(n),
                  rng.choice([0, 1, 2, 5, 100, 10**9, 10**12]))
                 for _ in range(m)]
        # a few duplicate / repeated queries, a few s == t
        queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(200)]
        queries += [(0, 0), (queries[0][0], queries[0][0])]
        got = run_solver(to_input(n, edges, queries))
        want = reference_dijkstra(n, edges, queries)
        assert got == want, f"medium trial {trial} mismatch"
    print("30 random medium cases vs plain Dijkstra: OK")


def test_edge_cases():
    cases = [
        # no edges at all, incl. s == t
        (3, [], [(0, 0), (0, 1), (2, 2)], "0\n-1\n0\n"),
        # single node, self-loop weight 0
        (1, [(0, 0, 0)], [(0, 0)], "0\n"),
        # parallel edges: lightest last
        (2, [(0, 1, 9), (0, 1, 5), (0, 1, 7)], [(0, 1)], "5\n"),
        # zero-weight cycle
        (3, [(0, 1, 0), (1, 2, 0), (2, 0, 0)], [(0, 2), (2, 1)], "0\n0\n"),
        # longer path lighter than a shorter one
        (3, [(0, 2, 100), (0, 1, 1), (1, 2, 1)], [(0, 2)], "2\n"),
        # lightest edge first misses the best path
        (4, [(0, 1, 1), (0, 2, 2), (1, 3, 100), (2, 3, 1)],
         [(0, 3)], "3\n"),
        # huge answers past 2**53
        (3, [(0, 1, 10**12), (1, 2, 10**12)], [(0, 2)], "2000000000000\n"),
        (2, [(0, 1, 2**53 + 1)], [(0, 1)], "9007199254740993\n"),
        # repeated identical queries
        (2, [(0, 1, 4)], [(0, 1), (0, 1), (1, 0)], "4\n4\n-1\n"),
        # one-way edge only
        (2, [(1, 0, 3)], [(0, 1), (1, 0)], "-1\n3\n"),
    ]
    for n, edges, queries, want in cases:
        got = run_solver(to_input(n, edges, queries))
        assert got == want, f"{n} {edges} {queries}: got {got!r} want {want!r}"
    print("hand-made edge cases: OK")


def bench():
    ex_in = KIT / "examples" / "input"
    t0 = time.perf_counter()
    got = run_solver_file(ex_in / "p1-practice.in", ROOT / "tests" / "p1-practice.out")
    dt = time.perf_counter() - t0
    want = (KIT / "examples" / "reference" / "p1-practice.out").read_text()
    assert got == want
    print(f"practice test (13003 nodes, 27207 edges, 10000 queries): {dt:.3f}s")

    # Large synthetic worst case: max-size sparse graph, few sources.
    rng = random.Random(42)
    n, m, q = 25000, 60000, 50000
    edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 10**9))
             for _ in range(m)]
    sources = [0, 1, 2]
    queries = [(rng.choice(sources), rng.randrange(n)) for _ in range(q)]
    data = to_input(n, edges, queries)
    t0 = time.perf_counter()
    got = run_solver(data)
    dt = time.perf_counter() - t0
    print(f"synthetic max-size (25000 nodes, 60000 edges, 50000 queries, "
          f"3 sources): {dt:.3f}s, {len(got.splitlines())} answers")

    # Many sources case.
    queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(1000)]
    data = to_input(n, edges, queries)
    t0 = time.perf_counter()
    run_solver(data)
    dt = time.perf_counter() - t0
    print(f"many-sources (1000 distinct sources): {dt:.3f}s")


if __name__ == "__main__":
    test_public_examples()
    test_random_small()
    test_random_medium()
    test_edge_cases()
    bench()
    print("ALL TESTS PASSED")
