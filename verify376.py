#!/usr/bin/env python3
"""Independent verification for publish-376 (second implementation).

Differences from solve376.py:
  * search refines the cylinder with the largest prospective child step
    (size/base) instead of the largest cylinder;
  * membership is tested with Legendre's formula for v_p(binomial(2n,n)),
    not with digit predicates;
  * a brute-force Legendre scan of 0 <= n <= 200000 is compared with the
    search output prefix;
  * negative controls: tampered values/counts/hashes must be rejected.
"""
import hashlib
import json
import sys
import time
from pathlib import Path

sys.set_int_max_str_digits(10000)
HERE = Path(__file__).resolve().parent
X = 10**120


def vp_binom2n(n: int, p: int) -> int:
    """v_p(binomial(2n,n)) via Legendre's formula."""
    total = 0
    q = p
    while q <= 2 * n:
        total += (2 * n) // q - 2 * (n // q)
        if q > (2 * n) // p:
            break
        q *= p
    return total


def legendre_ok(n: int) -> bool:
    return all(vp_binom2n(n, p) == 0 for p in (3, 5, 7))


def search_alt(limit: int):
    init = []
    for b in (3, 5, 7):
        s = 1
        while s <= limit:
            s *= b
        init.append(s)
    stack = [(0, init[0], 0, init[1], 0, init[2])]
    sols = []
    nodes = 0
    allow = (2, 3, 4)
    bases = (3, 5, 7)
    while stack:
        lo3, sz3, lo5, sz5, lo7, sz7 = stack.pop()
        nodes += 1
        lo = max(lo3, lo5, lo7)
        hi = min(lo3 + sz3 - 1, lo5 + sz5 - 1, lo7 + sz7 - 1, limit)
        if lo > hi:
            continue
        if lo == hi:
            if legendre_ok(lo):
                sols.append(lo)
            continue
        steps = (sz3 // 3, sz5 // 5, sz7 // 7)
        idx = max(range(3), key=lambda i: steps[i])
        step = steps[idx]
        if step == 0:
            continue
        los = (lo3, lo5, lo7)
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
    summary = json.loads((HERE / "data" / "summary.json").read_text())
    extension_file = [
        int(line)
        for line in (HERE / "data" / "extension_1e100_to_1e120.txt")
        .read_text()
        .split()
    ]

    # 1. Brute-force Legendre scan prefix.
    brute = [n for n in range(200001) if legendre_ok(n)]
    print(f"brute Legendre scan 0..200000: {len(brute)} values")

    # 2. Full second search with different refinement rule.
    t0 = time.time()
    sols, nodes = search_alt(X)
    print(f"alt search: {len(sols)} values incl 0, {nodes} nodes, "
          f"{time.time()-t0:.1f}s")
    assert sols[: len(brute)] == brute, "prefix mismatch vs brute scan"
    assert len(sols) == summary["count_including_zero"]
    assert sha_of(sols) == summary["sha256_all_values_including_zero"]
    extension = [n for n in sols if 10**100 < n <= X]
    assert extension == extension_file, "extension file mismatch"
    assert sha_of(extension) == summary["sha256_extension"]
    assert str(sols[-1]) == summary["last_value_le_1e120"]

    # 3. Every extension value checked by Legendre valuations.
    assert all(legendre_ok(n) for n in extension)
    print(f"Legendre check passed for all {len(extension)} extension values")

    # 4. Negative controls: each tampering must be detected.
    controls = 0
    if extension:
        tampered = extension[0] + 1
        # n+1 of a solution need not fail Legendre in principle; use a
        # value with a forbidden digit instead: 2 (base-3 digit 2).
        assert not legendre_ok(2)
        controls += 1
        bad_list = extension[:-1] + [extension[-1] + 2]
        assert sha_of(bad_list) != summary["sha256_extension"]
        controls += 1
        assert len(extension) + 1 != summary["extension_count_1e100_to_1e120"]
        controls += 1
    assert not legendre_ok(3)   # binomial(6,3)=20, divisible by 5
    assert not legendre_ok(5)   # binomial(10,5)=252, divisible by 3 and 7
    controls += 2
    print(f"negative controls rejected as required: {controls}")
    print("PASS verify376")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
