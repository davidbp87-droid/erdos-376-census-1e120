# Erdős Problem #376 — exhaustive census of n ≤ 10^120 with gcd(binomial(2n,n), 105) = 1

> **Correction / citation update (2026-12-26).** This is **not new** (submission m46mjk): K. D. Amodei, Zenodo record 24895098 (6 December 2026), already gave the same figure, and a 24 December 2026 submission goes to 10^200. Present this package as an independent confirmation only; all 'new values'/'extension is new' wording below is withdrawn. This correction supersedes any contrary novelty, priority, sharpness or wording claim anywhere below in this package. Signed: David Balsa <davidbp87@gmail.com>. Consent to publish: yes. AI disclosure: prepared with Muse Spark 1.3; David Balsa did not personally check this work. No peer review. Finite partial result only — not a complete solution and not prize-eligible.


**Status: PARTIAL finite result. This is not a complete solution of Erdős
Problem #376 and is not prize-eligible.** Whether there are infinitely many
such n remains open (Graham offered $1000 for settling finiteness vs
infinitude, per OEIS A030979; no claim on that question is made here).
This package only extends the exact finite census.

## Exact statement

Erdős Problem #376 (erdosproblems.com/376): are there infinitely many n
such that binomial(2n, n) is coprime to 105 = 3·5·7? By Kummer's theorem,
an odd prime p does not divide binomial(2n, n) iff every base-p digit of n
is at most (p−1)/2. So the target set is the intersection of the
restricted-digit sets: base 3 digits ∈ {0,1}, base 5 digits ∈ {0,1,2},
base 7 digits ∈ {0,1,2,3}. The two-prime case is known to be infinite
(Erdős–Graham–Ruzsa–Straus 1975); the three-prime case 105 is open.
OEIS A030979 lists these n (including 0).

## Result (computed 2026-12-25)

Exhaustive enumeration gives, including n = 0:

- **95,861 values n ≤ 10^120** (95,860 positive);
- A(10^100) = 14,273 positive, reproducing the previously published census
  exactly (count and SHA-256 of the value list both match);
- **81,587 values (not new; see correction above) in (10^100, 10^120]**, listed in
  `data/extension_1e100_to_1e120.txt`;
- first value in the interval:
  18094697747096235766302058692996337413221732136981477790899093816219260589526431650221395326525412627
- largest value ≤ 10^120:
  30692244084314104463565956540148888038621854333572587176001707775680984178908676909714901623758772844402810883910179651
- SHA-256 of the newline-separated decimal list of all 95,861 values
  (including 0): `8003cab1fa344d2128881e3236b320a49d3ee8708501e167478d1c434ad7d369`
- SHA-256 of the 81,587-value extension alone:
  `f91f5a2dd28f21ec420316be3146da84d8cb64dfaaccbdb3a885c8819034ba99`

Positive counts A(10^e): e=0: 1; 10: 14; 20: 61; 30: 134; 40: 175;
50: 357; 60: 698; 70: 1,373; 80: 4,833; 90: 10,214; 100: 14,273;
110: 24,130; 120: 95,860. (See `data/counts.csv`, `data/summary.json`.)

Prior frontier: OEIS A030979's b-file (Links, accessed 2026-12-25) is
complete through 10^100 with 14,274 terms including 0 (table by Jayson
Croom; first 1,374 terms from Christopher E. Thompson, complete through
10^70). The erdosproblemaday working report on #376 (2026-07-28) computed
the same census through 10^100. The extension to 10^120 is an independent confirmation relative to
that public table; no claim is made that no private computation exists.
A finite census, however long, does not decide infinitude.

## Method (`solve376.py`)

A search node stores one digit-cylinder interval per base,
[lo, lo+size−1] with size = base^(remaining digits). Refining the coarsest
cylinder by its allowed next digit partitions it into disjoint child
cylinders; a child is pruned only when disjoint from the common
intersection of the three cylinders (clipped to [0, 10^120]). Every
qualifying n survives in exactly one child at each split, so the
enumeration is complete and duplicate-free by induction. Singleton
intersections are checked digit by digit from scratch. The primary search
visited 25,053,959 nodes.

Internal cross-checks in `solve376.py`: the sublists through 10^70 and
10^100 reproduce the published counts (1,374 and 14,274 including 0) and
their recorded SHA-256 hashes exactly.

## Verification (`verify376.py`, second implementation)

- Full re-enumeration to 10^120 with a different refinement rule (largest
  prospective child step instead of largest cylinder); identical count,
  identical SHA-256, identical extension list.
- Membership tested with Legendre's formula for v_p(binomial(2n, n)),
  p ∈ {3, 5, 7}, not with digit predicates; applied to every extension
  value.
- Brute-force Legendre scan of 0 ≤ n ≤ 200,000 compared with the search
  prefix.
- Negative controls: tampered extension list/hash/count and known
  non-members (n = 2, 3, 5) are rejected as required.

## Novelty check (2026-12-25)

Searched 2026-12-25: no submission on #376 was found on erdosproblemaday
(only its July 2026 working report, census through 10^100), and no
December 2026 Zenodo record on #376 was found. OEIS A030979 page, Links
and b-file frontier checked 2026-12-25: complete through 10^100
(14,274 terms). A December 2026 Palomar-registry formalization covers only
the known two-prime variant, not 105. This problem has therefore been
touched before (July 2026 working report); it is not untouched, only
without a located reader submission or December 2026 Zenodo deposit.

## Reproduction

```
nice -n 19 python3 solve376.py    # writes data/{summary.json,counts.csv,extension_1e100_to_1e120.txt}
nice -n 19 python3 verify376.py   # independent checks, prints PASS
```

Pure Python 3 standard library. Runtime on the shared VM 2026-12-25:
solve ≈ 232 s internal elapsed and verify ≈ 570 s (both nice -n 19
while other fronts shared the CPU; uncontended runs are faster).

## Disclosure

Produced with Muse (Meta) Spark 1.3 under the direction of David Balsa
<davidbp87@gmail.com>, who authorized the work and its publication and did
not personally check the computation. Not peer reviewed. PARTIAL finite
result only; not a solution of #376 and not prize-eligible.
