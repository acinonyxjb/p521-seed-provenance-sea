#!/usr/bin/env python3
"""Verify the 584-curve PARI/GP SEA dataset against NIST P-521 and POSIX srand48(871002724)."""
import sys
import seedspace

P521_P = 2**521 - 1
P521_N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
P521_B = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
P521_SEED = "d09e8800291cb85396cc6717393284aaa0da64ba"

seeds = seedspace.seeds(871002724, 1136)
expected_qr = {}
for k, sd in enumerate(seeds):
    c = seedspace.expand_c(sd)
    if seedspace.qr(c):
        expected_qr[k] = (-27 * pow(c, -1, P521_P)) % P521_P

assert len(expected_qr) == 584, f"expected 584 QR candidates, got {len(expected_qr)}"
assert 1135 in expected_qr
assert seeds[1135].hex() == P521_SEED

seen = {}
with open("results_584.tsv") as f:
    header = f.readline()
    for line in f:
        k_s, off_s, hex_s, N_s, pn_s, pt_s, b_s = line.strip().split("\t")
        k, off, N, pn, pt, b = int(k_s), int(off_s), int(N_s), int(pn_s), int(pt_s), int(b_s)
        assert off == 20 * k
        assert hex_s == seeds[k].hex()
        assert pow(b, 2, P521_P) == expected_qr[k], f"b^2 mismatch at k={k}"
        seen[k] = (N, pn, pt, b)

assert set(seen.keys()) == set(expected_qr.keys()), "missing or extra candidate rows"
prime_curves = [k for k, (N, pn, pt, b) in seen.items() if pn == 1]
prime_twists = [k for k, (N, pn, pt, b) in seen.items() if pt == 1]
assert prime_curves == [1135], f"unexpected prime curve orders: {prime_curves}"
assert prime_twists == [], f"unexpected prime twist orders: {prime_twists}"
assert seen[1135][0] == P521_N, "k=1135 curve order does not match NIST P-521 n"
assert seen[1135][3] == P521_B, "k=1135 b does not match NIST P-521 b"

print("OK: All 584 QR candidates (1,168 curves + twists) verified.")
print("  - S_0..S_1134: 583 QR curves + 583 twists => 0 prime-order curves")
print("  - S_1135 (offset 22700): exact NIST P-521 seed, b, and prime order n")
