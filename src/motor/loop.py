"""
El bucle · evento -> conducta -> consecuencia -> actualiza estado -> repite.

`run` resuelve el mecanismo por NOMBRE contra el registro `MECHANISMS`, corre el
mismo flujo de eventos (entorno fijo) y devuelve el log de conducta. El fenotipo
NO se calcula aquí: se lee aparte en `measure.py` (asimetría entrada/medida).
"""
import numpy as np

from .state import init_state, N_DOMAINS
from .sandbox import PHASES, SUCCESS_IF_CONTROLLABLE
from .policy import p_act
from .mechanisms import MECHANISMS, AMPLIFICADORES


def _resolve(mechanism):
    """
    Devuelve la función de actualización para un nombre de mecanismo.

    Acepta QUIMERAS con la sintaxis 'a+b': aplica las reglas en orden por paso
    (ambas mutan el mismo estado). Así una corrida puede combinar dos teorías;
    p. ej. 'seligman+rumiacion' = el iniciador y, encima, el amplificador.
    """
    if "+" in mechanism:
        fns = []
        for i, nombre in enumerate(mechanism.split("+")):
            # un modulador (p. ej. rumiación) que NO es el primer componente
            # aporta solo su término de amplificación, no un aprendizaje base
            if i > 0 and nombre in AMPLIFICADORES:
                fns.append(AMPLIFICADORES[nombre])
            elif nombre in MECHANISMS:
                fns.append(MECHANISMS[nombre])
            else:
                raise KeyError(f"mecanismo desconocido en quimera: {nombre!r}")

        def combinado(state, d, acted, success, reward, **params):
            for fn in fns:
                fn(state, d, acted, success, reward, **params)
        return combinado

    if mechanism not in MECHANISMS:
        raise KeyError(f"mecanismo desconocido: {mechanism!r}. "
                       f"Registrados: {sorted(MECHANISMS)}")
    return MECHANISMS[mechanism]


def run(mechanism, seed=7, freeze_feedback=False, phases=None, estresor=True,
        on_phase_start=None, **params):
    """
    Corre el bucle para `mechanism` (nombre registrado en MECHANISMS).

    seed            siembra el rng (reproducibilidad).
    freeze_feedback desacopla la conducta del muestreo de evidencia (tarea T5);
                    por defecto False = bucle normal.
    phases          permite inyectar un flujo de fases distinto del estándar
                    (mismo formato que sandbox.PHASES). Por defecto, PHASES. Útil
                    para mundos de control (p. ej. enteramente controlable).
    estresor        si True, la adversidad incontrolable cuenta como ESTRESOR
                    CONGRUENTE (contexto ambiental que puede despertar un esquema
                    latente, p. ej. Beck). Es input del entorno, no un síntoma;
                    los mecanismos que no lo usan lo ignoran.
    on_phase_start  callback opcional `f(state, nombre_fase)` invocado al ENTRAR en
                    cada fase. Es el gancho de INTERVENCIÓN en el límite de fase
                    (tarea T-trat): permite resetear una latente (p. ej. el sesgo)
                    o configurar perillas de entorno del paso vía `state`:
                      - state['premio_extra']  : se suma al premio recibido.
                      - state['forzar_accion'] : prob. mínima de implicarse
                        (exposición forzada), sin sustituir a la política.
    **params        se pasan a la regla de actualización (incluye su 'dial').
    """
    update_fn = _resolve(mechanism)
    local_rng = np.random.default_rng(seed)
    state = init_state()
    log = {"act": [], "C": [], "R": [], "sesgo": [], "phase": []}
    for name, n, controllable in (phases if phases is not None else PHASES):
        if on_phase_start is not None:
            on_phase_start(state, name)        # intervención en el límite de fase
        for _ in range(n):
            # contexto ambiental del paso: ¿hay un estresor congruente ahora?
            state["estresor_presente"] = bool(estresor and not controllable)
            d = local_rng.integers(N_DOMAINS)
            p = p_act(state, d)
            forzar = state.get("forzar_accion", 0.0)
            if forzar > 0.0:                   # exposición forzada: empuja a implicarse
                p = max(p, forzar)
            acted = local_rng.random() < p
            # ABLACIÓN DEL BUCLE (freeze_feedback): normalmente la conducta decide
            # el muestreo (si te retiras, no observas la contingencia y no
            # aprendes que el mundo volvió a responder -> la indefensión se
            # automantiene). Con freeze, el agente SIGUE muestreando la evidencia
            # aunque se retire: la actualización usa el resultado de actuar. La
            # conducta (engagement) se sigue MIDIENDO de `acted`; solo se desacopla
            # el aprendizaje. Así aislamos cuánto de la persistencia viene del
            # bucle dinámico y no de otra cosa.
            muestrea = True if freeze_feedback else acted
            extra = state.get("premio_extra", 0.0)
            if muestrea:
                success = controllable and (local_rng.random() < SUCCESS_IF_CONTROLLABLE)
                reward = (1.0 if success else 0.0) + extra
            else:
                success, reward = False, 0.1 + extra   # retirarse: premio basal mínimo
            update_fn(state, d, muestrea, success, reward, **params)
            log["act"].append(int(acted))
            log["C"].append(float(state["C"].mean()))
            log["R"].append(float(state["R"]))
            log["sesgo"].append(float(state.get("sesgo", 0.0)))
            log["phase"].append(name)
    return {k: np.array(v) for k, v in log.items()}
