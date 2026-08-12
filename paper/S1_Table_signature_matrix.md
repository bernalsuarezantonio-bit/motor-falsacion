# S1 Table. Mechanism × dimension signature matrix, Study 1.

Reformatted verbatim from `outputs/matriz_discriminante.txt` on branch `main`
(commit `00664f4`). **No new computation was performed.**

**Seed provenance (important).** This matrix comes from the calibration partition
(seeds 0–5), not from the reserved partition 100–199. Commit `00664f4` states
"Calibración sobre semillas 0-5". No output of the Study 1 confirmatory run over seeds
100–199 is committed to the repository (see NUMBERS.md, D-6 and D-7).

Engine: single channel, `p_act = σ(8.0 · (C_d · R − 0.15))` (`src/motor/policy.py`, `00664f4`).

| Mechanism | Anhedonia | Hopelessness | Passivity | Negativity |
|---|---|---|---|---|
| null | 0.13 (OFF) | 0.18 (OFF) | 0.24 (OFF) | 0.00 (OFF) |
| seligman | 0.17 (OFF) | 0.73 (**ON**) | 0.70 (**ON**) | 0.00 (OFF) |
| lewinsohn | 0.55 (**ON**) | 0.31 (OFF) | 0.65 (**ON**) | 0.00 (OFF) |
| rumiacion | 0.17 (OFF) | 0.36 (OFF) | 0.40 (ambiguous) | 0.00 (OFF) |
| beck | 0.15 (OFF) | 0.77 (**ON**) | 0.68 (**ON**) | 0.68 (**ON**) |

Dead-band thresholds (off_max, on_min) per dimension: anhedonia = (0.24, 0.28),
hopelessness = (0.45, 0.55), passivity = (0.35, 0.45), negativity = (0.25, 0.45).
Only preregistered cells (`EXPECTED_ONOFF`) are evaluated; overlap in non-committed
cells is left free. Source file records: "Coincide con preregistro: SÍ".

**Companion (treatment matrix, same provenance)** — from `outputs/matriz_tratamientos.txt`
(`00664f4`); recovery = mean engagement in the `post` phase, no intervention; `*` = paired
treatment.

| Mechanism / treatment | control | reward | bias | Paired − max crossed |
|---|---|---|---|---|
| seligman | 0.87\* | 0.75 | 0.69 | +0.12 |
| lewinsohn | 0.84 | 0.97\* | 0.58 | +0.12 |
| beck | 0.53 | 0.55 | 0.97\* | +0.43 |

Diagonal dominance holds in all three rows at this operating point. The preregistered H6
criterion additionally required paired > max crossed **+ 0.05**
(`docs/PREREGISTRO.md` §3, `00664f4`).
