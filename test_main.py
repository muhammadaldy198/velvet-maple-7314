import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
from main import solve_text


def bellman_ford(n, edges, queries):
    out = []
    for s, t in queries:
        if s == t:
            out.append(0)
            continue
        d = [None] * n
        d[s] = 0
        for _ in range(n):
            changed = False
            for u, v, w in edges:
                if d[u] is not None and (d[v] is None or d[u] + w < d[v]):
                    d[v] = d[u] + w
                    changed = True
            if not changed:
                break
        out.append(-1 if d[t] is None else d[t])
    return out


def check(n, edges, queries, expected=None):
    lines = [f"{n} {len(edges)} {len(queries)}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    lines += [f"{s} {t}" for s, t in queries]
    got = solve_text("\n".join(lines) + "\n")
    want = expected if expected is not None else bellman_ford(n, edges, queries)
    assert got == want, (got, want)
    return got


def test_public_ex1():
    check(4, [(0, 1, 5), (1, 2, 3), (0, 2, 20), (2, 3, 7)],
          [(0, 3), (3, 0)], [15, -1])


def test_single_node_no_edges():
    check(1, [], [(0, 0)], [0])


def test_no_edges_s_equals_t_and_unreachable():
    check(5, [], [(2, 2), (0, 4), (4, 0)], [0, -1, -1])


def test_source_equals_target_with_self_loop():
    check(2, [(0, 0, 7), (0, 1, 3)], [(0, 0), (1, 1)], [0, 0])


def test_one_way_edge():
    check(2, [(0, 1, 9)], [(0, 1), (1, 0)], [9, -1])


def test_parallel_edges_lightest_any_position():
    check(6, [(0, 1, 5), (0, 1, 2), (0, 1, 9),
              (2, 3, 2), (2, 3, 5), (2, 3, 9),
              (4, 5, 9), (4, 5, 5), (4, 5, 2)],
          [(0, 1), (2, 3), (4, 5)], [2, 2, 2])


def test_zero_weight_edge_and_zero_cycle():
    check(5, [(0, 1, 0), (1, 2, 0), (2, 1, 0), (2, 3, 0), (3, 4, 6)],
          [(0, 4), (0, 2), (2, 0)], [6, 0, -1])


def test_longer_path_lighter_than_shorter():
    check(5, [(0, 4, 100), (0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 4, 1)],
          [(0, 4)], [4])


def test_lightest_first_edge_misses():
    # Greedy lightest edge out of 0 (to 1, w1) is a dead end for the best route.
    check(4, [(0, 1, 1), (0, 2, 2), (2, 3, 2), (1, 3, 50)],
          [(0, 3)], [4])


def test_node_first_reached_by_heavier_edge():
    check(4, [(0, 1, 10), (0, 2, 1), (2, 1, 1), (1, 3, 1)],
          [(0, 1), (0, 3)], [2, 3])


def test_big_answers_exact():
    check(6, [(0, 1, 1000000000), (1, 2, 1),
              (2, 3, 2147483647), (3, 4, 1),
              (4, 5, 1000000000000)],
          [(0, 2), (0, 4), (4, 5)], [1000000001, 3147483649, 1000000000000])


def test_answer_past_2pow53_chain():
    n = 20001
    edges = [(i, i + 1, 10**12) for i in range(n - 1)]
    check(n, edges, [(0, n - 1), (0, 10000)], [20000 * 10**12, 10000 * 10**12])


def test_source_no_out_edge_and_same_target_three_sources():
    check(4, [(1, 3, 5), (2, 3, 7)], [(0, 3), (1, 3), (2, 3), (0, 0)],
          [-1, 5, 7, 0])


def test_chain_against_id_order():
    check(5, [(4, 3, 1), (3, 2, 1), (2, 1, 1), (1, 0, 1)],
          [(4, 0), (0, 4)], [4, -1])


def test_repeated_queries_and_self_loop_only():
    check(3, [(1, 1, 0), (1, 2, 4)], [(1, 2), (1, 2), (2, 2), (1, 2)],
          [4, 4, 0, 4])


def test_weighted_not_fewest_edges():
    check(4, [(0, 3, 10), (0, 1, 3), (1, 2, 3), (2, 3, 3)], [(0, 3)], [9])


def test_random_against_bellman_ford():
    rng = random.Random(20261209)
    for trial in range(300):
        n = rng.randint(1, 40)
        m = rng.randint(0, 120)
        edges = []
        for _ in range(m):
            w = rng.choice([0, 0, 1, 2, 3, rng.randint(0, 10**12)])
            edges.append((rng.randrange(n), rng.randrange(n), w))
        q = rng.randint(1, 30)
        queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(q)]
        check(n, edges, queries)


def test_random_small_weights_against_bellman_ford():
    # Dial-range weights 0..64 exercise the bucket path if one is selected.
    rng = random.Random(777)
    for trial in range(200):
        n = rng.randint(2, 60)
        m = rng.randint(0, 200)
        edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 64))
                 for _ in range(m)]
        queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(20)]
        check(n, edges, queries)


def test_file_contract_subprocess():
    with tempfile.TemporaryDirectory() as td:
        inp = Path(td) / "case.in"
        outp = Path(td) / "case.out"
        inp.write_text("4 4 2\n0 1 5\n1 2 3\n0 2 20\n2 3 7\n0 3\n3 0\n")
        r = subprocess.run([sys.executable, str(ROOT / "main.py"), str(inp), str(outp)],
                           capture_output=True, text=True, timeout=30)
        assert r.returncode == 0, r.stderr
        assert outp.read_text() == "15\n-1\n"
        # second run byte-identical
        outp2 = Path(td) / "case2.out"
        r2 = subprocess.run([sys.executable, str(ROOT / "main.py"), str(inp), str(outp2)],
                            capture_output=True, text=True, timeout=30)
        assert r2.returncode == 0, r2.stderr
        assert outp2.read_bytes() == outp.read_bytes()


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("ok", t.__name__)
    print(f"{len(tests)} tests passed")
