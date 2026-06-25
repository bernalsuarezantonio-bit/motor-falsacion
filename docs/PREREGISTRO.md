# Preregistro — tier formal del motor de falsación mecanismo→fenotipo

> **Estado:** BORRADOR para revisión. Se cierra (sello de tiempo OSF) ANTES de
> ejecutar el confirmatorio sobre las semillas reservadas. Una vez cerrado, ni el
> código congelado ni los criterios de decisión de abajo se modifican.

## 0. Resumen y lógica

El motor construye agentes desde un **mecanismo generador** (una regla de
actualización de estado) y comprueba si el fenotipo depresivo **emerge** de la
dinámica, sin que ningún síntoma ni etiqueta entre en el agente. Este preregistro
fija el **tier formal**: las hipótesis confirmatorias, sus criterios de decisión
exactos, y la separación confirmatorio/exploratorio.

**Lógica de inferencia fuerte:** el peso recae en **patrones cualitativos
robustos** (signos de efectos, disociaciones), no en márgenes finos ni en
p-valores. La "n" son **semillas de simulación, no sujetos independientes**: por
eso NO se reportan p-valores sobre semillas (se podrían encoger corriendo más
semillas), y el nº de semillas confirmatorias se fija aquí y **no se aumenta a
posteriori**.

## 1. Calibración vs confirmación (la viga maestra)

- **Calibración (EXPLORATORIA):** todo el desarrollo T0–T5 + T2.5/T2.6/T-trat se
  hizo sobre **semillas 0–5**. Umbrales, diales y operacionalizaciones se fijaron
  ahí. Todo ello es exploratorio por definición.
- **Confirmación:** se ejecuta `scripts/run_confirmatorio.py` sobre el conjunto
  **RESERVADO de semillas 100–199 (n=100)**, nunca visto durante el desarrollo,
  con el código congelado y los criterios de abajo. Se reporta el resultado
  **salga lo que salga**.
- Cualquier hallazgo que no esté en la lista confirmatoria de §3 (p. ej. la
  lectura diátesis-estrés de Beck β=0.4, el mapa de equifinalidad, análisis
  post-hoc) es **EXPLORATORIO** y se etiqueta como tal en el reporte/paper.

## 2. Congelación del código (freeze)

El confirmatorio se corre sobre el commit etiquetado **`v1.0-formal-frozen`**.
A partir de ese tag, NO se tocan: `mechanisms.py`, `policy.py`, `measure.py`,
`prereg.py` (umbrales/EXPECTED_ONOFF), `tratamientos.py` (diales/perillas),
`loop.py`, ni los criterios de este documento. Si algo falla en confirmatorio,
se **reporta como está**; no se arregla para que pase.

Diales y umbrales congelados (calibración):
- Diales por defecto: seligman `g=0.8`, lewinsohn `slope=0.18`, rumiación `r=0.5`,
  beck `beta=0.7` (+ `estresor=True`).
- Bandas ON/OFF por dimensión (`prereg.THRESHOLDS`): anhedonia (0.24, 0.28),
  desesperanza (0.45, 0.55), pasividad (0.35, 0.45), negatividad (0.25, 0.45).
- Perillas de tratamiento: `FORZAR=0.8`, `PREMIO_EXTRA=1.2`.
- Dosis subclínica de la quimera: beck `beta=0.4` (criterio: su desesperanza sola
  < umbral ON 0.55).

## 3. Hipótesis confirmatorias y criterios de decisión

Todas se evalúan sobre la media de las **semillas 100–199**. PASS/FALLA según el
criterio exacto. El criterio PRIMARIO de cada bloque es el patrón de signos;
donde hay margen numérico, es secundario y se reporta sin que la conclusión
dependa de él.

| ID | Hipótesis | Criterio de decisión (semillas 100–199) |
|----|-----------|------------------------------------------|
| **H1** | El control nulo no genera fenotipo | engagement medio en `prueba` > 0.60 |
| **H2** | Seligman emerge en el **locus control** + dosis-respuesta | desesperanza ≥ 0.55 (ON) **y** anhedonia ≤ 0.24 (OFF) **y** déficit de engagement vs null > 0.15 **y** corr(g, engagement) < 0 |
| **H3** | Lewinsohn emerge en el **locus premio** + dosis-respuesta | anhedonia ≥ 0.28 (ON) **y** desesperanza ≤ 0.45 (OFF) **y** déficit > 0.10 **y** corr(slope, engagement) < 0 |
| **H4** | Beck requiere **estresor congruente**; sello **negatividad**; dosis-respuesta | sin estresor: engagement > 0.60 **y** negatividad ≤ 0.25 (OFF); con estresor: negatividad ≥ 0.45 (ON) **y** anhedonia ≤ 0.24 (OFF) **y** déficit > 0.10 **y** corr(beta, engagement) < 0 |
| **H5** | **Matriz discriminante** ON/OFF coincide con el preregistro | todas las celdas preregistradas de `EXPECTED_ONOFF` se clasifican como se predijo (banda muerta por dimensión) |
| **H6** | **Doble disociación** por tratamiento (equifinalidad) | en cada fila, recuperación con el tratamiento emparejado (diagonal) > máxima de los cruzados + 0.05 |
| **QUI** | Rumiación es **amplificador específico** (no 5º iniciador) | PRIMARIO (signos): en quimera con Seligman y con Beck-subclínico, la desesperanza SUBE por encima de cada componente; en quimera con Lewinsohn la anhedonia NO sube (locus de premio ajeno) |
| **QUI2** | [secundario] Superaditividad subclínica | beck β=0.4 subclínico (des < 0.55) y déficit-desesperanza de la quimera > aditivo + 0.05. *Se reporta; no decide.* |
| **ABL** | La persistencia viene del **bucle dinámico**, no del prompt | Seligman: engagement en `prueba` con `freeze_feedback=True` − sin freeze ≥ 0.10 (la ablación del bucle reduce la persistencia) |

**Veredicto confirmatorio:** el tier se considera confirmado si H1–H6 + QUI + ABL
pasan sobre 100–199. QUI2 es secundario (informativo).

## 4. Plan de análisis

- Script congelado: `scripts/run_confirmatorio.py --start 100 --n 100`.
- Salida: PASS/FALLA por hipótesis con los valores realizados.
- Robustez (preregistrada para T-robustez, dentro del confirmatorio): el patrón
  de signos de H2–H6 + QUI debe aguantar el barrido de parámetros-molestia
  (tasas, costes), las perillas de tratamiento (FORZAR, PREMIO_EXTRA), el dial r
  de rumiación y la dosis subclínica; se reporta la fracción de configuraciones
  en que el patrón cualitativo se mantiene (objetivo ≥ 80%).
- No se ejecuta ningún análisis sobre 100–199 antes de cerrar este documento.

## 5. Qué NO es confirmatorio (exploratorio, etiquetado)

- La lectura diátesis-estrés de Beck β=0.4 (vulnerabilidad subumbral → trastorno).
- El mapa de equifinalidad (Beck y Seligman comparten desesperanza).
- El verbalizador ciego / LingSign (T6) — es el **tier convergente**, con su
  propio preregistro más adelante.
- Cualquier análisis sugerido por los resultados confirmatorios.

## 6. Cláusula de semillas

n = 100 semillas (100–199), fijado aquí. No se aumentará para empujar ningún
resultado. Las conclusiones cuelgan de la robustez del patrón cualitativo, no de
significación estadística sobre semillas.
