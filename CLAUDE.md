# CLAUDE.md — Motor de falsación mecanismo→fenotipo

Este archivo orienta a Claude Code. Léelo entero antes de tocar nada.

## Qué es este proyecto

Un motor que construye pacientes virtuales **desde un mecanismo generador** (una
teoría de *por qué* aparece un trastorno) y comprueba si el fenotipo clínico
**emerge** de ese mecanismo operando sobre una corriente de eventos. El caso
piloto es la depresión. Enfrentamos teorías rivales y usamos la
**no-generatividad como evidencia en contra** de una teoría.

El prototipo de referencia que ya funciona está en
`src/motor/sandbox_prototipo.py`. Demuestra que la indefensión aprendida
(Seligman) emerge de una regla de actualización, sin que en el agente aparezca
nunca un síntoma ni la palabra "depresión".

## INVARIANTES (no negociables — los tests los vigilan)

1. **Asimetría entrada/medida.** El agente solo recibe eventos + una regla de
   proceso. El fenotipo se LEE de su conducta a posteriori. El DSM, los nombres
   de instrumentos (PHQ-9, BDI) y el léxico sintomático **NUNCA** entran en la
   definición del agente, ni en `mechanisms.py`, ni en el prompt del
   verbalizador. Solo pueden aparecer en la capa de medida (`measure.py`) y en
   los tests.
2. **Nada puntuable como síntoma en la entrada.** Las variables de estado y las
   reglas se nombran en términos de PROCESO y AGUAS ARRIBA (expectativa de
   control, tasa de premio, esquema latente, modo de procesamiento), nunca como
   síntomas (tristeza, anhedonia, desesperanza, culpa…). Lista negra en
   `docs/lexico_prohibido.txt`; el test `test_sin_lexico_sintomatico` la aplica.
3. **El control nulo no genera fenotipo.** El agente `null` no debe deprimirse
   (chequeo de falso positivo). Vigilado por `test_nulo_no_genera_fenotipo`.
4. **El fenotipo debe EMERGER, no programarse.** Cada mecanismo es una regla de
   actualización sobre el estado; los síntomas salen de la dinámica + la
   experiencia, no de una estipulación.
5. **Especificidad de perturbación.** Mover el "dial" de un mecanismo debe
   desplazar el fenotipo en la dirección que predice esa teoría. Vigilado por
   `test_perturbacion_*`.

Si una tarea te empuja a violar un invariante, PARA y déjalo anotado en
`docs/PLAN.md` en vez de romperlo.

## Arquitectura objetivo (refactor del prototipo)

Layout de `src/motor/`:

- `state.py`     — `init_state() -> dict`. Variables latentes (C, R, u, …). Sin síntomas.
- `sandbox.py`   — `PHASES` y la generación de eventos (controlabilidad, dominio, premio, estresores). Mismo flujo para todos los agentes (entorno fijo = control experimental).
- `policy.py`    — `p_act(state, d, **kw) -> float`. De estado a conducta (implicarse/retirarse).
- `mechanisms.py`— las reglas de actualización + el registro `MECHANISMS`. AQUÍ vive cada teoría.
- `loop.py`      — `run(mechanism, seed=7, freeze_feedback=False, **params) -> dict`. El bucle evento→conducta→consecuencia→actualiza.
- `measure.py`   — `phenotype(log) -> dict`. Lee el fenotipo de la conducta. ÚNICO sitio donde puede vivir vocabulario de medida.
- `verbalize.py` — `verbalize(state, llm=None) -> str`. Enganche del LLM CIEGO al trastorno (traduce el estado a habla; sin léxico sintomático en el prompt).

Entrypoint: `scripts/run_experiment.py` genera tablas y figuras en `outputs/`.

## Contrato de un mecanismo (firma EXACTA)

```python
def update_<nombre>(state: dict, d: int, acted: bool,
                    success: bool, reward: float, **params) -> None:
    """Muta `state` in place. Una teoría = una regla. Sin síntomas en el cuerpo."""
```

Y se registra:
```python
MECHANISMS = {
    "null":      update_null,
    "seligman":  update_seligman,
    "lewinsohn": update_lewinsohn,
    "beck":      update_beck,
    "rumiacion": update_rumiacion,
}
```

Cada mecanismo expone su "dial" como un `param` con default (p. ej. Seligman: `g`;
Lewinsohn: la pendiente de retirada; Beck: la fuerza del sesgo β; rumiación: la
prob. de bucle r).

## Cómo se traduce cada teoría (sin colar síntomas)

- **null**: aprende la controlabilidad real, local y simétrico. Línea base.
- **seligman** (ya hecho): fracaso atribuido interno-estable-global; la
  globalización se abre con la incontrolabilidad percibida `u`.
- **lewinsohn**: opera sobre `R` (tasa de premio). Las acciones rinden cada vez
  menos premio; la retirada reduce la exposición a premio (bucle ambiental).
  Dial = pendiente del bucle de retirada.
- **beck**: esquema latente dormido; ante un estresor congruente se activa y
  sesga la valoración de eventos ambiguos (la valoración entra en `sandbox.py`
  o `policy.py`, no como síntoma). Aprendizaje asimétrico (lo negativo actualiza
  más que lo positivo). Dial = fuerza del sesgo β. NB: la tríada debe EMERGER.
- **rumiacion**: ante afecto negativo, entra en bucle autofocalizado que consume
  el "presupuesto" de acción y reamplifica el estado negativo. Es AMPLIFICADOR,
  no iniciador: solo no debería generar el cuadro completo, pero sí intensificar
  a otro en condición quimérica. Dial = prob. de entrar en bucle r.

## Flujo de trabajo

1. Trabaja una tarea de `docs/PLAN.md` cada vez, de arriba abajo.
2. Antes de empezar, corre `pytest -q` para ver el estado (algunos tests están
   en ROJO a propósito; tu trabajo es ponerlos en verde).
3. Tras cada cambio: `pytest -q`. No marques una tarea hecha si hay tests en rojo
   que tu cambio debía arreglar.
4. Cuando termines una tarea, márcala en `docs/PLAN.md` y deja una nota de una
   línea de qué hiciste.
5. No añadas dependencias nuevas sin anotarlo. Stack: Python + numpy + matplotlib
   + pytest. El LLM del verbalizador se llama por API solo en `verbalize.py`.

## Convenciones

- Comentarios y docstrings en español.
- Estado se muta in place; las funciones de mecanismo no devuelven nada.
- Reproducibilidad: todo lo aleatorio pasa por un `rng` sembrado.
- Nada de hardcodear los "dials": son `params` con default.
- Si dudas entre dos operacionalizaciones, elige la más *de proceso* y anótalo.
