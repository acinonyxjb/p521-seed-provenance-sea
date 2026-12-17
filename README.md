# Exhaustive 584-Curve PARI/GP SEA Check of NIST P-521's Seed Provenance

Within the `srand48(871002724)` byte stream that contains NIST P-521's published seed, were any earlier candidate curves of prime order skipped?

This repository contains the complete, reproducible scripts and exhaustive point-counting results for all **584 quadratic-residue candidate curves** — and their **584 quadratic twists** (**1,168 curves total**) — emitted by POSIX `srand48(871002724)` up to and including NIST's published P-521 seed at block **`S_1135`**.

**Headline result:** Within the `srand48(871002724)` stream, **all 583 earlier candidate curves and all 583 of their quadratic twists have composite order.** Block **`S_1135` (byte offset 22,700)** really was the **very first valid prime-order P-521 curve** produced by the generator.

---

## Historical Context: Who Defined P-521, When, and Why People Worried

- **Who & when:** The NIST prime elliptic curves (`P-192`, `P-224`, `P-256`, `P-384`, and **`P-521`**) were generated in **1997** by NSA mathematician **Jerry Solinas** for ANSI X9.62 and standardized by NIST in **FIPS 186-2 (published February 2000)** (later carried into FIPS 186-4/5 and NIST SP 800-186).
- **The 25-year mystery:** Every NIST prime curve comes with a 20-byte "verifiably random" SHA-1 seed (`d09e8800291cb85396cc6717393284aaa0da64ba` for P-521) that hashes to the curve parameter $b$. Because the original seed-generation script was never published — and Solinas reportedly recalled only vague memories of hashing an English phrase — cryptographers spent 25 years wondering whether the seeds hid secret curve cherry-picking or a backdoor.
- **The seed-origin bounty and the `drand48` reconstruction (as reported):** Cryptographer Filippo Valsorda posted a public bounty for the origin of the NIST curve seeds. A subsequently reported reconstruction holds that the seeds appear in the byte stream of the standard C library PRNG **`drand48`** seeded with Unix timestamps from that period, rather than being hashes of English phrases. *This repository checks only P-521 and does not independently verify the reconstruction for the other curves or how the original 1997 code worked.*
- **P-521's timestamp:** `871002724` corresponds to **August 8, 1997, 01:12:04 UTC**. Replaying POSIX `srand48(871002724)` (1 byte per `drand48()` call, top 8 bits of the 48-bit LCG state) hits NIST's exact published P-521 seed at 20-byte block **`S_1135`** (bytes `22700..22719`).

---

## Plain-English Explanation of the Check

Elliptic-curve cryptography over P-521 uses an equation of the form:

$$y^2 \equiv x^3 - 3x + b \pmod{p}, \qquad p = 2^{521} - 1$$

To check whether *any* earlier block in the `srand48(871002724)` stream could have produced a valid prime-order curve that was skipped:

1. **Stream slicing (`byte_offset = 20 × k`):** Each iteration `k = 0, 1, 2, …, 1135` consumes the next 20 bytes from `drand48()` as candidate seed $S_k$. Because `22,700` is an exact multiple of 20 (`1135 × 20`), the stream aligns cleanly to 20 bytes per candidate.
2. **SHA-1 expansion & quadratic-residue filter:** Each 20-byte seed expands via SHA-1 (ANSI X9.62 / FIPS 186) into a 521-bit integer $c$. For $b^2 c \equiv -27 \pmod{p}$ to have a solution, $-27/c$ must be a quadratic residue mod $p$.
   - **552** of the 1,136 blocks (`S_0..S_1135`) fail immediately.
   - **584** pass (`583` earlier candidates plus `S_1135`).
3. **Exact point counting via SEA (Schoof–Elkies–Atkin):** A curve over $p = 2^{521} - 1$ has roughly $6.86 \times 10^{156}$ points — impossible to count by brute force. The **SEA algorithm** (implemented in PARI/GP's `ellcard`) computes the exact point count $N$ modulo small primes $\ell$ and stitches them together via the Chinese Remainder Theorem.
4. **Both sign choices ($+b$ and $-b$):** Because $b^2 \equiv -27/c$ has two square roots, checking primality of both the curve order $N$ and its **quadratic twist** order $T = 2p + 2 - N$ exhaustively covers both signs.

### Summary of Results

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

**Statistical sanity check:** A random 521-bit integer is prime with probability about $1 / \ln(2^{521}) \approx 1/361$. At that naive rate, the chance of no prime among the 1,167 orders tested before `S_1135`'s $N$ would be about 4%. Elliptic-curve orders are, however, less likely to be prime than random integers of the same size, because small primes divide them more often (Galbraith–McKee). With their constant of about 0.44, the per-order rate drops to roughly $1/820$ and the chance of a gap this long rises to about 24%. The first hit at the 584th quadratic-residue candidate is therefore unremarkable under that model.

### What this proves — and what it does *not* prove
- **What it proves:** Within the `srand48(871002724)` byte stream, **zero earlier curves or twists had prime order**. No valid prime-order P-521 curve was skipped inside that run before `S_1135`.
- **What it does *not* prove:** This replay alone does not prove how the original 1997 code was written or whether earlier timestamps before `871002724` were tried and discarded. It exhaustively settles the intra-run question for `srand48(871002724)`.

---

## Hardware, Measured 2026 Timing, and 1997 Comparison

### Measured 2026 Run (This Repository)
- **Hardware:** Linux x86_64 container with **8 CPUs** allotted, on a host with an **AMD EPYC 4545P** (16 Zen 5 cores / 32 threads).
- **Software:** **PARI/GP 2.17.2** `ellcard` (SEA) + Python 3; candidates run in parallel with `xargs -P`.
- **Measured wall-clock runtime** (from job start/end timestamps on Dec 16–17, 2026):
  - **Pass 1 (all `584` candidates, default 256 MB PARI stack, 6 parallel workers; `558` completed):** `51m 25s` (`23:07:36` → `23:59:01 EST`)
  - **Pass 2 (the `26` stack-heavy curves rerun with `GPSTACK=1G`, 4 parallel workers):** `5m 01s` (`23:59:22` → `00:04:23 EST`)
  - **Total wall-clock time:** **`~56 minutes 26 seconds`**, i.e. at most about **5.5 core-hours** of worker time (an average of roughly 35 seconds per curve). Per-curve times were not recorded individually.
- **Scaling:** All 584 candidate curves are independent, so the check parallelizes per curve; with one core per curve, wall-clock time would be bounded by the slowest single curve (not measured here).

### Rough Estimate: How Long in August 1997?
In August 1997, top Unix workstations (e.g. Sun UltraSPARC-II ~300 MHz, DEC Alpha 21164 ~500 MHz, Pentium II ~266–300 MHz) were roughly **50×–150× slower per core** than a 2026 Zen 5 core (clock speed, IPC, native 64-bit arithmetic, plus nearly 30 years of PARI/GP SEA optimizations):

- **Full exact point-counting on all 584 curves** (what we computed here) would, scaling the measured ~5.5 core-hours by 50×–150×, plausibly have taken **roughly 2–5 weeks of single-CPU time** in 1997 (an estimate, not a measurement).
- **Early abort (how a 1997 search could have been cheaper):** A search for a prime-order curve does not need the exact order of every composite candidate; an SEA implementation can stop as soon as it finds a small prime $\ell$ dividing $N$, which rules out most composite candidates quickly. Whether the 1997 generation actually did this is not known from this data. As a rough, unmeasured estimate, a search over ~1,100 candidates with early abort would plausibly fit into hours to days on a single 1997 workstation.

---

## Files & Column Reference

- `seedspace.py` — 19-line pure-Python implementation of POSIX `srand48(871002724)`, ANSI X9.62 / FIPS 186 SHA-1 expansion, and the Euler quadratic-residue test.
- `run.sh` — PARI/GP (`gp`) SEA wrapper printing `k N isprime(N) isprime(twist) b`.
- `results_584.tsv` — Sorted table of all 584 quadratic-residue candidates:
  - `k`: 0-based candidate index (`1..1135`, skipping the 552 non-residues)
  - `byte_offset`: exact byte position (`20 × k`) in the `srand48(871002724)` stream
  - `seed_hex`: 20-byte (40-hex-char) seed at that offset (`d09e8800…` at `k=1135`)
  - `curve_order_N`: exact 157-digit point count $N$ on $y^2 = x^3 - 3x + b$ *(all rows share the first 77 digits `6864797660…` due to Hasse's theorem $|N - (p+1)| \le 2\sqrt{p}$)*
  - `is_prime_N`: `1` iff $N$ is prime (`1` only at `k=1135`)
  - `is_prime_twist`: `1` iff twist order $T = 2p + 2 - N$ is prime (`0` across all 584 rows)
  - `b`: 521-bit curve constant $b$
- `verify.py` — Fast offline checker verifying `results_584.tsv` against `seedspace.py` and NIST P-521 constants.
- `SHA256SUMS` — SHA-256 checksums for all files.

---

## Reproducing / Spot-Checking Yourself

1. **Verify dataset consistency in < 1 second (Python 3 only):**
   ```bash
   python3 verify.py
   ```
2. **Spot-check any candidate `k` independently with PARI/GP (`apt install pari-gp` / `brew install pari`):**
   ```bash
   python3 -c '
   import seedspace
   p = 2**521 - 1
   k = 1135
   c = seedspace.expand_c(seedspace.seeds(871002724, 1136)[k])
   print((-27 * pow(c, -1, p)) % p)
   ' | xargs -I{} ./run.sh 1135 {}
   ```

---

*Generated as part of independent P-521 provenance verification for [shrincs.review](https://shrincs.review). Released under the MIT License.*
