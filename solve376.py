#!/usr/bin/env python3
"""Erdos #376: exhaustive census of n <= 10^120 with gcd(binomial(2n,n),105)=1.

By Kummer/Lucas, p does not divide binomial(2n,n) iff every base-p digit of n
is at most (p-1)/2.  Hence the target set (including 0) is the intersection of
the restricted-digit sets for bases 3 (digits 0,1), 5 (digits 0,1,2) and
7 (digits 0,1,2,3).

Search: a node stores one digit-cylinder interval per base,
[lo, lo+size-1] with size = base^(remaining digits).  Refining the coarsest
cylinder by its allowed next digit partitions it into disjoint child
cylinders; a child is pruned only when its interval is disjoint from the
common intersection.  Every qualifying n survives in exactly one child at
each split, so the enumeration is complete and duplicate-free.  Singleton
intersections are additionally checked digit by digit from scratch.
"""
import hashlib
import json
import sys
import time
from pathlib import Path

sys.set_int_max_str_digits(10000)
HERE = Path(__file__).resolve().parent
X = 10**120


def digits_ok(n: int) -> bool:
    x = n
    while x:
        if x % 3 == 2:
            return False
        x //= 3
    x = n
    while x:
        if x % 5 > 2:
            return False
        x //= 5
    x = n
    while x:
        if x % 7 > 3:
            return False
        x //= 7
    return True


def search(limit: int):
    init = []
    for b in (3, 5, 7):
        s = 1
        while s <= limit:
            s *= b
        init.append(s)
    # state: (lo3, size3, lo5, size5, lo7, size7)
    stack = [(0, init[0], 0, init[1], 0, init[2])]
    sols = []
    nodes = 0
    allow = (2, 3, 4)
    bases = (3, 5, 7)
    while stack:
        lo3, sz3, lo5, sz5, lo7, sz7 = stack.pop()
        nodes += 1
        lo = lo3 if lo3 >= lo5 else lo5
        if lo7 > lo:
            lo = lo7
        hi = lo3 + sz3 - 1
        h = lo5 + sz5 - 1
        if h < hi:
            hi = h
        h = lo7 + sz7 - 1
        if h < hi:
            hi = h
        if hi > limit:
            hi = limit
        if lo > hi:
            continue
        if lo == hi:
            if digits_ok(lo):
                sols.append(lo)
            continue
        # refine the coarsest cylinder (largest size)
        if sz3 >= sz5 and sz3 >= sz7:
            idx = 0
        elif sz5 >= sz7:
            idx = 1
        else:
            idx = 2
        sizes = (sz3, sz5, sz7)
        los = (lo3, lo5, lo7)
        step = sizes[idx] // bases[idx]
        if step == 0:
            continue
        clo = los[idx]
        for d in range(allow[idx] - 1, -1, -1):
            nlo = clo + d * step
            if nlo > hi or nlo + step - 1 < lo:
                continue
            if idx == 0:
                stack.append((nlo, step, lo5, sz5, lo7, sz7))
            elif idx == 1:
                stack.append((lo3, sz3, nlo, step, lo7, sz7))
            else:
                stack.append((lo3, sz3, lo5, sz5, nlo, step))
    return sorted(sols), nodes


def sha_of(values) -> str:
    h = hashlib.sha256()
    for v in values:
        h.update(str(v).encode())
        h.update(b"\n")
    return h.hexdigest()


def main() -> int:
    t0 = time.time()
    sols, nodes = search(X)
    elapsed = time.time() - t0
    assert sols == sorted(set(sols)), "duplicate or unsorted solutions"
    assert all(digits_ok(n) for n in sols)

    counts = {}
    for e in range(0, 121, 10):
        counts[f"10^{e}"] = sum(1 for n in sols if 1 <= n <= 10**e)
    through_70 = [n for n in sols if n <= 10**70]
    through_100 = [n for n in sols if n <= 10**100]
    extension = [n for n in sols if 10**100 < n <= X]

    # Cross-checks against the previously published table (OEIS A030979
    # b-file, complete through 10^100 as accessed 2026-12-25; hashes as
    # recorded in the erdosproblemaday working report of 2026-07-28).
    assert len(through_70) == 1374, len(through_70)
    assert sha_of(through_70) == (
        "521a96dae129dd7a381c24b0df0a29cc7ad2ac91c59d2b43741d0c45f1f6734e"
    )
    assert len(through_100) == 14274, len(through_100)
    assert sha_of(through_100) == (
        "802a10536581a896b9bb80c0cdc6987341d6382dc27b79738055a870cbc27676"
    )

    summary = {
        "problem": 376,
        "limit": "10^120",
        "count_including_zero": len(sols),
        "count_positive": len(sols) - 1,
        "counts_positive_by_power_of_10": counts,
        "nodes_visited": nodes,
        "elapsed_seconds": round(elapsed, 3),
        "sha256_all_values_including_zero": sha_of(sols),
        "sha256_through_1e70": sha_of(through_70),
        "sha256_through_1e100": sha_of(through_100),
        "extension_count_1e100_to_1e120": len(extension),
        "sha256_extension": sha_of(extension),
        "first_extension_value": str(extension[0]) if extension else None,
        "last_value_le_1e120": str(sols[-1]),
    }
    (HERE / "data").mkdir(exist_ok=True)
    with open(HERE / "data" / "extension_1e100_to_1e120.txt", "w") as f:
        for n in extension:
            f.write(f"{n}\n")
    with open(HERE / "data" / "summary.json", "w") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")
    with open(HERE / "data" / "counts.csv", "w") as f:
        f.write("X,A(X) positive count\n")
        for e in range(0, 121, 10):
            f.write(f"10^{e},{counts[f'10^{e}']}\n")
    print(json.dumps(summary, indent=2))
    print("PASS solve376")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
