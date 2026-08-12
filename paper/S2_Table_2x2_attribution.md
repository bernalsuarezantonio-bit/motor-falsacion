# S2 Table (alt. S2 Fig). 2 × 2 attribution: superadditive margin by architecture × measurement.

Reformatted verbatim from `outputs/tabla_2x2_superaditividad.txt` (commit `ee305d1`).
**No new computation was performed.** No figure file exists for this comparison in the
repository; rendering it as a figure would require executing a plotting step (see
NUMBERS.md, D-11).

**Metric.** Strict superadditive margin on hopelessness,
`margin = deficit(chimera) − [deficit(beck) + deficit(rumination)]`, with subclinical
Beck (β = 0.4) plus rumination. Block world. Induction lengths L = 60 / 80 / 100 / 120.
Agent seeds 0–5. Identical measurement harness in all four cells; only ENGINE and WINDOW
vary.

**Engines.** single-channel = commit `207fbbf` (read-only worktree, deleted after
measuring); multichannel = motor-v2 (M1/M2b). `src/motor` of motor-v2 untouched.

| Architecture | Measurement | L=60 | L=80 | L=100 | L=120 | Cell max |
|---|---|---|---|---|---|---|
| Single-channel | old (test = 200) | +0.354 | +0.372 | +0.256 | +0.245 | **+0.372** |
| Single-channel | clean (W = 600) | +0.149 | +0.280 | +0.294 | +0.359 | **+0.359** |
| Multichannel | old (test = 200) | −0.019 | +0.003 | +0.076 | −0.011 | **+0.076** |
| Multichannel | clean (W = 600) | +0.005 | +0.019 | −0.007 | +0.018 | **+0.019** |

**Reading (as recorded in the artifact).** Holding measurement fixed and changing
architecture kills the superadditivity under both windows (+0.37 → +0.08 old;
+0.36 → +0.02 clean). Holding architecture fixed and changing measurement does not
(single-channel keeps it strong, +0.37 → +0.36, all cells > +0.14; multichannel stays
≈ 0). The factor that eliminates chimeric superadditivity is multichannel decoupling,
not the persistence measurement.

**Regional companion** — from `outputs/region_superaditividad.txt` (`482f8f8`),
β × r grid, block world, clean measurement, seeds 0–5:

| Architecture | Grid | Margin range | frac > 0.05 | frac > 0.15 | Median |
|---|---|---|---|---|---|
| Multichannel | 14 × 14 | −0.009 … +0.117 | 14 % | 0 % | +0.016 |
| Single-channel (`207fbbf`) | 10 × 10 | −0.001 … +0.602 | 77 % | 66 % | +0.327 |
