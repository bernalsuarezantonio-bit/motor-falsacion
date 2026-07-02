# Hallazgos — robustez y exploratorio del desacople

> Análisis construidos ENCIMA del estado congelado `v1.0-formal-frozen`
> (commit `00664f44`). NO modifican mecanismos, umbrales ni diales congelados:
> varían parámetros en runtime y restauran. Tablas crudas en `outputs/`.
> **(1) es PREREGISTRADO (§6); (2) es EXPLORATORIO post-hoc (fuera del sello OSF).**

---

## 1 · Barrido de robustez (PREREGISTRADO §6)

`scripts/run_robustez.py --n 100` · tabla cruda en `outputs/robustez.txt`.
100 configuraciones de parámetros-molestia (rangos plausibles fijados a priori:
lr, cost, slope, g, beta, r, FORZAR, PREMIO_EXTRA), semillas de calibración 0–2
(las 100–199 no se reutilizan).

| componente | fracción mantiene patrón | criterio ≥80% |
|---|---|---|
| (a) matriz ON/OFF (H5) | **89%** | ✅ CUMPLE |
| (b) doble disociación diagonal (H6 cualitativo) | **48%** | ❌ NO CUMPLE |
| (c) signos de la quimera (CHI) | **85%** | ✅ CUMPLE |
| **patrón global (mínimo de a/b/c)** | **48%** | ❌ **NO CUMPLE** |

**Diagonal domina por fila (de 100 configs):** Seligman **62%** · Lewinsohn **70%** · Beck **100%**.

**Campo-medio vs estocástica (rumiación, signos sobre 0–5):** ambas preservan el
patrón — control-locus sube, premio-locus no sube, rum>sel. La estocasticidad no
rompe nada.

**Lectura:** la matriz discriminante (H5) y la quimera (CHI) son **robustas**
(≥85%). La **doble disociación NO es robusta** (48% global), con la fragilidad
concentrada en Seligman y Lewinsohn; Beck es sólido (100%). Coincide con el
confirmatorio: H6 cayó por margen en la fila de Seligman.

---

## 2 · Exploratorio post-hoc — premio DESACOPLADO del control

`scripts/run_exploratorio_desacoplado.py --n 100` · tabla cruda en
`outputs/exploratorio_desacople.txt`. Tratamiento NUEVO `premio_desacoplado`:
premio enriquecido en fase **incontrolable** (sube R, no da señal de éxito → no
toca C). `control` y `sesgo` se mantienen. Matriz 3×3 (calibración 0–5):

**Engagement = σ(C·R):**
```
              control   premio_desacoplado   sesgo     margen diagonal
 seligman      0.87*          0.37           0.69      +0.178  OK
 lewinsohn     0.84           0.38*          0.58      −0.466  NO domina
 beck          0.53           0.31           0.98*     +0.442  OK
```
**Latente C (locus control):**
```
              control   premio_desacoplado   sesgo     margen diagonal
 seligman      0.56*          0.18           0.46      +0.104  OK
 lewinsohn     0.83           0.45*          0.80      −0.384  NO domina
 beck          0.32           0.13           0.82*     +0.502  OK
```
**Latente R (locus premio):**
```
              control   premio_desacoplado   sesgo
 seligman      0.75*          0.40           0.60
 lewinsohn     0.53           0.20*          0.25     ← R de Lewinsohn NO sube de forma persistente
 beck          0.51           0.37           0.81*
```

**Barrido fila Seligman:** `control` domina a `premio_desacoplado` en **100%** de
las configuraciones (vs 62% con el premio congelado).

### Las tres preguntas (dato crudo)
1. **¿Levanta a Lewinsohn? NO.** engagement 0.38, R=0.20. El premio ambiental sube
   R durante el tratamiento incontrolable, pero relaja de vuelta en `post` (sin
   actividad sostenida): el boost **no persiste**.
2. **¿NO levanta a Seligman? CORRECTO.** engagement 0.37, C=0.18: sin señal de
   éxito, no restaura el control. La predicción se cumple para Seligman.
3. **¿Vuelve a dominar la diagonal en las 3 filas? NO.** Seligman ✅ y Beck ✅, pero
   **Lewinsohn ❌**: su emparejado (0.38) es el más bajo de su fila; `control`
   (0.84) lo recupera más. La disociación no se restaura: se rompe en otra fila.

### Conclusión: la fragilidad es INTRÍNSECA al sandbox, no del tratamiento
Tensión estructural irreducible en `engagement = σ(C·R)` con la dinámica de
Lewinsohn:
- Un premio que **levante** el atrapamiento-R persistente de Lewinsohn necesita
  **sostener actividad** → fase controlable → **filtra señal de control a
  Seligman** (premio congelado: recupera Lewinsohn pero rescata a Seligman →
  fila Seligman frágil, 62%).
- Un premio **puro/desacoplado** (incontrolable) **no toca C de Seligman** (fila
  Seligman al 100%) → pero **no persiste** para Lewinsohn → fila Lewinsohn rota.

No existe en este sandbox un único tratamiento de recompensa que cumpla ambos:
persistencia-vía-actividad y pureza-sin-señal-de-control son **mutuamente
excluyentes**. El desacople **traslada** la fragilidad de una fila a otra; no la
elimina. Por eso H6 cayó por margen y la disociación solo aguantó el 48% en
robustez: **no es ajuste de dosis, es la geometría del modelo de conducta** (un
único canal de engagement multiplicativo) frente a dos loci con vías de
recuperación incompatibles.

**Implicación para el paper (discusión):** la doble disociación por tratamiento es
sólida para Beck (locus de sesgo, separable de forma limpia) y direccionalmente
correcta para Seligman/Lewinsohn, pero su **especificidad cuantitativa** está
limitada por el acoplamiento C·R. Una versión futura con canales de conducta
separables (no un único producto) podría desacoplar las vías de recuperación; es
una predicción arquitectónica, no un parche de parámetros.

---

## 3 · Apéndice retrospectivo (v2·M4) — el gatillo real de rumiación

> Añadido al revisar `amplificar_rumiacion` durante v2·M4. NO modifica v1 (tag
> `v1.0-formal-frozen` intacto): es una nota interpretativa sobre qué mide el
> confirmatorio v1 a la luz de un bug encontrado en el código real.

El gatillo de rumiación de v1 disparaba **solo con déficit de C y solo `if acted`**,
en contra de su propio docstring ("C<C0 ó R<R0") y del constructo (Nolen-Hoeksema:
la rumiación es cavilar **en lugar de** actuar, y responde al afecto negativo, no
solo al de control). Efecto neto sobre v1: la rumiación estaba **SUBESTIMADA**, no
sobreestimada — se apagaba justo en el régimen inhibido (donde debería ser más
activa) e ignoraba el afecto de origen-premio.

- **No invalida los resultados cualitativos.** En las quimeras, los iniciadores
  generan déficit de C y el agente aún actúa a ratos, así que el gatillo *sí*
  disparaba en las condiciones correctas y sobre el eje correcto (control). Con el
  gatillo corregido (v2) se preservan la especificidad locus (rumiación potencia
  control, no premio: lew+rum NO sube anhedonia) y "amplificador-no-iniciador".
- **Sí obliga a matizar un resultado cuantitativo secundario.** La superaditividad
  subclínica (Beck β=0.4 + rumiación, "diátesis-estrés en miniatura") se midió en
  v1 con una rumiación demasiado débil (sub-firing). Con el gatillo corregido la
  interacción sigue siendo superaditiva, pero el **margen concreto** reportado en
  v1 era en parte artefacto del sub-firing **y** del techo de saturación (con la
  inducción por defecto de 200 pasos, la desesperanza de la quimera satura ~0.87).
  Verificado en v2 (semillas 0–5): la superaditividad estricta reaparece con
  holgura fuera del techo (inducción moderada: margen +0.25…+0.37) y solo colapsa
  en el régimen saturado. Ese margen no debe citarse como hallazgo cuantitativo
  robusto de v1; la dirección (superaditiva) sí se sostiene.
- **A re-verificar en v2·M2:** la robustez de la quimera (85% en el barrido §1) se
  calculó con el gatillo antiguo; recalcular bajo el corregido.
