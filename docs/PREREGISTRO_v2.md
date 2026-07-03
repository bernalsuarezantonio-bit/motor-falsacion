# Preregistro v2 — Motor multicanal

> **ESTADO: BORRADOR.** Este documento se commitea SIN tag. El tag anotado
> `v2.1-prereg-sealed` se crea SOLO tras el OK explícito del usuario, que lo lee
> entero antes. Las semillas 100–199 se tocan únicamente después de ese tag.

---

## 1. Antecedentes y derivación de las predicciones

- **v1:** la doble disociación por tratamiento resultó **no robusta (48%)**. El
  diagnóstico fue estructural: el canal único de conducta `engagement = σ(C·R)` no
  puede dar vías de recuperación independientes a dos loci (control C y premio R),
  porque persistencia-vía-actividad y pureza-sin-señal-de-control son mutuamente
  excluyentes bajo un único producto. Fuente: `docs/HALLAZGOS.md` en la rama `main`,
  construido sobre el tag **`v1.0-formal-frozen`** (commit `00664f44791725cfc34918b7bc715c725c1706f4`).
- **Derivación pre-confirmatoria:** la predicción multicanal se derivó de ese fallo
  ANTES de cualquier corrida confirmatoria. Cadena documental:
  `docs/HALLAZGOS.md` → `docs/PLAN_v2.md` → tag **`v2.0-mechanism-frozen`**
  (commit `49a113068e5dac6db5ef0558f0ef0efeb8f722f5`).
- **Declaración de exploración:** TODO lo previo (M4, M1, M2, M2b, el 2×2
  arquitectura×medida, M3 y la validación de bandas por familia) usó
  **exclusivamente semillas 0–99** y fue exploratorio/de calibración. Este documento
  sella los criterios ANTES de tocar 100–199.

---

## 2. Motor y protocolo congelados

- **Motor:** tag `v2.0-mechanism-frozen`, commit `49a113068e5dac6db5ef0558f0ef0efeb8f722f5`.
  Sin cambios desde el tag: a fecha de sellado, `git diff v2.0-mechanism-frozen -- src/motor/`
  es **vacío** (verificado; ver §7). El freeze de mecanismo (etapa 1) cubre mecanismos,
  reglas de actualización y arquitectura de canales.
- **Medida:** **persistencia post-adversidad**, ventana limpia **W = 600**. Derivada
  a priori de la recuperación del agente SANO (null): `t_rec` robusto por familia
  (control 129 · intermitente 164 · crónica 339 · **distribuida 373**, la más lenta,
  sobre la latente R) × 1.5 de margen, redondeado a múltiplo de 50 → 560 → **600**.
  Justificación de constructo: se mide **déficit persistente (rasgo)**, no reactividad
  a adversidad en curso (estado); la ventana debe exceder la recuperación del sano para
  que el residuo sea persistencia y no recuperación incompleta. Propiedad del motor
  registrada: **recuperación asimétrica** C rápido (~200) / R lento (~373).
- **Familias de mundos:** las 4 —control (bloque), distribuida, intermitente,
  crónica difusa—, implementadas como **generadores EXTERNOS al motor** (schedules de
  controlabilidad por paso; el motor no se toca):
  `scripts/run_m2_familias.py` (blob `961a763e3d7d6a79ebde0635648f23d43ca5ddd4`;
  generadores base, espacio de parámetros-molestia `RANGOS`, lógica de disociación) y
  `scripts/run_m2b_familias.py` (blob `7629d4ca52083b543c06ac800e247831ae33a43f`;
  generadores de ventana limpia W=600).
- **Umbrales ON/OFF por dimensión** (GLOBALES: un valor para las 4 familias, decisión
  explícita para no multiplicar grados de libertad). Fuente distribucional:
  `outputs/bandas_muertas_1000.txt` (bloque, 1000 semillas) y
  `outputs/bandas_por_familia.txt` (4 familias, 1000 semillas):
  - **desesperanza `on_min = 0.28`.** Regla: centro del gap p99(null)→p1(trastorno-locus)
    en la familia PEOR (crónica difusa): null p99 = 0.209, seligman p1 = 0.354 →
    punto medio (0.209+0.354)/2 = 0.2815 → **0.28** (2 decimales).
    > **NOTA DE REDACCIÓN (a confirmar por el usuario):** tu especificación indicaba
    > `0.30`; la regla del punto medio da **0.28**. Como pediste que "la REGLA manda",
    > escribo 0.28. Si prefieres 0.30 (margen de seguridad por encima del punto medio),
    > cámbialo en la revisión — es tu decisión de sellado.
  - **anhedonia `on_min = 0.55`.** Separa en las 4 familias: null p99 máx = 0.44
    (control) < 0.55 < lewinsohn p1 = 0.70 (las 4).
  - **pasividad `off_max = 0.45`.** null queda OFF en las 4: null pasividad p99 máx =
    0.41 (control) ≤ 0.45.
  - **negatividad:** separación trivial (null = 0.00 en las 4; beck p1 = 0.67–0.69).
    Se mantiene la banda v1 `(off_max=0.25, on_min=0.45)`.
  > Validación por familia (`outputs/bandas_por_familia.txt`): las distribuciones
  > SEPARAN en las 4 (todos los gaps p1trast−p99null positivos; peor caso desesperanza
  > crónica +0.145). Único punto de sensibilidad: la cola inferior de
  > Seligman·desesperanza se ensancha con adversidad no-concentrada (p1 0.43 bloque →
  > 0.354 crónica); por eso el umbral se ancla en la familia peor.

---

## 3. Predicción PRIMARIA (confirmatoria)

> "La doble disociación por tratamiento del motor multicanal es **robusta a la
> estructura temporal del mundo** cuando el fenotipo se mide como persistencia."

- **Operacionalización:** % de configuraciones con **doble disociación completa**
  (dominancia diagonal en las 3 filas de tratamiento: para cada mecanismo, la
  recuperación —engagement en la ventana limpia post— del tratamiento EMPAREJADO
  supera a la de los dos cruzados), **por familia**, sobre **1000 configuraciones por
  familia** muestreadas del MISMO espacio de parámetros-molestia que M3 (mismas
  distribuciones y rangos `RANGOS` de `scripts/run_m2_familias.py`, blob
  `961a763e3d7d6a79ebde0635648f23d43ca5ddd4`; generadores limpios de
  `scripts/run_m2b_familias.py`, blob `7629d4ca52083b543c06ac800e247831ae33a43f`).
  Las configuraciones se **REGENERAN con una semilla de configuración distinta de la
  exploratoria y aquí declarada: `config_seed = 2026`**. Medida limpia W=600.
- **Vara:** **FULL ≥ 75 % en CADA una de las 4 familias.** Justificación: la estimación
  densa exploratoria fue 80–89 % (control 89 % · distribuida 83 % · intermitente 82 % ·
  crónica 80 %; `outputs/region_robustez_disociacion.txt`); margen de ~5 puntos por
  variabilidad entre particiones de semillas. Ancla histórica: 48 % en v1 (contexto, no
  criterio).
- **Semillas de agente:** **100–199**. Primera y ÚNICA corrida confirmatoria.
- **Interpretaciones PREFIJADAS:**
  1. FULL ≥ 75 % en las 4 familias → predicción **CONFIRMADA**.
  2. Alguna familia en **[70 %, 75 %)** → "**sostenida direccionalmente, no confirmada
     al criterio**" en esa familia; se reporta tal cual; **NO** se re-corre ni se ajusta
     nada.
  3. Alguna familia **< 70 %** → predicción **FALLIDA** en esa familia; se reporta.

---

## 4. Predicción SECUNDARIA (signo invertido)

> "La arquitectura multicanal **suprime** la superaditividad quimérica
> (Beck + rumiación) que el canal único produce."

- **Atribución ya establecida en exploratorio** (se cita como contraste establecido;
  el single-channel NO se re-corre en confirmatorio): el 2×2 arquitectura×medida
  (`outputs/tabla_2x2_superaditividad.txt`) demuestra que el debilitamiento es
  ARQUITECTÓNICO (single-channel conserva la superaditividad con medida limpia; el
  multicanal la suprime), y la superficie densa de M3
  (`outputs/region_superaditividad.txt`): **multicanal mediana +0.016** (max +0.117,
  frac>0.05 = 14 %, frac>0.15 = 0 %) vs **single-channel mediana +0.327** (max +0.602,
  frac>0.05 = 77 %, frac>0.15 = 66 %).
- **Operacionalización sobre el multicanal**, semillas de agente **100–199**, misma
  rejilla β×r de M3 (14×14, mundo bloque, medida limpia, max sobre L=60–120 del margen
  superaditivo estricto en desesperanza con Beck subclínico + rumiación):
  - **Criterio principal:** **mediana del margen superaditivo < 0.05**.
  - **Criterio secundario estricto:** **frac(margen > 0.15) = 0 %**.
- **Jerarquía explícita:** el resultado de esta predicción **NO afecta** el estatus de
  la primaria.

---

## 5. Reportado como DESCRIPTIVO (sin vara, no confirmatorio)

- **Gradiente residual de Seligman** (control > crónica) en robustez (fila Seligman
  90 % → 81 %) y en la cola distribucional (p1 desesperanza 0.43 bloque → 0.354 crónica).
  Si el confirmatorio lo replica, se discute; **sin criterio de paso**.
- **Recuperación asimétrica** C rápido / R lento (propiedad del motor).
- **Región de fragilidad `cost` alto × `PREMIO_EXTRA` alto** (frontera localizada en M3:
  fallos de disociación con mediana cost≈0.47, PREMIO_EXTRA≈1.2).

---

## 6. Prohibiciones tras el sellado

- **Ningún cambio** a motor, medida, umbrales, varas, espacio de configs, `config_seed`
  ni semillas.
- **Ninguna corrida en 100–199** fuera del protocolo de §3–§4, que se ejecuta **UNA
  vez**.
- Cualquier desviación se **declara como tal** en el paper.

---

## 7. Sellado

- Este documento se commitea como **borrador** (sin tag). Tras revisión y OK explícito
  del usuario se crea el tag anotado **`v2.1-prereg-sealed`** sobre el commit del
  documento (con los ajustes que pida, si los hay). Las semillas 100–199 se tocan
  únicamente después de ese tag.
- **Verificaciones a fecha de este borrador** (ver §7 del reporte de commit):
  - `git diff v2.0-mechanism-frozen -- src/motor/` **vacío** (motor congelado intacto).
  - Semillas 100–199 sin uso exploratorio: ningún script exploratorio las corrió y
    ningún output contiene resultados derivados de ellas (grep de sanidad; las
    coincidencias textuales son declaraciones "100–199 INTACTAS", el valor L=100 de la
    rejilla y porcentajes, más el harness `scripts/run_confirmatorio.py` parametrizado
    por `--start` y nunca ejecutado).
