# PLAN_v2 — backlog de diseño del motor v2

> **Estado: EXPLORATORIO / DE DISEÑO. NADA de v2 está preregistrado.**
> Aquí SÍ se puede iterar libremente sobre mecanismos y medidas. El sello OSF y
> el `PREREGISTRO.md` de v2 se congelarán MÁS ADELANTE, y solo entonces se tocan
> las semillas reservadas. Hasta ese hito, calibración y diseño van sobre las
> semillas de exploración; **las semillas confirmatorias 100–199 NO se usan**.

## De dónde partimos

- **Origen:** commit del tag `v1.0-formal-frozen` (00664f4), en la rama/worktree
  `motor-v2`. El v1 (tag + `main`) queda intacto.
- **Salud heredada:** suite v1 en verde en el punto de partida — `19 passed,
  2 skipped` (los 2 skipped son T6 verbalizador y T-robustez, ya pendientes en v1).
- **Invariantes de `CLAUDE.md` siguen VIGENTES en v2.** En particular: léxico
  clínico solo en `measure.py` y tests; el fenotipo EMERGE, no se estipula;
  perturbación específica; el nulo no genera fenotipo. Si una tarea empuja a
  violarlos, PARA y anótalo aquí.

## Freeze en DOS ETAPAS (invariante de proceso v2 — no negociable)

Desde el tag **`v2.0-mechanism-frozen`** (commit de M1) rige un **FREEZE DE
MECANISMO (etapa 1 de 2)**:

- **Congelado:** mecanismos (`mechanisms.py`), reglas de actualización, y la
  arquitectura de canales (`policy.py` / `loop.py`: los dos canales, la atribución
  de señal, la firma de mecanismos). **NINGÚN cambio al motor, pase lo que pase en
  M2/M3.**
- **M2 y M3 son CARACTERIZACIÓN sobre motor congelado:** varían mundos, fases y
  parámetros-molestia (en runtime, restaurando), NUNCA el motor. La tooling de
  barrido monkeypatchea en memoria y restaura; no edita las fuentes congeladas.
- **Regla dura:** si M2 o M3 revelan un problema que PARECE exigir tocar el motor
  (un mecanismo, una regla, o la arquitectura de canales), **NO se toca**. Se
  REPORTA y se PARA para discusión. Un cambio de mecanismo post-freeze invalidaría
  la etapa 1: habría que **declararlo explícitamente y re-taggear**, nunca hacerlo
  en silencio. "Que M2/M3 salgan mejor" no es justificación para tocar el motor;
  eso sería el rigging que todo el proyecto existe para evitar.
- **Etapa 2 (pendiente):** el **freeze de CRITERIOS** y el **preregistro v2** se
  harán DESPUÉS de M2/M3, con base densa (caracterización completa). Solo entonces
  se congelan hipótesis, umbrales y criterios de falsación, y solo entonces se
  tocan las **semillas 100–199** (reservadas e intactas hasta ese hito).

**Declaración de cambio de MEDIDA (M2b, post-freeze etapa 1 — NO es cambio de
motor).** La definición de la VENTANA DE MEDIDA del fenotipo se corrigió en M2b:
ventana limpia post-adversidad **W_clean=600**, derivada a priori del tiempo de
recuperación del agente SANO (t_rec de null; el más lento es R en distribuida, 373;
×1.5 margen → 600), por fidelidad al constructo (**déficit persistente = rasgo**, no
reactividad a adversidad en curso = estado). Esto NO toca mecanismos, reglas ni
canales: el freeze de etapa 1 cubre el MOTOR, no la MEDIDA. `src/motor` intacto
(verificado: `git diff v2.0-mechanism-frozen -- src/motor/` vacío). Se declara aquí
explícitamente para no cambiar la medida en silencio. Dato del motor (para el paper):
**recuperación asimétrica** C rápido (limpio a 200) / R lento (~373).

## El diagnóstico que motiva el v2 (de `docs/HALLAZGOS.md`, en `main`)

El confirmatorio y el barrido de robustez mostraron que la **doble disociación por
tratamiento NO es robusta (48% global)**, con la fragilidad concentrada en
Seligman y Lewinsohn (Beck 100%). La causa es **estructural, no de dosis**: el
único canal de conducta multiplicativo **`engagement = σ(C·R)`** (`policy.p_act`)
acopla los dos loci. Una recompensa que *sostenga actividad* para levantar a
Lewinsohn filtra señal de control y rescata a Seligman; una recompensa *pura /
desacoplada* no toca a Seligman pero **no persiste** para Lewinsohn. Persistencia-
vía-actividad y pureza-sin-señal-de-control son mutuamente excluyentes bajo un
solo producto C·R. El desacople **traslada** la fragilidad de fila; no la elimina.

**Predicción arquitectónica de HALLAZGOS (lo que v2 pone a prueba):** con canales
de conducta **separables** (no un único producto) las vías de recuperación se
pueden desacoplar y la diagonal debería volverse robusta. Si no lo hace, M1 no
resolvió el límite estructural — y eso es un resultado, no un fallo.

---

## Orden de trabajo

**M4 → M1 → M2 → M3.** M4 primero (limpieza rápida sobre el motor actual, deja
base limpia). M1 es el core (rediseño del canal de conducta). M2 y M3 validan y
calibran el motor ya multicanal, así que van después de M1.

---

## M4 — Arreglar el gatillo de rumiación (limpieza rápida · PRIMERO)

**Problema.** `amplificar_rumiacion` (`mechanisms.py`) se dispara con
`deficit = C0 − mean(C) > 0` **y solo `if acted`**. Pero el propio docstring de
`update_rumiacion` define el afecto negativo como **`C<C0` Ó `R<R0`**, y el
constructo (Nolen-Hoeksema: cavilar sobre el estado negativo) no depende de que el
agente esté actuando. Dos incoherencias:

1. El gatillo **ignora `R`**: la rumiación no puede amplificar un déficit de locus
   de premio (p. ej. el de Lewinsohn), en contra del docstring y del constructo.
2. Gatear en `acted` acopla la amplificación al engagement: justo cuando el agente
   se **retira** (pasivo — el estado en que la cavilación se ceba) no se dispara.

**Objetivo (CORRECCIÓN, no ajuste a conveniencia).** Alinear el gatillo con el
constructo documentado: afecto negativo = latentes por debajo de basal en
cualquiera de los dos loci, con la amplificación desacoplada de `acted` de forma
fiel (la rumiación consume presupuesto de acción; no requiere estar actuando para
gatillarse). Es una corrección de fidelidad, del mismo tipo que la ya hecha en T4.

**Toca:** `src/motor/mechanisms.py` (`amplificar_rumiacion` / `update_rumiacion`).
**Candado / criterio de salida:**
- Los tests de T2 siguen verdes: `test_rumiacion_amplificador_no_iniciador`,
  `test_rumiacion_inerte_sin_deficit`, `test_perturbacion_rumiacion`.
- Los tests de quimera de T4 siguen verdes (rumiación sigue siendo amplificador
  específico, no un 5º iniciador).
- El gatillo responde ahora también a déficit de `R` (dejar test que lo fije).
- **Nota de acoplamiento con M1:** el *target* de la amplificación (hoy empuja `C`)
  se revisará al separar canales en M1; M4 se limita al **gatillo** (qué cuenta
  como afecto negativo y su relación con `acted`), sin rediseñar el canal aún.

---

## M1 — Conducta multicanal (el core)

**Problema.** Un único canal `engagement = σ(C·R)` da a los dos loci (control C y
premio R) una sola vía de recuperación entrelazada → doble disociación frágil.

**Objetivo.** Sustituir el producto único por **canales de conducta separables**,
de modo que control y premio tengan vías de recuperación **independientes**. El
engagement observado pasa a ser una composición (aditiva / mezcla) de canales, no
un producto. Es fase de diseño: **iterar** sobre la operacionalización más *de
proceso*.

**Direcciones a explorar (no cerradas):**
- Dos canales, p. ej. **instrumental/aproximación** gobernado sobre todo por `C`, y
  **consumatorio/búsqueda-de-premio** gobernado sobre todo por `R`; `p_act` como
  composición de engagements por canal en vez de `σ(C·R)`.
- Cada tratamiento levanta **su** canal sin arrastrar al otro: devolver control
  sube el canal de control (Seligman); enriquecer premio sube el canal de premio
  (Lewinsohn), y esta vez **persiste** porque el canal de premio no depende de
  sostener actividad controlable.
- Reexaminar el `target` de la rumiación (herencia de M4) sobre el canal correcto.

**Toca:** `src/motor/policy.py`, `src/motor/loop.py`, `src/motor/measure.py`
(engagement por canal). Los mecanismos siguen mordiendo su locus; verificar que la
matriz discriminante y las quimeras se preservan bajo la nueva medida.

**Candado / criterio de salida:**
- Se preservan (adaptando la medida al esquema multicanal si hace falta):
  emergencia y perturbación de cada mecanismo, matriz ON/OFF, quimera, ablación.
- **Objetivo estructural:** desaparece la exclusión mutua de HALLAZGOS — un
  tratamiento de premio puede levantar el canal de premio de Lewinsohn **sin**
  mover el canal de control de Seligman (demostrado con una corrida de
  calibración, no solo argumentado).
- Sin léxico sintomático en los canales (invariantes 1 y 2). Documentar cada
  decisión de operacionalización.

---

## M2 — Robustez estructural del mundo

**Objetivo.** Poner a prueba la predicción arquitectónica de HALLAZGOS sobre el
motor multicanal de M1: re-correr el **barrido de robustez** (las ~100
configuraciones de parámetros-molestia de `run_robustez.py`) y, además, variar la
**estructura del mundo** (no solo diales-molestia): estructura de fases, nº de
dominios, grado de desacople del premio, rumiación campo-medio vs. estocástica.

**Toca:** portar/extender desde `main` la tooling de diagnóstico
(`src/motor/robustez.py`, `scripts/run_robustez.py`, `run_exploratorio_*`) al
worktree v2; salidas a `outputs/`.

**Candado / criterio de salida:**
- Reportar la **fracción de configuraciones** que preservan (a) matriz ON/OFF,
  (b) diagonal de la doble disociación, (c) signos de la quimera, y el mínimo
  global. Referencia v1: 89% / **48%** / 85% / 48%.
- **Éxito** = la diagonal (b) sube claramente sobre el 48% frágil (objetivo tipo
  ≥80%) sin degradar (a) ni (c), y con dominancia diagonal por fila en Seligman y
  Lewinsohn (v1: 62% / 70%). Si NO sube, M1 no resolvió el límite estructural →
  se reporta como resultado negativo limpio.

---

## M3 — Calibración masiva

**Objetivo.** Calibración amplia de los diales del motor v2 (g, slope, beta, r,
lr, costes, y los **pesos de mezcla entre canales** que introduce M1) sobre una
malla/muestra grande, para fijar puntos de operación robustos y caracterizar
dosis-respuesta ANTES de cualquier preregistro de v2.

**Disciplina anti-rigging (no negociable):**
- Solo semillas de **exploración/calibración**; **las 100–199 permanecen
  reservadas** e intactas. La calibración no puede leer nunca el confirmatorio.
- Elegir el punto de operación por robustez y fidelidad al constructo, no por
  maximizar la diagonal. Distinguir explícitamente **corrección** de **ajuste a
  conveniencia** y anotarlo.

**Toca:** `scripts/` de calibración; salidas y curvas a `outputs/`.
**Candado / criterio de salida:** conjunto de diales por defecto para v2,
defendible y con su robustez documentada, listo para que —más adelante y en
decisión TUYA— se congele un `PREREGISTRO.md` de v2 antes de cualquier
confirmatorio.

---

## Notas de avance (rellenar según se cierre cada tarea)
- **M4 (rumiación) — hecho, suite verde (19 passed, 2 skipped).** Dos correcciones
  en `amplificar_rumiacion` (mechanisms.py), sobre el código real (no la premisa):
  - (bug 1) el gatillo pasa de `déficit de C` a `af_neg = max(déficit_C, déficit_R)`
    (nueva `afecto_negativo`): deja de ignorar el premio; se toma el MÁX (no la
    suma) para no inflar la escala respecto a v1. El eje de amplificación sigue
    siendo C (contenido autofocalizado, Nolen-Hoeksema) → preserva la
    especificidad locus (verificado: lew+rum NO sube anhedonia).
  - (bug 2) el gate `if acted` estaba INVERTIDO → corregido a `if not acted`
    (cavilar en lugar de actuar). Da más rumiación cuanto más inhibido el agente y
    se autolimita (al actuar/recuperarse no cavila) → amplificador, no iniciador.
  - `r=0.5` intacto (no se tunea el dial).
  - **Superaditividad subclínica (test SECUNDARIO): criterio corregido por
    artefacto de techo.** Con la inducción por defecto (200) la desesperanza de la
    quimera satura (~0.87) y la rumiación sola —ahora más fuerte, efecto buscado—
    infla la línea aditiva; el margen estricto se comprimía a +0.02 (fallaba).
    VERIFICACIÓN (semillas 0–5, barrido de intensidad de inducción): la
    superaditividad estricta REAPARECE con headroom — L=60 quim=0.71 margen
    **+0.35**; robusta en todo L=60–120 (+0.25…+0.37); colapsa solo en L=200
    (saturado). Diagnóstico confirmado: el criterio v1 medía la propiedad en
    régimen saturado. FIX: se conserva el margen estricto +0.05 y solo se mueve el
    régimen de medida a inducción moderada (headroom). No se afloja la vara.
  - RETROSPECTIVO v1 (solo lectura, v1 intacto): el gatillo real de v1 (solo-C,
    solo-if-acted) SUBESTIMABA la rumiación (se apagaba en el agente inhibido);
    no invalida los resultados cualitativos del confirmatorio (especificidad
    locus y amplificador-no-iniciador se mantienen con el gatillo limpio), pero el
    margen superaditivo secundario de v1 era en parte artefacto del sub-firing +
    techo. Nota redactada para `docs/HALLAZGOS.md` de main (pendiente de que el
    usuario decida añadirla; NO se escribe en main).
- **M1 (conducta multicanal) — hecho, suite verde (18 passed, 2 skipped, 1 xfailed).**
  Núcleo: `engagement = σ(C·R)` sustituido por DOS canales separables con atribución
  de señal separada (policy.py / loop.py / mechanisms.py):
  - INSTRUMENTAL `p_control = σ(k(C−cost))` → único que da señal de éxito → aprende C.
  - CONSUMATORIO `p_reward = σ(k(R−cost))` → único que da premio → aprende R.
  - Engagement observado = media de ambos canales. Firma de mecanismos →
    `(state, d, acted_c, acted_r, success, reward)` (contrato de CLAUDE.md evolucionado
    en v2; sin léxico sintomático — invariantes intactos). Constantes de política
    `COST=0.40, K=8.0`.
  - **Matriz discriminante:** coincide con preregistro (SÍ), loci más limpios que v1
    (Seligman conserva R; Lewinsohn conserva C; disociación más nítida).
  - **BARRIDO DE SELIGMAN (predicción central, CONFIRMADA):** 100 configs
    parámetros-molestia, semillas calibración 0–2 (100–199 reservadas intactas). Doble
    disociación completa **48%→83%** (≥80%); fila Seligman **62%→84%**; Lewinsohn
    **70%→100%**; Beck 100%→96%; Seligman control>premio 85%; margen diagonal Seligman
    mediana +0.183. La fuga premio→C desaparece con canales separables — geometría del
    modelo de conducta, no parche de parámetros.
  - **Rumiación reexaminada (herencia de M4) → EROSIÓN MULTIPLICATIVA del eje de
    control** (`C *= 1−lr·r·af_neg`), autolimitada: en el mundo desacoplado (sin
    recuperación cruzada C·R) la forma aditiva de M4 COLAPSA el control en solitario
    (rumiación se vuelve iniciadora); la multiplicativa es amplificador acotado.
  - **XFAIL estructural en `test_quimera_superaditiva_subclinica` (protocolo pre-fijado
    con el usuario):**
    - Diagnóstico (solo lectura): el multicanal NO mata la interacción intra-C (la
      rumiación ADITIVA sigue superaditiva +0.096 en multicanal); la mata la
      AUTOLIMITACIÓN que exige el desacople para no colapsar. Composición aditiva
      fuerte (incr|beck 0.59 > incr|null 0.50) vs multiplicativa débil (0.11 vs 0.04).
    - Sonda acotada, 2 formulaciones especificadas ANTES: (A) aditiva con corte por
      umbral de activación; (B) relajación a ancla de malestar (1−af_neg). Requisitos:
      no-iniciador + inerte + superaditividad estricta robusta L60–120, sin tocar
      diales. RESULTADO: A y B cumplen no-iniciador e inerte, pero NINGUNA logra
      superaditividad robusta (A máx +0.040; B ≈0). Solo la aditiva pura la logra, y
      esa colapsa en solitario.
    - Regla de decisión (fijada de antemano): ninguna cumple → xfail documentado +
      freeze SIN más iteración; el trade-off se PREREGISTRA como predicción secundaria
      v2 con signo INVERTIDO ("el multicanal debilita la superaditividad quimérica vs
      v1"; el acoplamiento C·R de v1 la inflaba).
  - **Punto de parada respetado:** matriz + barrido de Seligman entregados; NO se ha
    congelado ni preregistrado nada (pendiente de tu visto bueno). M1 sin commitear.
- **M2 (robustez estructural del mundo) — hecho [medida-v1], suite verde.** Tooling
  EXTERNA en `scripts/run_m2_familias.py` (generadores de mundo como schedules de
  `phases`; barrido monkeypatchea coste/dosis en runtime y restaura). `git diff
  v2.0-mechanism-frozen -- src/motor/` vacío: motor intacto. Cuatro familias de
  mundo: control(bloque) · distribuida(misma masa, aleatoria) · intermitente(rachas
  +recuperación) · cronica_difusa(30% sostenido). Semillas 0-99 exploratorias;
  100-199 intactas. Tablas en `outputs/m2_familias.txt`. Umbrales DESCRIPTIVOS.
  Hallazgos (medida-v1):
  - **Firmas discriminantes aguantan en las 4 familias** (Seligman→desesperanza,
    Lewinsohn→anhedonia, Beck→negatividad).
  - **HALLAZGO: el chequeo de falso positivo (null) se contamina** sin ventana
    limpia — null gana anhedonia en distribuida (0.34) y anhedonia+pasividad en
    crónica difusa (~0.49/0.50): con adversidad en la ventana de medida, un agente
    sano puntúa como deprimido. Interacción mundo×medida, no bug de mecanismo.
    → motiva **M2b** (corrección de MEDIDA).
  - **Doble disociación: el 83% es específico del bloque.** DISOC full: control 82%,
    distribuida 70%, intermitente 72%, crónica 68%. Erosión concentrada en la fila
    de **Seligman** (85%→70-75%); Lewinsohn 100% en todas; Beck 98%→82-88%.
  - **Rumiación re-validada:** inerte 98% y no-colapso (rum_C_final>0.10) 98-100% en
    todas → el bucle erosión→inhibición NO se desboca. Único <90%: `control.ampl-b`
    (rum_eng>sel_eng) 80%, localizado en r≈0.64/cost≈0.47/g≈0.81 (margen se estrecha
    con Seligman máximo + r alto; no es runaway). Reportado + localizado, no arreglado.
  - **Superaditividad (solo medida):** más débil en el bloque (marginal/negativa) y
    más fuerte fuera (crónica difusa +0.07..+0.14). La predicción de signo invertido
    de M1 es DEPENDIENTE de la estructura del mundo.
  - **Hipótesis de Seligman:** parcialmente confirmada — la firma (desesperanza)
    emerge igual sin concentración, pero su separabilidad por tratamiento se degrada
    (85%→70-75%). Concentración no necesaria para generar, sí ayuda a separar.
- **M2b (corrección de MEDIDA) — hecho.** `scripts/run_m2b_familias.py`, tablas y
  comparativa lado a lado en `outputs/m2b_familias.txt`. Motor intacto. Ventana limpia
  W_clean=600 (ver Declaración arriba). Protocolo pre-fijado con el usuario: (1)
  caracterizada la recuperación de null (t_rec robusto: control 129, intermitente 164,
  crónica 339, distribuida 373); (2) W derivada del sano + 50% margen (no del mínimo
  que pasa); (3) validación bilateral OK — null OFF en las 4 Y los 3 trastornos
  mantienen su locus con ventana larga (déficit = RASGO, no estado: no se lavan).
  **Comparativa medida-v1 → medida-limpia (la caída a ~70% era en gran parte ARTEFACTO
  DE MEDIDA):**
  - null: distribuida/crónica NO-OFF → **OFF en las 4** (contaminación resuelta).
  - DISOC full: control 82→95%, distribuida 70→85%, intermitente 72→90%, crónica
    68→85%. Fila Seligman: 85→98 / 75→88 / 72→92 / 70→85%. Lewinsohn 100% siempre.
    → **la disociación es robusta (~85–95%) en TODAS las estructuras**; queda un
    gradiente residual leve (control>crónica), no una condicionalidad fuerte.
  - rumiación: el flag de M2 (`control.ampl-b` 80%) TAMBIÉN era artefacto → ahora
    92–98% en todas; inerte 98%, no-colapso 100%. Propiedades sólidas.
  - superaditivo: con medida limpia queda **≈0 en TODAS las familias y L** (±0.02).
    La "superaditividad fuera del bloque" de M2 (crónica +0.14) era artefacto de la
    ventana contaminada → **refuerza** la predicción de signo invertido de M1: el
    multicanal debilita la superaditividad quimérica de forma UNIFORME (no
    dependiente de estructura). Operacionaliza mejor esa predicción para el prereg.
  - **Veredicto Seligman:** con medida fiel al constructo, la concentración **no** es
    necesaria ni para generar ni para separar por tratamiento (fila 85–98%); la
    aparente dependencia de estructura era medida, no teoría.
  - PARADA: cuadro comparativo entregado; se decide con el usuario qué entra al
    preregistro antes de M3.
- **2×2 arquitectura×medida (control, solo lectura) — hecho.**
  `outputs/tabla_2x2_superaditividad.txt`. Desconfunde el debilitamiento superaditivo:
  midiendo con el MISMO harness las 4 celdas (single-channel 207fbbf vs multicanal
  motor-v2 × medida vieja vs limpia W=600), la superaditividad **es de RASGO** (cell 2:
  single-channel la CONSERVA con medida limpia, max +0.36) y la **suprime la
  ARQUITECTURA** (cell 4 multicanal ≈0). → predicción de signo invertido = arquitectónica,
  entra al prereg blindada. Comparación read-only sobre 207fbbf en worktree aparte (ya
  eliminado); `src/motor` de motor-v2 intacto; 100-199 intactas.
- **M3 (calibración masiva) — hecho.** Motor intacto; medida limpia W=600; semillas
  0-999 exploratorias, 100-199 INTACTAS. Entregables en `outputs/`:
  `bandas_muertas_1000.txt`, `region_robustez_disociacion.{txt,png}`,
  `region_superaditividad.{txt,png}`, `numerico_prereg.txt` (consolidado). Scripts
  externos `scripts/run_m2b_familias.py` (reutilizado) + generadores en scratchpad
  (bandas/region/superad). Compute: 10^4-10^5 evals completas ~4h aquí, así que la
  densidad se puso en configs (barrido 1000/familia = 25× M2) + heatmaps; declarado.
  Resultados candidatos (NO fijados):
  - **Bandas (1000 semillas):** separación limpia null-OFF vs trastorno-ON en los 3
    loci. Ajustes candidatos vs v1: desesperanza on_min 0.55→~0.40 (v1 excluía sel
    p5=0.496); anhedonia on_min 0.28→~0.55 (cola de null p99=0.439 por recuperación R
    lenta); pasividad off_max 0.35→~0.45. Detalle/percentiles en el .txt.
  - **Robustez disociación (densa):** FULL 80-89% (control 89 > crónica 80), fila
    Seligman 81-90% la sensible, Lewinsohn 100%. **HALLAZGO informativo (no suavizado):
    con base densa es 80-89%, algo MENOR que el 85-95% disperso de M2b**; el gradiente
    residual Seligman es real. Fallos localizados en cost alto + PREMIO_EXTRA alto.
  - **Superaditividad (región):** multicanal ≈0 (mediana +0.016, frac>0.05=14%, max
    +0.117) vs single-channel amplio (mediana +0.327, frac>0.05=77%, max +0.602). La
    supresión es REGIONAL y robusta (consistente con el 2×2 arquitectónico).
  - `numerico_prereg.txt` propone umbrales candidatos con justificación distribucional
    y la vara+rango+familia de cada predicción, para redactar el prereg juntos.
  - PARADA: entregables completos → se redacta el preregistro con el usuario; solo tras
    sellarlo se tocan las 100-199. NB: `outputs/*.png` está en .gitignore (heatmaps
    generados localmente; decidir si se versionan).
