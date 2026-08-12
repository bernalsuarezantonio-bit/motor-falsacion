# NUMBERS.md — verificación numérica del manuscrito contra artefactos commiteados

Pasada de verificación de `paper/manuscript_PLOSONE_motor.md`. **Regla madre:** cada
cifra debe coincidir con un artefacto commiteado; si manuscrito y artefacto difieren,
gana el artefacto.

- Rama de verificación: `motor-v2`, HEAD `4ef8137`.
- Worktree v1 (rama `main`, artefactos del Estudio 1): `../motor-falsacion`, HEAD `bb519ac`.
- Motor congelado: `git diff v2.0-mechanism-frozen -- src/motor/` **vacío** en el momento
  de esta pasada.
- **No se ejecutó ningún experimento en esta pasada.** Solo lectura de artefactos ya
  commiteados. Semillas 100–199 no tocadas.

Convención de rutas: sin prefijo = worktree `motor-v2`; prefijo `main:` = worktree
`motor-falsacion` (rama `main`, Estudio 1).

---

## Tabla de verificación

| # | Cifra en manuscrito | Valor verificado | Artefacto de origen (ruta + commit) | Estado |
|---|---|---|---|---|
| **Abstract** |
| 1 | Study 1: "100 reserved seeds" | semillas reservadas 100–199, n=100 | `main:docs/PREREGISTRO.md` §1–§3 · `00664f4` | OK |
| 2 | "48% of configurations" | 48 % (doble disociación diagonal) | `main:outputs/robustez.txt` · `9b4de3d` | OK (ver D‑1: el referente de la frase) |
| 3 | Study 2: "81.5%–85.9% of configurations" | mín 81.5 % (crónica difusa), máx 85.9 % (control/bloque) | `outputs/confirmatorio_v2_primaria.txt` · `b2a4b5e` | OK |
| **Métodos — Estudio 1** |
| 4 | Partición exploratoria "seeds 0–99" (Estudio 1) | calibración v1 = semillas 0–5; barridos v1 = 0–2 | `main:docs/PLAN.md` (FREEZE) · `main:outputs/robustez.txt` · `00664f4`/`9b4de3d` | **CORREGIDO** |
| 5 | Partición reservada "seeds 100–199" | 100–199, n=100 | `main:docs/PREREGISTRO.md` §1 · `00664f4` | OK |
| 6 | Canal único `engagement = σ(C·R)` | `p_act = σ(k·(C[d]·R − cost))`, `k = 8.0`, `cost = 0.15` | `main:src/motor/policy.py:14` · `00664f4` | **CORREGIDO** (forma exacta) |
| 7 | Anhedonia `(1−R)·C` | `clip((1.0 − R) * C, 0, 1)` | `main:src/motor/measure.py:34` y `src/motor/measure.py:34` · `00664f4` | OK |
| 8 | Desesperanza "from C and action initiation" | `1 − C` | `src/motor/measure.py:35` · `00664f4` | **CORREGIDO** |
| 9 | Pasividad "from action rates" | `1 − engagement` | `src/motor/measure.py:36` · `00664f4` | OK |
| 10 | Negatividad "from the valuation bias trace" | `sesgo` (clip 0–1) | `src/motor/measure.py:37` · `00664f4` | OK |
| 11 | Umbrales v1 | anhedonia (0.24, 0.28) · desesperanza (0.45, 0.55) · pasividad (0.35, 0.45) · negatividad (0.25, 0.45) | `main:outputs/matriz_discriminante.txt` · `00664f4` | OK (añadido al texto) |
| 12 | "Eight hypotheses ... preregistered" | 8 confirmatorias (H1–H6 + QUI + ABL); QUI2 secundaria informativa | `main:docs/PREREGISTRO.md` §3 · `00664f4` | OK |
| 13 | Criterio H6 (doble disociación) | diagonal > máx cruzados **+ 0.05** | `main:docs/PREREGISTRO.md` §3 · `00664f4` | OK (añadido al texto) |
| 14 | "n de configuraciones del barrido v1" | **100** configuraciones, semillas (0, 1, 2) | `main:outputs/robustez.txt` · `9b4de3d` | OK (resuelto) |
| **Métodos — Estudio 2** |
| 15 | Dos canales segregados (instrumental / consumatorio) | `p_control = σ(k·(C[d] − cost))`, `p_reward = σ(k·(R − cost))`, `COST = 0.40`, `K = 8.0` | `src/motor/policy.py:29-47` · `49a1130` | OK (parámetros añadidos) |
| 16 | Gatillo de rumiación corregido | dispara si `(not acted_c) and (not acted_r) and af_neg > 0`; `af_neg = max(déficit_C, déficit_R)` con `C0=0.7`, `R0=0.6` | `src/motor/mechanisms.py` (`afecto_negativo`, `amplificar_rumiacion`) · `49a1130` | OK (ver D‑2) |
| 17 | W = 600 | W = 600 | `docs/PREREGISTRO_v2.md` §2 · `6c4adf4` | OK |
| 18 | t_rec familia más lenta = 373 | 373 (distribuida, latente R) | `docs/PREREGISTRO_v2.md` §2 · `6c4adf4`; `outputs/numerico_prereg.txt` · `bbdc9c9` | OK |
| 19 | t_rec por familia (no citado) | control 129 · intermitente 164 · crónica 339 · distribuida 373 | `docs/PREREGISTRO_v2.md` §2 · `6c4adf4` | OK (añadido) |
| 20 | Derivación "373 × 1.5, rounded" | 373 × 1.5 = 559.5 → doc: "redondeado a múltiplo de 50 → 560 → 600" | `docs/PREREGISTRO_v2.md` §2 · `6c4adf4` | **NO ENCONTRADO** (cadena inconsistente; ver D‑3) |
| 21 | Recuperación asimétrica C rápido / R lento | C ≈ 200 · R ≈ 373 | `docs/PREREGISTRO_v2.md` §2 · `6c4adf4`; `outputs/m2b_familias.txt:5` · `58194bb` | OK (`t_rec ≈ 200` resuelto) |
| 22 | Null OFF en las 4 estructuras (ventana corregida) | null OK en las 4 con medida limpia; null p99 por debajo de todos los umbrales en las 4 | `outputs/m2b_familias.txt:70-110` · `58194bb`; `outputs/bandas_por_familia.txt` · `bbdc9c9` | OK |
| 23 | "1,000 exploratory seeds per condition" | 1000 semillas exploratorias por familia | `outputs/bandas_por_familia.txt` · `bbdc9c9`; `outputs/bandas_muertas_1000.txt` (0–999) · `482f8f8` | OK (rango 0–999 precisado) |
| 24 | Umbral desesperanza ON ≥ 0.28 | on_min = 0.28 ((0.209 + 0.354)/2 = 0.2815) | `docs/PREREGISTRO_v2.md` §2 · `6c4adf4` | OK |
| 25 | Umbral anhedonia ON ≥ 0.55 | on_min = 0.55 | `docs/PREREGISTRO_v2.md` §2 · `6c4adf4`; `outputs/bandas_por_familia.txt` · `bbdc9c9` | OK |
| 26 | Umbral pasividad OFF ≤ 0.45 | off_max = 0.45 | `docs/PREREGISTRO_v2.md` §2 · `6c4adf4` | OK |
| 27 | Umbral negatividad (no citado) | banda v1 mantenida (off_max 0.25, on_min 0.45) | `docs/PREREGISTRO_v2.md` §2 · `6c4adf4` | OK (añadido) |
| 28 | "the midpoint ... rule" aplicada a los tres umbrales | la regla del punto medio deriva **solo** desesperanza; anhedonia y pasividad se fijan por separación en las 4 familias / banda v1 | `docs/PREREGISTRO_v2.md` §2 · `6c4adf4` | **CORREGIDO** (ver D‑4) |
| 29 | "1,000 nuisance-parameter configurations per adversity structure" | 1000 configs/familia | `outputs/region_robustez_disociacion.txt` · `482f8f8`; `docs/PREREGISTRO_v2.md` §3 · `6c4adf4` | OK |
| 30 | `config_seed = 2026` | CONFIG_SEED = 2026 | `docs/PREREGISTRO_v2.md` §3 · `6c4adf4`; `scripts/run_confirmatorio_v2.py:44` · `b2a4b5e` | OK |
| 31 | Vara primaria ≥ 75 % en las 4 familias | FULL ≥ 75 % por familia | `docs/PREREGISTRO_v2.md` §3 · `6c4adf4` | OK |
| 32 | 4 estructuras (block, distributed, intermittent, chronic-diffuse) | control/bloque · distribuida · intermitente · crónica difusa | `docs/PREREGISTRO_v2.md` §2 · `6c4adf4` | OK |
| 33 | Criterio secundario: mediana < 0.05 y ninguna celda > 0.15 | mediana < 0.05; frac(margen > 0.15) = 0 % | `docs/PREREGISTRO_v2.md` §4 · `6c4adf4` | OK |
| 34 | "3 seeds per configuration rotating over the reserved block" | 3 semillas/config, `config i → {100+(3i+j) mod 100}`; world‑seed = 1000 + agent_seed | `scripts/run_confirmatorio_v2.py` (docstring) · `b2a4b5e`; `outputs/confirmatorio_v2_primaria.txt` · `b2a4b5e` | OK (ver D‑5) |
| 35 | §4 secundaria: nº de semillas (no citado) | las **100** semillas 100–199 completas por celda | `scripts/run_confirmatorio_v2.py` (docstring) · `b2a4b5e` | OK (añadido) |
| 36 | Rejilla β×r (no dimensionada en el texto) | 14 × 14, mundo bloque, max sobre L = 60–120 | `outputs/confirmatorio_v2_secundaria.txt` · `b2a4b5e` | OK (añadido) |
| **Resultados — Estudio 1** |
| 37 | Robustez de firmas v1 "~89%" | 89 % (matriz ON/OFF, H5) — barrido de 100 configs sobre semillas **0–2**, no sobre las reservadas | `main:outputs/robustez.txt` · `9b4de3d`; `main:docs/HALLAZGOS.md` §1 · `bb519ac` | OK (cifra) / **CORREGIDO** (atribución; ver D‑6) |
| 38 | "seven of eight criteria met" | sin artefacto de salida commiteado del confirmatorio v1 | `main:scripts/run_confirmatorio.py` existe · `00664f4`; `main:docs/PLAN.md` FREEZE dice "NO ejecutado aún"; `main:docs/HALLAZGOS.md` lo referencia cualitativamente | **NO ENCONTRADO** (ver D‑7) |
| 39 | Doble disociación robusta en 48 % | 48 % | `main:outputs/robustez.txt` · `9b4de3d` | OK |
| 40 | Beck 100 % | 100 % | `main:docs/HALLAZGOS.md` §1 · `bb519ac` | OK |
| 41 | Lewinsohn 70 % | 70 % | `main:docs/HALLAZGOS.md` §1 · `bb519ac` | OK |
| 42 | Seligman 62 % | 62 % | `main:outputs/robustez.txt` · `9b4de3d`; `main:docs/HALLAZGOS.md` §1 · `bb519ac` | OK |
| 43 | Quimera (no citado en el cuerpo) | signos de la quimera robustos al 85 % | `main:outputs/robustez.txt` · `9b4de3d` | OK (disponible) |
| 44 | "the dissociation held at the registered operating point" | márgenes en el punto: seligman +0.12 · lewinsohn +0.12 · beck +0.43 | `main:outputs/matriz_tratamientos.txt` · `00664f4` | OK (semillas de calibración; ver D‑6) |
| **Resultados — Estudio 2** |
| 45 | FULL block 85.9 % | 85.9 % (control) | `outputs/confirmatorio_v2_primaria.txt` · `b2a4b5e` | OK |
| 46 | FULL distributed **84.7 %** | **82.5 %** | `outputs/confirmatorio_v2_primaria.txt` · `b2a4b5e` | **CORREGIDO** |
| 47 | FULL intermittent **83.1 %** | **83.3 %** | `outputs/confirmatorio_v2_primaria.txt` · `b2a4b5e` | **CORREGIDO** |
| 48 | FULL chronic-diffuse 81.5 % | 81.5 % | `outputs/confirmatorio_v2_primaria.txt` · `b2a4b5e` | OK |
| 49 | Calibración exploratoria densa 80–89 % | control 89 · distribuida 83 · intermitente 82 · crónica 80 | `outputs/region_robustez_disociacion.txt` · `482f8f8` | OK |
| 50 | Mediana del margen superaditivo +0.011 | +0.0109 | `outputs/confirmatorio_v2_secundaria.txt` · `b2a4b5e` | OK |
| 51 | "no grid cell exceeding 0.15" | frac(margen > 0.15) = 0.0 %; rango −0.0023 … +0.1124 | `outputs/confirmatorio_v2_secundaria.txt` · `b2a4b5e` | OK |
| 52 | 15.3 % de celdas > 0.05 | 15.3 % | `outputs/confirmatorio_v2_secundaria.txt` · `b2a4b5e` | OK |
| 53 | 2×2 single-channel máximos +0.37 y +0.36 | celda 1 (medida vieja) máx **+0.372**; celda 2 (medida limpia) máx **+0.359** | `outputs/tabla_2x2_superaditividad.txt` · `ee305d1` | OK |
| 54 | 2×2 multicanal "near-zero under both" | celda 3 máx **+0.076**; celda 4 máx **+0.019** | `outputs/tabla_2x2_superaditividad.txt` · `ee305d1` | OK (cifras añadidas) |
| 55 | Motor single-channel del 2×2 (no citado) | commit `207fbbf` (worktree read-only, eliminado tras medir); semillas 0–5; L = 60/80/100/120 | `outputs/tabla_2x2_superaditividad.txt` · `ee305d1` | OK (añadido) |
| 56 | Región de superaditividad single-channel (no citada) | mediana +0.327, máx +0.602, frac>0.05 = 77 %, frac>0.15 = 66 % (rejilla 10×10) | `outputs/region_superaditividad.txt` · `482f8f8` | OK (disponible) |
| **Resultados — descriptivos** |
| 57 | Gradiente Seligman **"98 % vs 85 % exploratorio"** | **90 % (control) → 81 % (crónica difusa)** en la calibración densa M3; el 98/85 procede del barrido disperso N=40 superado por M3 | `outputs/region_robustez_disociacion.txt` · `482f8f8`; `docs/PREREGISTRO_v2.md` §5 · `6c4adf4`; (origen del 98/85: `outputs/m2b_familias.txt:136,139` · `58194bb`) | **CORREGIDO** |
| 58 | "estado en confirmatorio" del gradiente | selRow: control 87.2 · distribuida 83.4 · intermitente 84.5 · crónica 82.1 | `outputs/confirmatorio_v2_primaria.txt` · `b2a4b5e` | OK (resuelto) |
| 59 | t_rec control (`≈ [VERIFICAR]`) vs 373 | ≈ 200 (latente C) | `docs/PREREGISTRO_v2.md` §2 · `6c4adf4`; `outputs/numerico_prereg.txt:68` · `bbdc9c9` | OK (resuelto) |
| 60 | Región de fragilidad (`[VERIFICAR]`) | fallos con mediana cost ≈ 0.46–0.47 y PREMIO_EXTRA ≈ 1.15–1.23 (las 4 familias) | `outputs/region_robustez_disociacion.txt` · `482f8f8`; `docs/PREREGISTRO_v2.md` §5 · `6c4adf4` | OK (resuelto) |
| 61 | "stable in the confirmatory data" (región de fragilidad) | el confirmatorio no reporta localización de fallos por parámetro | `outputs/confirmatorio_v2_primaria.txt` · `b2a4b5e` | **NO ENCONTRADO** (ver D‑8) |
| 62 | Plano de dosis FORZAR × PREMIO_EXTRA (no citado) | disociación en 100/100/97/100 % de la rejilla | `outputs/region_robustez_disociacion.txt` · `482f8f8` | OK (disponible) |
| **Discusión / Limitaciones** |
| 63 | "three bounded rumination formulations pre-specified in exploration" | no localizado como artefacto: el repo documenta campo‑medio vs estocástica (2 variantes, v1) y el rediseño de T4 | `main:outputs/robustez.txt` · `9b4de3d`; `main:docs/PLAN.md` T4 · `00664f4` | **NO ENCONTRADO** (ver D‑9) |

---

## Supporting information — artefactos

| Item | Contenido declarado | Artefacto | Estado |
|---|---|---|---|
| **S1 File** | Preregistros sellados | `main:docs/PREREGISTRO.md` (`00664f4`) · `docs/PREREGISTRO_v2.md` (`6c4adf4`, sellado por el tag anotado `v2.1-prereg-sealed`) · tags `v1.0-formal-frozen`, `v2.0-mechanism-frozen` | OK |
| **S1 Table** | Matriz mecanismo × dimensión, Estudio 1 | `main:outputs/matriz_discriminante.txt` (`00664f4`) → reformateado en `paper/S1_Table_signature_matrix.md` | OK — **pero es de calibración, no confirmatorio** (D‑6) |
| **S2 Table** | Matriz tratamiento × mecanismo, Estudio 2, por estructura | **no existía como fichero**; generado en `paper/S2_Table_dissociation_by_family.md` reformateando `outputs/confirmatorio_v2_primaria.txt` (`b2a4b5e`) | GENERADO (ver D‑10) |
| **S1 Fig** | Regiones de robustez (heatmaps) | `outputs/region_robustez_disociacion.png` (`6c4adf4`) + datos en `.txt` (`482f8f8`) | OK |
| **S2 Fig** | Atribución 2×2 | **no existe figura**; solo `outputs/tabla_2x2_superaditividad.txt` (`ee305d1`) → reformateado en `paper/S2_Table_2x2_attribution.md` | **NO ENCONTRADO como figura** (D‑11) |
| (extra) | Región de superaditividad (heatmap) | `outputs/region_superaditividad.png` (`6c4adf4`) + `.txt` (`482f8f8`) | OK (disponible como figura adicional) |

Ficheros generados en esta pasada (solo reformateo de datos ya commiteados; **cero
ejecución**): `paper/S1_Table_signature_matrix.md`,
`paper/S2_Table_dissociation_by_family.md`, `paper/S2_Table_2x2_attribution.md`.

---

## Discrepancias para decisión del usuario

**D‑1 · El referente del 48 % en el Abstract.**
Manuscrito: "recovery routes could not be separated … in most of the parameter space
(48% of configurations)". Artefacto: 48 % es la fracción en la que la disociación **sí**
se mantuvo; la que falló es el 52 %. La cifra es correcta pero la frase la ata al caso
contrario. Decisión de redacción, no de dato.

**D‑2 · La rumiación deprime solo C.**
Manuscrito: "its trigger now responds to aggregate negative state and fires in the
absence of action". El código añade algo que el manuscrito no dice: el gatillo integra
ambos loci (`af_neg = max(déficit_C, déficit_R)`) pero **el contenido cae solo sobre C**
(`state["C"][d] *= (1 − lr·r·af_neg)`); R no se toca nunca. Es material para el argumento
de especificidad de locus y de superaditividad. No lo he añadido al cuerpo.

**D‑3 · La derivación de W = 600 no cierra aritméticamente.**
Manuscrito: "(373 steps × 1.5, rounded)". `docs/PREREGISTRO_v2.md` §2: "373 × 1.5 de
margen, redondeado a múltiplo de 50 → 560 → 600". Pero 373 × 1.5 = **559.5**, y 559.5
redondeado a múltiplo de 50 es **550**, no 560 ni 600. La cadena 559.5 → 560 → 600 está
en el documento sellado tal cual. El valor W = 600 está sellado y no se toca; lo que no
se sostiene es la derivación tal como está escrita. Decidir cómo se redacta en Métodos.

**D‑4 · La regla del punto medio solo deriva un umbral.**
Manuscrito: "Thresholds were then fixed by an explicit distributional rule — the midpoint
of the worst-family gap — yielding hopelessness ON ≥ 0.28, anhedonia ON ≥ 0.55, passivity
OFF ≤ 0.45". Artefacto: la regla del punto medio se aplica **solo** a desesperanza
(0.209 + 0.354)/2 = 0.2815 → 0.28. Anhedonia 0.55 se fija por "separa en las 4 familias"
(el punto medio habría dado (0.439 + 0.701)/2 ≈ 0.57) y pasividad 0.45 es la banda v1
heredada, validada como "null OFF en las 4". He corregido el texto para decirlo; confirma
la redacción.

**D‑5 · "documented before results were read".**
La declaración de las 3 semillas/config está en el docstring de
`scripts/run_confirmatorio_v2.py`, que se commiteó **en el mismo commit que los
resultados** (`b2a4b5e`). El contenido respalda la afirmación; el orden temporal no es
verificable desde el historial. Decidir si se mantiene la frase tal cual.

**D‑6 · Las cifras de robustez v1 no son de las semillas reservadas.**
Manuscrito: "Each mechanism produced its predicted signature **on the reserved seeds**
… ([89%])". Artefacto: el 89 %, el 48 %, el 85 % y las filas 62/70/100 % salen de
`main:outputs/robustez.txt`, cabecera literal: "100 configuraciones · semillas
**(0, 1, 2)**", y `HALLAZGOS.md` §1 lo remacha: "semillas de calibración 0–2 (las 100–199
no se reutilizan)". Lo mismo vale para `matriz_discriminante.txt` y
`matriz_tratamientos.txt` (commit `00664f4`, mensaje: "Calibración sobre semillas 0-5").
He quitado "on the reserved seeds" de esa frase y he etiquetado el barrido como
preregistrado-§6-sobre-semillas-de-calibración. **Esto afecta también al pie de la S1
Table** ("Study 1 confirmatory"), que he marcado.

**D‑7 · No hay artefacto commiteado del confirmatorio del Estudio 1.**
El aparato existe (`main:scripts/run_confirmatorio.py`, semillas 100–199, n=100), pero
ninguna salida suya está en `main:outputs/`. `main:docs/PLAN.md` (nota FREEZE) dice
"PENDIENTE: cerrar preregistro (sello OSF) ANTES de correr el confirmatorio sobre
100–199 — **NO ejecutado aún**", y el commit posterior `9b4de3d` se titula "diagnóstico
de robustez **post-confirmatorio**" y `HALLAZGOS.md` afirma "Coincide con el
confirmatorio: H6 cayó por margen en la fila de Seligman". Es decir: el confirmatorio v1
parece haberse corrido, pero **su salida numérica nunca se commiteó**. La afirmación
"seven of eight criteria met" no tiene hoy artefacto que la respalde. Opciones: (a)
recuperar y commitear la salida si existe fuera del repo, (b) re-correr `run_confirmatorio.py`
sobre `v1.0-formal-frozen` (es determinista y las semillas ya se usaron, así que no
consume la reserva por segunda vez en sentido preregistral, pero **es una decisión tuya**;
yo no lo he hecho), (c) reescribir la frase sin el recuento. **No he tocado el recuento
en el manuscrito**; lo he dejado marcado.

**D‑8 · "stable in the confirmatory data" (región de fragilidad).**
`confirmatorio_v2_primaria.txt` reporta FULL% y filas por familia, pero no la
localización paramétrica de los fallos. La estabilidad de la región de fragilidad en el
confirmatorio no es verificable con lo commiteado.

**D‑9 · "three bounded rumination formulations".**
No encuentro tres formulaciones acotadas prespecificadas. El repo documenta dos variantes
(campo medio vs estocástica, `main:outputs/robustez.txt`) más el rediseño de T4 y la
corrección del gatillo en v2·M4. Si "tres" cuenta v1-original + v1-rediseñada + v2-corregida,
conviene decirlo así y citar los sitios.

**D‑10 · La S2 Table disponible no es una matriz de recuperación.**
El confirmatorio v2 commiteó tasas de dominancia diagonal por fila y por familia
(FULL %, selRow %, lewRow %, beckRow %), no la matriz 3×3 de recuperación cruda por
familia. La he reformateado tal cual en `paper/S2_Table_dissociation_by_family.md` y he
ajustado el pie de la S2 Table. Si quieres la matriz 3×3 confirmatoria hay que
**ejecutar** algo — no lo he hecho.

**D‑11 · La S2 Fig no existe como figura.**
Solo hay `outputs/tabla_2x2_superaditividad.txt`. He preparado el contenido como tabla
(`paper/S2_Table_2x2_attribution.md`). Convertirla en figura exige generar el gráfico
(ejecución), que queda fuera de esta pasada.

**D‑12 · Los generadores de M3 no están en el repo.**
`bandas_muertas_1000.txt`, `bandas_por_familia.txt`, `region_*.{txt,png}` y
`numerico_prereg.txt` están commiteados, pero el script que los produjo no: `docs/PLAN_v2.md`
(commit `482f8f8`) dice "generadores en **scratchpad**". `scripts/` solo contiene
`run_confirmatorio.py`, `run_confirmatorio_v2.py`, `run_discriminante.py`,
`run_m2_familias.py`, `run_m2b_familias.py`, `run_tratamientos.py`. Afecta a la
declaración de Data availability ("código, preregistros, outputs … en el repositorio") y
a la comprobabilidad de que las 1000 semillas de M3 excluyeran realmente el bloque
100–199 (declarado en PLAN_v2 y en las cabeceras de los outputs, no verificable por
código).

**D‑13 · Rango exploratorio del Estudio 2.**
`docs/PREREGISTRO_v2.md` §1 declara que todo lo previo usó "**exclusivamente semillas
0–99**", pero los outputs de M3 declaran 0–999 (`bandas_muertas_1000.txt`,
`numerico_prereg.txt`, `docs/PLAN_v2.md`). Ambas cosas están commiteadas y se
contradicen en el rango (no en la reserva: las tres fuentes afirman que 100–199 quedó
intacto). El manuscrito decía "seeds 0–99" para ambos estudios; lo he corregido a lo que
dicen los outputs, con la reserva señalada aquí.

---

## Estado del motor y de las semillas reservadas

- `git diff v2.0-mechanism-frozen -- src/motor/` → **vacío**.
- `git status --short src/ outputs/ scripts/ docs/` → **vacío** (nada modificado).
- Ningún script ejecutado en esta pasada; semillas 100–199 no tocadas.
- Cambios de esta pasada, todos bajo `paper/`.
