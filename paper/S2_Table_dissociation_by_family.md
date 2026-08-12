# S2 Table. Treatment dissociation by adversity structure, Study 2 confirmatory.

Reformatted verbatim from `outputs/confirmatorio_v2_primaria.txt` (commit `b2a4b5e`).
**No new computation was performed.**

Protocol (sealed in `docs/PREREGISTRO_v2.md`, tag `v2.1-prereg-sealed`):
`config_seed = 2026`, 1,000 configurations per family drawn from the M3 nuisance-parameter
space (`RANGOS`), clean persistence window W = 600, agent seeds from the reserved block
100–199 (3 per configuration, rotating). Sealed bar: FULL ≥ 75 % per family.

Cell values are the **percentage of configurations** in which the stated dominance holds.
"FULL" = diagonal dominance in all three treatment rows simultaneously. Row columns give
the per-mechanism dominance rate (paired treatment recovers that mechanism more than
either crossed treatment).

| Adversity structure | FULL % | Seligman row % | Lewinsohn row % | Beck row % | §3 verdict |
|---|---|---|---|---|---|
| Block (control) | 85.9 | 87.2 | 99.8 | 97.0 | (a) CONFIRMED |
| Distributed | 82.5 | 83.4 | 100.0 | 96.3 | (a) CONFIRMED |
| Intermittent | 83.3 | 84.5 | 100.0 | 96.1 | (a) CONFIRMED |
| Chronic-diffuse | 81.5 | 82.1 | 100.0 | 96.0 | (a) CONFIRMED |

Global §3 verdict recorded in the artifact: **CONFIRMED** (FULL ≥ 75 % in all four).

**Exploratory calibration reference** (dense M3 sweep, 1,000 configurations per family,
seeds (0, 1, 2), descriptive thresholds) — from `outputs/region_robustez_disociacion.txt`
(`482f8f8`):

| Adversity structure | FULL % | Seligman row % | Lewinsohn row % | Beck row % |
|---|---|---|---|---|
| Block (control) | 89 | 90 | 100 | 98 |
| Distributed | 83 | 84 | 100 | 96 |
| Intermittent | 82 | 83 | 100 | 97 |
| Chronic-diffuse | 80 | 81 | 100 | 95 |

**Note on scope.** The confirmatory run committed row-dominance *rates*, not the raw 3 × 3
treatment × mechanism recovery matrix per family. A raw recovery matrix on reserved seeds
would require executing the engine and was therefore not produced in this verification
pass (see NUMBERS.md, D-10).
