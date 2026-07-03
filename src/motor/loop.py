"""
El bucle · evento -> conducta (2 canales) -> consecuencia -> actualiza -> repite.

`run` resuelve el mecanismo por NOMBRE contra `MECHANISMS`, corre el mismo flujo
de eventos (entorno fijo) y devuelve el log. El fenotipo se lee aparte en
`measure.py` (asimetría entrada/medida).

v2·M1 — CONDUCTA MULTICANAL. Cada paso el agente decide en DOS canales separables:
  - instrumental (p_control, drive = C[d]): intento de ejercer control. Solo este
    canal, y solo en mundo controlable, produce SEÑAL DE ÉXITO -> aprendizaje de C.
  - consumatorio (p_reward, drive = R): búsqueda de premio. Solo este canal produce
    PREMIO -> aprendizaje de R.
La conducta observada (engagement) es la media de los dos canales: cae si CUALQUIER
locus se retira (emergencia), pero cada canal se recupera por su vía propia. Romper
la atribución conducta->señal (éxito solo del canal instrumental, premio solo del
consumatorio) es lo que desacopla las vías de recuperación (fin de la fuga
premio->C de v1).
"""
import numpy as np

from .state import init_state, N_DOMAINS
from .sandbox import PHASES, SUCCESS_IF_CONTROLLABLE
from .policy import p_control, p_reward
from .mechanisms import MECHANISMS, AMPLIFICADORES

AMBIENTE_PREMIO = 0.1   # premio ambiental basal disponible sin buscarlo (bajo)


def _resolve(mechanism):
    """
    Devuelve la función de actualización para un nombre de mecanismo.

    Acepta QUIMERAS con la sintaxis 'a+b': aplica las reglas en orden por paso
    (ambas mutan el mismo estado). Un modulador (p. ej. rumiación) que NO es el
    primer componente aporta solo su término de amplificación, no un aprendizaje
    base.
    """
    if "+" in mechanism:
        fns = []
        for i, nombre in enumerate(mechanism.split("+")):
            if i > 0 and nombre in AMPLIFICADORES:
                fns.append(AMPLIFICADORES[nombre])
            elif nombre in MECHANISMS:
                fns.append(MECHANISMS[nombre])
            else:
                raise KeyError(f"mecanismo desconocido en quimera: {nombre!r}")

        def combinado(state, d, acted_c, acted_r, success, reward, **params):
            for fn in fns:
                fn(state, d, acted_c, acted_r, success, reward, **params)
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
    freeze_feedback ablación del bucle (T5): desacopla el APRENDIZAJE DE CONTROL de
                    la conducta instrumental. El canal instrumental sigue MIDIÉNDOSE
                    de acted_c, pero la señal de éxito se muestrea aunque el agente
                    se retire -> aísla cuánta persistencia viene del bucle dinámico.
    phases          flujo de fases (formato de sandbox.PHASES). Por defecto PHASES.
    estresor        si True, la adversidad incontrolable cuenta como ESTRESOR
                    CONGRUENTE (puede despertar un esquema latente, p. ej. Beck).
    on_phase_start  callback `f(state, nombre_fase)` al ENTRAR en cada fase (gancho
                    de INTERVENCIÓN del límite de fase, T-trat). Perillas por `state`:
                      - state['premio_extra']  : sube el premio ambiental y el
                        premio obtenido al buscarlo (tratamiento de premio).
                      - state['forzar_accion'] : prob. mínima del canal INSTRUMENTAL
                        (exposición forzada a contingencias controlables).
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
            state["estresor_presente"] = bool(estresor and not controllable)
            d = local_rng.integers(N_DOMAINS)

            # --- canal INSTRUMENTAL (control) ---
            pc = p_control(state, d)
            forzar = state.get("forzar_accion", 0.0)
            if forzar > 0.0:                   # exposición instrumental forzada
                pc = max(pc, forzar)
            acted_c = local_rng.random() < pc
            # señal de éxito: SOLO del canal instrumental, y solo si el mundo
            # responde. Con freeze se muestrea aunque el agente se retire.
            muestrea_c = True if freeze_feedback else acted_c
            success = bool(muestrea_c and controllable
                           and (local_rng.random() < SUCCESS_IF_CONTROLLABLE))

            # --- canal CONSUMATORIO (premio) ---
            pr = p_reward(state)
            acted_r = local_rng.random() < pr
            extra = state.get("premio_extra", 0.0)
            if acted_r:
                # buscar premio: el mundo lo entrega si responde (controllable)
                cobra = controllable and (local_rng.random() < SUCCESS_IF_CONTROLLABLE)
                reward = (1.0 if cobra else 0.0) + extra
            else:
                # retirarse del premio: solo el premio ambiental (enriquecible)
                reward = AMBIENTE_PREMIO + extra

            update_fn(state, d, muestrea_c, acted_r, success, reward, **params)

            # engagement observado = media de los dos canales (cae si cualquiera
            # se retira). La medida sigue leyéndose de la CONDUCTA, no del estado.
            log["act"].append(0.5 * (int(acted_c) + int(acted_r)))
            log["C"].append(float(state["C"].mean()))
            log["R"].append(float(state["R"]))
            log["sesgo"].append(float(state.get("sesgo", 0.0)))
            log["phase"].append(name)
    return {k: np.array(v) for k, v in log.items()}
