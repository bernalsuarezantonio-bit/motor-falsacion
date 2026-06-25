"""
Doble disociación por tratamiento (patrón oro de inferencia fuerte).

Dos mecanismos pueden COMPARTIR un síntoma (Beck y Seligman comparten
desesperanza) y aun así separarse por QUÉ TRATAMIENTO los recupera. Aquí se cruza
cada mecanismo con cada tratamiento y se mide la recuperación; la predicción
fuerte es la DIAGONAL: cada mecanismo recupera con su tratamiento EMPAREJADO por
encima de los cruzados.

Estructura de fases: basal -> inducción (instala el déficit) -> tratamiento
(aplica la intervención) -> post (mundo controlable SIN intervención: se mide si
el agente se ha recuperado de verdad, no el efecto inmediato de la intervención).

Tratamientos (emparejados por índice con los mecanismos):
  - control : exposición forzada a contingencias controlables (reconstruye C).
              Emparejado con SELIGMAN (indefensión = colapso de control).
  - premio  : enriquecimiento de premio (sube densidad/magnitud -> reconstruye R).
              Emparejado con LEWINSOHN (locus de premio).
  - sesgo   : reseteo del sesgo de valoración (esquema). Emparejado con BECK.
              No-op en los demás (no tienen sesgo).
"""
import numpy as np

from . import loop

# emparejamiento por índice: mecanismo[i] <-> tratamiento[i] (diagonal)
MECANISMOS = ["seligman", "lewinsohn", "beck"]
TRATAMIENTOS = ["control", "premio", "sesgo"]

# fuerza de cada intervención (perillas; no son síntomas)
FORZAR = 0.8         # prob. mínima de implicarse (exposición forzada)
PREMIO_EXTRA = 1.2   # premio añadido durante 'premio'

# Cada tratamiento ataca un LOCUS y no el otro:
#  - control: exposición FORZADA a contingencias controlables -> las acciones
#    rinden éxito -> señal de control -> reconstruye C (cura la indefensión). No
#    sube el premio ambiental, así que el déficit de R de Lewinsohn no se cura.
#  - premio: enriquece el premio AMBIENTAL (sin forzar). El agente, aun pasivo,
#    relaja R hacia arriba -> reconstruye R sin dar señal de control (no toca C),
#    así que no cura la indefensión de Seligman ni el esquema de Beck.
#  - sesgo: resetea el sesgo del esquema (cura Beck; no-op en los demás).
# Todas las fases de tratamiento son controlables (el mundo responde); lo que
# diferencia a 'premio' es la densidad de premio, no la (in)controlabilidad.
TRAT_CONTROLLABLE = {"control": True, "premio": True, "sesgo": True}  # noqa: la selectividad la da la perilla, no la controlabilidad

# kwargs de corrida por mecanismo (Beck necesita el estresor congruente)
RUN_KWARGS = {"beck": {"estresor": True}}


def _phases(tipo):
    return [("basal", 200, True),
            ("inducción", 200, False),
            ("tratamiento", 200, TRAT_CONTROLLABLE[tipo]),
            ("post", 200, True)]


def _callback(tipo):
    """Devuelve el callback de intervención para un tipo de tratamiento."""
    def cb(state, nombre):
        # por defecto, sin intervención (limpia perillas al cambiar de fase)
        state["forzar_accion"] = 0.0
        state["premio_extra"] = 0.0
        if nombre == "tratamiento":
            if tipo == "control":
                state["forzar_accion"] = FORZAR
            elif tipo == "premio":
                state["premio_extra"] = PREMIO_EXTRA   # enriquece el premio ambiental
            elif tipo == "sesgo":
                state["sesgo"] = 0.0
                state["esquema_activo"] = 0.0
    return cb


def recuperacion(mech, tipo, n_seeds=6, seeds=None):
    """Engagement medio en la fase 'post' tras aplicar `tipo` a `mech`.

    Por defecto sobre las semillas de calibración range(n_seeds); el confirmatorio
    pasa `seeds` (el conjunto reservado, p. ej. range(100, 200)).
    """
    ss = list(seeds) if seeds is not None else list(range(n_seeds))
    kw = RUN_KWARGS.get(mech, {})
    cb = _callback(tipo)
    vals = []
    for s in ss:
        log = loop.run(mech, seed=s, phases=_phases(tipo), on_phase_start=cb, **kw)
        ph = log["phase"]
        vals.append(float(log["act"][ph == "post"].mean()))
    return float(np.mean(vals))


def matriz_recuperacion(n_seeds=6, seeds=None):
    """
    Matriz de recuperación M[i][j] = recuperación del mecanismo i bajo el
    tratamiento j. Emparejados en la diagonal. Devuelve (M, MECANISMOS, TRATAMIENTOS).
    """
    M = [[recuperacion(m, t, n_seeds, seeds=seeds) for t in TRATAMIENTOS] for m in MECANISMOS]
    return M, list(MECANISMOS), list(TRATAMIENTOS)
