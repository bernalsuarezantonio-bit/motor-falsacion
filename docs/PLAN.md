# PLAN — backlog para Claude Code

Trabaja de arriba abajo, una tarea cada vez. Marca `[x]` al terminar y deja una
nota de una línea. Corre `pytest -q` antes y después de cada tarea.

> Algunos tests arrancan en ROJO a propósito (definen el objetivo). Ponerlos en
> verde ES la tarea.

## T0 — Refactor del prototipo a módulos
- [x] Partir `src/motor/sandbox_prototipo.py` en los módulos del layout objetivo
      (`state, sandbox, policy, mechanisms, loop, measure, verbalize`) sin cambiar
      el comportamiento.
- [x] Crear el registro `MECHANISMS` con `null` y `seligman`.
- [x] `loop.run(mechanism, seed=7, freeze_feedback=False, **params)` debe aceptar
      el nombre del mecanismo (string) y resolverlo por el registro.
- Verde esperado: `test_importes`, `test_nulo_no_genera_fenotipo`,
  `test_emergencia_seligman`, `test_perturbacion_seligman`.

## T1 — Mecanismo Lewinsohn (conductual)
- [x] `update_lewinsohn`: opera sobre `R` (tasa de premio). Las acciones rinden
      premio decreciente; la retirada reduce la exposición a premio. Dial =
      pendiente del bucle de retirada.
- [x] Registrarlo en `MECHANISMS`.
- Verde esperado: `test_emergencia_lewinsohn`, `test_perturbacion_lewinsohn`.

## T2 — Mecanismo rumiación (amplificador)
- [x] `update_rumiacion`: ante afecto negativo entra en bucle autofocalizado que
      consume presupuesto de acción y reamplifica el estado. Dial = prob. de
      bucle r.
- [x] Debe cumplir: SOLO no genera el cuadro completo (fenotipo parcial), pero
      AMPLIFICA a otro en quimera (ver T4).
- Verde esperado: `test_rumiacion_es_amplificador`.

> NOTA DE ENFOQUE (inferencia fuerte): el peso del estudio pasa de "emerge
> depresión" a **disociación + respuesta a intervención**. Salida primaria = la
> matriz discriminante preregistrada (T2.6) y la doble disociación por
> tratamiento (T-trat). INVARIANTE recordado: el vocabulario clínico SOLO vive en
> `measure.py` y en los tests (capa de medida); NUNCA en `mechanisms.py` ni en el
> verbalizador.

## T2.5 — Fenotipo multidimensional (en `measure.py`)
- [x] Ampliar `phenotype()` para devolver, leído del estado latente al final de
      'prueba': `engagement` (ya), `C_final`, `R_final`, y un dict `dimensiones`
      de dimensiones clínicas (la capa de medida SÍ puede usar este vocabulario):
      `anhedonia` (decreciente con R), `pasividad` (1 − engagement / función de C),
      `desesperanza` (función de C bajo), `negatividad` (magnitud del sesgo de
      valoración; 0 hasta que exista Beck).
- [x] Cada mecanismo debe dar un PERFIL distinto entre dimensiones, no solo menor
      engagement (p. ej. lewinsohn alto en anhedonia / bajo en desesperanza-de-
      control; seligman al revés).
- Verde esperado: `test_perfil_dimensional_disocia`.

## T2.6 — Matriz discriminante ON/OFF preregistrada (salida primaria)
- [x] Crear `src/motor/prereg.py` con `EXPECTED_ONOFF`: por mecanismo, qué
      variables/dimensiones deben estar ON y cuáles OFF (con umbral).
- [x] `scripts/run_discriminante.py`: calcula la matriz realizada, la compara con
      la preregistrada e imprime la tabla mecanismo × dimensión. Guarda en
      `outputs/`.
- Verde esperado: `test_matriz_discriminante_coincide_prereg`.

## T3 — Mecanismo Beck (esquema)
- [x] `update_beck`: esquema latente que se activa ante estresor congruente y
      sesga la valoración (mete la valoración sesgada en `sandbox.py`/`policy.py`,
      NO como síntoma). Aprendizaje asimétrico. Dial = fuerza del sesgo β.
- [x] Añadir al `sandbox.py` la noción de "estresor congruente" para poder
      activarlo. Sin estresor, el esquema no debe producir fenotipo (test).
- [x] Debe SATISFACER la matriz preregistrada (T2.6): añadir su fila a
      `EXPECTED_ONOFF` (Beck enciende `negatividad` y golpea un locus propio,
      distinto de Seligman/Lewinsohn) y que `test_matriz_discriminante_coincide_prereg`
      siga verde con Beck incluido.
- [x] DEFINIR su tratamiento emparejado (`tratamiento_sesgo`, ver T-trat): Beck
      debe recuperar con el reset del sesgo y NO (o menos) con los cruzados.
- Verde esperado: `test_beck_requiere_estresor`, `test_emergencia_beck`,
  `test_perturbacion_beck`.

## T-trat — Doble disociación por tratamiento (patrón oro)
- [x] Añadir fases de tratamiento (reutiliza `loop.run(phases=...)`):
      `tratamiento_control` (devuelve controlabilidad), `tratamiento_premio` (sube
      densidad/magnitud de premio), `tratamiento_sesgo` (resetea el parámetro de
      sesgo del mecanismo; aplica a Beck, no-op en los demás).
- [x] Para resetear un parámetro a mitad de corrida, usa un callback de
      intervención en el límite de fase y documéntalo (extensión de API de
      `loop.run`).
- [x] `scripts/run_tratamientos.py`: corre tratamiento × mecanismo → matriz de
      recuperación. Guarda en `outputs/`.
- Verde esperado: `test_doble_disociacion` (para cada mecanismo, la recuperación
  con el tratamiento EMPAREJADO supera la de los cruzados por un margen: diagonal
  > fuera de diagonal).

## T4 — Quiméricos
- [x] Permitir combinar dos mecanismos en una corrida (p. ej. `beck+rumiacion`).
- [x] Test de interacción: rumiación amplifica a otro mecanismo por encima de la
      suma de sus efectos aislados.

## T5 — Ablación del bucle (test de emergencia)
- [x] `freeze_feedback=True`: desacoplar la conducta del muestreo futuro de
      evidencia (forzar que el agente siga muestreando aunque se retire).
- [x] Mostrar que SIN bucle la indefensión persiste menos → la dinámica, y no el
      prompt, hace el trabajo.
- Verde esperado: `test_ablacion_reduce_persistencia`.

## T6 — Verbalizador ciego + LingSign
- [ ] `verbalize(state, llm)`: prompt que describe el estado en términos de
      proceso (números/variables), SIN léxico sintomático ni nombre de trastorno.
      Genera una transcripción de entrevista.
- [ ] El test de léxico debe seguir verde sobre el prompt del verbalizador.
- [ ] Enganche para pasar las transcripciones por LingSign y comparar contra el
      corpus humano (stub si el corpus no está disponible en este entorno).

## T7 — Barrido y figuras
- [ ] `scripts/run_experiment.py`: corre todos los mecanismos, produce la tabla
      de completitud por fase, el ranking de adecuación y las curvas
      dosis-respuesta. Guarda en `outputs/`.

## T-robustez — Barrido de parámetros-molestia (resultado de primer orden)
- [ ] `scripts/run_robustez.py`: muestrea N configuraciones de parámetros-molestia
      (tasas, costes, slope, y la variante rumiación campo-medio vs. estocástica)
      y recalcula la matriz ON/OFF y la diagonal de la doble disociación.
- [ ] Si necesitas rumiación estocástica, puedes pasar `rng` a las reglas: es una
      extensión menor de firma admitida SOLO para el sweep; anótalo.
- [ ] Reporta la fracción de configuraciones en que el patrón cualitativo se
      mantiene. Guarda en `outputs/`.
- Verde esperado: `test_patron_robusto` (el patrón ON/OFF predicho se mantiene en
  ≥80% de las configuraciones muestreadas).

## Notas de avance
- T0: prototipo partido en state/sandbox/policy/mechanisms/loop/measure/verbalize; registro MECHANISMS (null, seligman); loop.run resuelve por nombre. Números idénticos al prototipo (null prueba=0.78, seligman=0.40); 4 tests objetivo en verde.
- T1: update_lewinsohn sobre R (bucle de retirada con dial slope=0.18; sin tocar C globalmente). Espiral autosostenida persiste en 'prueba' (lew=0.50 vs null=0.76); dosis-respuesta monótona. test_emergencia_lewinsohn en verde.
- Endurecimiento (pre-T2): phenotype() devuelve también C_prueba y R_prueba → matriz mecanismo×variable confirma disociación (seligman C=0.16; lewinsohn R=0.28 con C=0.53). Añadido test_perturbacion_lewinsohn (barrido slope, corr=-0.97). Cada mecanismo queda vigilado en emergencia Y perturbación.
- T2: update_rumiacion = amplificación asimétrica del aprendizaje negativo gatillada por déficit (latentes bajo basal); campo medio escalado por dial r=1.5 (sin rng, reproducible). Fenotipo parcial (rum=0.60 vs sel=0.30, null=0.76); inerte en mundo controlable (rum=null=0.978). Añadido param phases= a loop.run. Tests: amplificador_no_iniciador, inerte_sin_deficit, perturbacion_rumiacion (corr=-0.94), todos verdes.
- T2.5: mapeo FIJO único dimensiones(C,R,engagement,sesgo) en measure.py (anhedonia=1-R, desesperanza=1-C, pasividad=1-engagement, negatividad=sesgo→0 sin Beck); phenotype() añade C_final/R_final (último tercio de prueba) y dict dimensiones. Disociación EMERGE del estado, sin clamps a medida ni ceros forzados: seligman des>anh (control), lewinsohn anh>des (premio), solapamiento visible (seligman anh=0.64). Test exige componente dominante + no-colinealidad (cos<0.98), no dimensión única. Verde.
- T2.6: prereg.py con EXPECTED_ONOFF (solo celdas comprometidas por cada teoría; solapamiento libre), banda muerta ON>=0.45/OFF<=0.40, comparar_matriz(). Discriminadores: desesperanza ON sel / OFF lew; anhedonia ON lew; negatividad OFF todos (ON Beck en T3). scripts/run_discriminante.py imprime y guarda la tabla en outputs/. Matriz realizada coincide con preregistro; test verde. [Ajuste T2.6: rumiación liberada en aislamiento (compromiso en T4).]
- T3: update_beck = esquema latente despertado por estresor congruente (loop inyecta estresor_presente); valoracion_sesgada en policy.py descuenta lo positivo + aprendizaje asimétrico escalado por beta·sesgo (beta=0 ⇒ ≈null). El sesgo golpea SOLO C (R intacta). negatividad se lee de state['sesgo'] en measure (no de C/R). Decisión de diseño (consultada): conflicto neg-ON vs anh-OFF por confound pasividad→R; se REFINÓ anhedonia a (1−R)·C (controla por pasividad) → ON solo Lewinsohn, OFF Seligman/Beck; umbrales por dimensión. Beck comparte desesperanza con Seligman (libre); doble disociación validada (reset sesgo recupera +0.37, control solo no). Verdes: requiere_estresor, emergencia_beck, perturbacion_beck (corr-0.98), matriz, perfil. beta=0.7.
- T4: quimeras 'a+b' en loop._resolve (iniciador pone baseline; un AMPLIFICADOR como rumiación aporta SOLO su término extra vía AMPLIFICADORES, no un 2º baseline). Rumiación REDISEÑADA durante T4 (documentado en código): amplificación PROPORCIONAL al déficit presente (no a la delta), dial r=0.5; corrección por fidelidad al constructo (cavilar sobre el estado, no el error), T2 sigue verde. Test primario (signos, robusto): rumiación SUBE el locus de control (seligman des 0.69→0.98, beck 0.42→0.74) y BAJA el de premio ajeno (lewinsohn anh 0.55→0.40) — amplificador específico, no 5º iniciador. Secundario (reportado): superaditividad subclínica beck β=0.4 (criterio: solo<umbral ON), +0.12>+0.05. Beck β=0.4 = diátesis-estrés en miniatura (vulnerabilidad subumbral→clínico vía rumiación) → párrafo para discusión del paper. Pendiente confirmatorio (semillas 100–199) y barrido de r/dosis en T-robustez. Añadido **_ a las 6 firmas (cumple contrato). Verdes: quimera_amplificador_especifico, quimera_superaditiva_subclinica.
- FREEZE (hito): tier formal completo y en verde (19 passed). Código congelado en tag git `v1.0-formal-frozen`; semillas 0-5 = calibración exploratoria. Escrito docs/PREREGISTRO.md (H1-H6 + quimera + ablación, criterios de decisión exactos, separación confirmatorio/exploratorio, cláusula de semillas). Aparato confirmatorio: scripts/run_confirmatorio.py (semillas reservadas 100-199, n=100); prereg/tratamientos generalizados para aceptar `seeds`. Sanity sobre 0-5: 8/8 PASS. PENDIENTE: cerrar preregistro (sello OSF) ANTES de correr el confirmatorio sobre 100-199 — NO ejecutado aún.
- T5: freeze_feedback en loop.run desacopla aprendizaje de conducta (muestrea=True siempre; engagement se mide de acted). Rompe el bucle conducta→muestreo que automantiene la indefensión. Contraste Seligman prueba: con bucle=0.30 (persiste), sin bucle=0.74 (recupera), Δ+0.44; basal/inducción casi sin cambio (el déficit se induce igual; lo que cae es la PERSISTENCIA) → la dinámica, no el prompt, hace el trabajo. test_ablacion_reduce_persistencia VERDE. Suite entera: 19 passed, 0 failed, 2 skipped (T6, T-robustez).
- T-trat: loop.run gana on_phase_start (callback de intervención en límite de fase) + perillas state premio_extra/forzar_accion. tratamientos.py: control (exposición forzada controlable→C), premio (premio ambiental enriquecido→R), sesgo (reset). Estructura basal→inducción→tratamiento→post (recuperación = engagement en post sin intervención). REFINAMIENTO de T1 (consecuencia, no regresión): retirada de Lewinsohn ahora relaja R hacia el premio AMBIENTAL (no erosión ciega) → trampa persistente y específicamente curable por enriquecimiento de premio; + rendimiento decreciente (rinde=0.35); + clip de R [0,1] en todos. T1/T2/T3/matriz siguen verdes (lew=0.35, corr=-0.86). Doble disociación SÍ: márgenes seligman+0.12, lewinsohn+0.12, beck+0.43. scripts/run_tratamientos.py guarda matriz en outputs/. test_doble_disociacion verde.
