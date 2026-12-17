# Exhaustive 584-Curve PARI/GP SEA Check of NIST P-521's Seed Provenance

Within the `srand48(871002724)` byte stream that contains NIST P-521's published seed, were any earlier candidate curves of prime order skipped?

This repository contains the complete, reproducible scripts and exhaustive point-counting results for all **584 quadratic-residue candidate curves** — and their **584 quadratic twists** (**1,168 curves total**) — emitted by POSIX `srand48(871002724)` up to and including NIST's published P-521 seed at block **`S_1135`**.

**Headline result:** Within the `srand48(871002724)` stream, **all 583 earlier candidate curves and all 583 of their quadratic twists have composite order.** Block **`S_1135` (byte offset 22,700)** really was the **very first valid prime-order P-521 curve** produced by the generator.

---

## Plain-English Explanation

### Why people worry about NIST P-521's origin
Elliptic-curve cryptography relies on picking a mathematical equation of the form:

$$y^2 \equiv x^3 - 3x + b \pmod{p}$$

where for P-521 the prime modulus is $p = 2^{521} - 1$.

Unlike Bitcoin's `secp256k1` (which uses the ultra-simple parameters $a = 0, b = 7$), NIST P-521's parameter $b$ looks like a giant random 521-bit number derived by hashing a 20-byte seed (`d09e8800291cb85396cc6717393284aaa0da64ba`) with SHA-1.

For decades, cryptographers have asked a classic "nothing-up-my-sleeve" question: **even if $b$ came from hashing a seed, how do we know the generator did not produce several valid prime-order curves and pick one of them?**

### The 1997 `srand48` timestamp replay
A proposed reconstruction holds that the seeds came from a standard POSIX C random number generator seeded with a Unix timestamp: **`srand48(871002724)`** (`1997-08-08 01:12:04 UTC`). This repository does not establish how the seed was actually generated; it only confirms that the published P-521 seed occurs in this stream and examines the candidates that precede it.

If you replay `srand48(871002724)` from byte 0, taking one byte per `drand48()` call (the top 8 bits of the 48-bit LCG state) and slicing into 20-byte candidate seeds $S_0, S_1, S_2, \dots$:

1. **NIST's exact published P-521 seed appears at block `S_1135`** (byte offsets `22700..22719`).
2. Before hitting `S_1135`, the generator produces **1,135 earlier seeds (`S_0..S_1134`)**.
3. Each seed expands via SHA-1 (FIPS 186 / ANSI X9.62) into a 521-bit integer $c$. For a curve parameter $b$ to exist satisfying $b^2 c \equiv -27 \pmod{p}$, the value $-27/c$ must be a **quadratic residue** mod $p$.
   - Of the 1,136 blocks (`S_0..S_1135`), **552 fail** this quick filter immediately.
   - **584 pass** (`583` earlier candidates plus `S_1135` itself).
4. Because $b^2 \equiv -27/c$ has **two square roots** ($+b$ and $-b$), each candidate defines both a curve $E: y^2 = x^3 - 3x + b$ (with $N$ points) and its **quadratic twist** $E'$ (with $T = 2p + 2 - N$ points).

### What we computed
To test whether *any* earlier candidate could have been accepted (and skipped), we ran **PARI/GP's Schoof–Elkies–Atkin (SEA) point-counting algorithm** (`ellcard`) on **every single one of the 584 quadratic-residue candidates** and tested primality of both the curve order $N$ and twist order $T$:

| Metric | Count |
|---|---|
| Total 20-byte seeds inspected (`S_0..S_1135`) | `1,136` |
| Non-residues (rejected before point counting) | `552` |
| Quadratic-residue candidates (`b²c ≡ -27 mod p`) | `584` (`583` prior + `S_1135`) |
| Total curves + quadratic twists tested for prime order | `1,168` |
| Earlier candidates (`S_0..S_1134`) with prime curve order `N` | **`0`** |
| Earlier candidates (`S_0..S_1134`) with prime twist order `T` | **`0`** |
| `S_1135` curve order `N` | **Prime — matches published NIST P-521 `n` bit-for-bit** |
| `S_1135` parameter `b` | **Matches published NIST P-521 `b` bit-for-bit** |

### What this proves — and what it does *not* prove
- **What it proves:** Given `srand48(871002724)` as the starting RNG state, no earlier candidate in that stream yields a prime-order curve or twist. Every earlier curve and twist failed the prime-order check, so `S_1135` is the first candidate in the stream that passes it.
- **What it does *not* prove:** It cannot by itself prove that the author did not try *other* starting timestamps (before `871002724`) and discard earlier runs. It settles the intra-run question exhaustively.

---

## Files in This Repository

- `seedspace.py` — Short pure-Python implementation of POSIX `srand48(871002724)`, FIPS 186 / ANSI X9.62 SHA-1 expansion, and the Euler quadratic-residue test.
- `run.sh` — PARI/GP (`gp`) SEA point-counting wrapper (`ellcard`) printing `k N isprime(N) isprime(twist) b`. *(Note: 26 of the 584 curves exceeded PARI's default 256 MB stack and were rerun with `GPSTACK=1G`.)*
- `results_584.tsv` — Complete sorted table of all 584 quadratic-residue candidates (`k`, `byte_offset`, `seed_hex`, exact 157-digit `curve_order_N`, `is_prime_N`, `is_prime_twist`, `b`).
- `verify.py` — Fast offline checker verifying `results_584.tsv` against `seedspace.py` and NIST P-521 constants.
- `SHA256SUMS` — SHA-256 checksums for all files.

---

## Reproducing / Spot-Checking Yourself

1. **Verify the dataset consistency in < 1 second (Python 3 only):**
   ```bash
   python3 verify.py
   ```
2. **Independently spot-check any candidate `k` with PARI/GP (`apt install pari-gp` / `brew install pari`):**
   ```bash
   # Example: verify k=1135 (NIST P-521) or any earlier candidate from results_584.tsv
   python3 -c '
   import seedspace
   p = 2**521 - 1
   k = 1135
   c = seedspace.expand_c(seedspace.seeds(871002724, 1136)[k])
   print((-27 * pow(c, -1, p)) % p)
   ' | xargs -I{} ./run.sh 1135 {}
   ```
   *(Output columns: `k`, `N`, `isprime(N)` = `1`, `isprime(twist)` = `0`, `b`.)*

3. **Full exhaustive rerun:** Running `./run.sh` across all 584 candidates is parallelizable per candidate (use `GPSTACK=1G` for the 26 stack-heavy curves).

---

*Generated as part of independent P-521 provenance verification for [shrincs.review](https://shrincs.review). Released under the MIT License.*
