# Motor de falsación mecanismo→fenotipo

Construye pacientes virtuales **desde un mecanismo generador** (una teoría de por
qué aparece un trastorno) y comprueba si el fenotipo clínico **emerge**. Caso
piloto: depresión. El prototipo demuestra que la indefensión aprendida emerge de
una regla de actualización, sin meter síntomas ni la etiqueta en el agente.

## Arranque rápido

```bash
pip install -r requirements.txt
python src/motor/sandbox_prototipo.py      # corre el prototipo de referencia
pytest -q                                  # estado de los invariantes
```

## Cómo trabajar con Claude Code

1. Abre este repositorio con Claude Code.
2. Claude Code lee `CLAUDE.md` (arquitectura, contrato e invariantes) y
   `docs/PLAN.md` (el backlog de tareas).
3. Pídele: *"lee CLAUDE.md y docs/PLAN.md y empieza por la tarea T0; corre
   pytest antes y después de cada cambio."*
4. Va cerrando tareas de arriba abajo, poniendo los tests en verde, y deja notas
   de avance al final de `docs/PLAN.md`.

Algunos tests arrancan en SKIP/ROJO a propósito: marcan el objetivo de cada tarea.

## Estructura

```
CLAUDE.md                      brief para Claude Code (LÉELO)
docs/PLAN.md                   backlog de tareas
docs/lexico_prohibido.txt      lista negra anti-circularidad
src/motor/sandbox_prototipo.py prototipo de referencia (Seligman, ya emerge)
src/motor/                     módulos objetivo tras el refactor (T0)
tests/test_invariantes.py      invariantes metodológicos como tests
scripts/run_experiment.py      entrypoint de experimentos (tarea T7)
outputs/                       figuras y tablas
```

## Nota sobre el sellado del preregistro v2

El sellado del preregistro v2 es el TAG ANOTADO `v2.1-prereg-sealed` (su mensaje
contiene la declaración); el commit subyacente `6c4adf4` se commiteó como
borrador por diseño — el sello es el tag, no el mensaje del commit.

## La idea en una frase

El DSM nunca entra en el agente; solo sirve para puntuar su salida. El fenotipo
no se programa: cae solo cuando el mecanismo opera sobre la corriente de eventos.
