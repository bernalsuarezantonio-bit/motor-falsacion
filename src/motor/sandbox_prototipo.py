"""
Motor generativo en sandbox — prototipo mínimo ejecutable.

Demuestra la TESIS CENTRAL del proyecto: un fenotipo depresivo (aquí, la
indefensión aprendida) EMERGE de un mecanismo —una regla de actualización—
operando sobre una corriente de eventos. En el agente no aparece NUNCA un
síntoma ni la palabra "depresión": solo variables aguas arriba (expectativa
de control, tasa de premio) y una regla de cómo se actualizan.

Tres cosas se ven correr:
  1. EMERGENCIA   : el agente-mecanismo se queda pasivo aunque el mundo vuelva
                    a ser controlable (= indefensión). El agente nulo se recupera.
  2. CONTROL NULO : sin regla depresógena, no hay fenotipo (chequeo de falso positivo).
  3. PERTURBACIÓN : moviendo el "dial" del mecanismo (g = globalidad de la
                    atribución) se obtiene una curva dosis-respuesta.

ASIMETRÍA ENTRADA/MEDIDA (clave anti-circularidad):
  - ENTRADA: el agente solo recibe eventos + una regla de proceso.
  - MEDIDA : el fenotipo se LEE de su conducta a posteriori (engagement, etc.).
             El DSM nunca entra; solo serviría para puntuar la salida.

Requisitos: numpy, matplotlib.  Ejecutar: python motor_generativo_sandbox.py
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
N_DOMAINS = 3  # el agente vive en varios "dominios" de vida (trabajo, social, self)


# ─────────────────────────────────────────────────────────────────────────────
# 1. SANDBOX  ·  corriente de eventos con fases de controlabilidad del entorno
# ─────────────────────────────────────────────────────────────────────────────
# El MISMO flujo de eventos para todos los agentes: las diferencias de fenotipo
# se deben al MECANISMO, no al mundo (control experimental: entorno fijo).
PHASES = [("basal", 200, True),       # el mundo responde a la acción
          ("inducción", 200, False),  # el mundo NO responde (incontrolable)
          ("prueba", 200, True)]      # el mundo vuelve a responder
SUCCESS_IF_CONTROLLABLE = 0.85        # prob. de éxito al actuar en mundo controlable


# ─────────────────────────────────────────────────────────────────────────────
# 2. ESTADO INTERNO  ·  variables continuas AGUAS ARRIBA (no son síntomas)
# ─────────────────────────────────────────────────────────────────────────────
def init_state():
    return {
        "C": np.full(N_DOMAINS, 0.7),  # expectativa de control, por dominio
        "R": 0.6,                       # tasa de premio esperada
        "u": 0.0,                       # incontrolabilidad percibida (fracaso pese a actuar)
    }


# ─────────────────────────────────────────────────────────────────────────────
# 3. POLÍTICA  ·  de estado interno a conducta (implicarse vs. retirarse)
# ─────────────────────────────────────────────────────────────────────────────
def p_act(state, d, cost=0.15, k=8.0):
    # valor esperado de actuar = control esperado * premio esperado − coste
    ev = state["C"][d] * state["R"] - cost
    return 1.0 / (1.0 + np.exp(-k * ev))


# ─────────────────────────────────────────────────────────────────────────────
# 4. MECANISMO  ·  la regla de actualización. AQUÍ vive la teoría.
# ─────────────────────────────────────────────────────────────────────────────
def update_null(state, d, acted, success, reward, lr=0.08):
    """Agente racional: aprende la controlabilidad real, local y simétrico."""
    if acted:
        target = 1.0 if success else 0.0
        state["C"][d] += lr * (target - state["C"][d])
    state["R"] += lr * (reward - state["R"])
    np.clip(state["C"], 0.0, 1.0, out=state["C"])


def update_seligman(state, d, acted, success, reward,
                    g=0.8, lr_neg=0.18, lr_pos=0.03, lr_u=0.06, lr=0.08):
    """
    Indefensión aprendida (atribución interna-ESTABLE-GLOBAL).
    g       = globalidad: cuánto se generaliza el fracaso a TODOS los dominios.
    lr_neg  = aprendizaje del fracaso.
    lr_pos  = aprendizaje del éxito (lento => 'estable': revisa despacio al alza).
    'u'     = incontrolabilidad percibida; modula la GLOBALIDAD. En un mundo
              controlable (fracasos aislados) u≈0 y el fracaso NO se generaliza;
              cuando el actuar deja de funcionar, u sube y el bajón se vuelve global.
    Nada aquí menciona tristeza, anhedonia ni depresión: es solo cómo se
    actualiza la expectativa de control ante la evidencia.
    """
    if acted:
        state["u"] += lr_u * ((0.0 if success else 1.0) - state["u"])
        target = 1.0 if success else 0.0
        delta = target - state["C"][d]
        if delta < 0:                                   # fracaso
            glob = lr_neg * g * state["u"]              # global, abierto por la incontrolabilidad
            loc = lr_neg * (1.0 - g) * 0.5              # reacción local siempre presente
            state["C"][:] += glob * delta               # a todos los dominios
            state["C"][d] += loc * delta                # extra en el dominio actuado
        else:                                           # éxito -> local y lento (estable)
            state["C"][d] += lr_pos * delta
    state["R"] += lr * (reward - state["R"])
    np.clip(state["C"], 0.0, 1.0, out=state["C"])


# ─────────────────────────────────────────────────────────────────────────────
# 5. EL BUCLE  ·  evento -> conducta -> consecuencia -> actualiza estado -> repite
# ─────────────────────────────────────────────────────────────────────────────
def run(update_fn, seed=7, **mech_kwargs):
    local_rng = np.random.default_rng(seed)
    state = init_state()
    log = {"act": [], "C": [], "phase": []}
    for name, n, controllable in PHASES:
        for _ in range(n):
            d = local_rng.integers(N_DOMAINS)
            acted = local_rng.random() < p_act(state, d)
            if acted:
                success = controllable and (local_rng.random() < SUCCESS_IF_CONTROLLABLE)
                reward = 1.0 if success else 0.0
            else:
                success, reward = False, 0.1   # retirarse: premio basal mínimo
            update_fn(state, d, acted, success, reward, **mech_kwargs)
            log["act"].append(int(acted))
            log["C"].append(float(state["C"].mean()))
            log["phase"].append(name)
    return {k: np.array(v) if k != "phase" else np.array(v) for k, v in log.items()}


# ─────────────────────────────────────────────────────────────────────────────
# 6. MEDIDA DEL FENOTIPO  ·  se LEE de la conducta (el DSM no entró en el agente)
# ─────────────────────────────────────────────────────────────────────────────
def phenotype(log):
    ph = log["phase"]
    return {p: float(log["act"][ph == p].mean()) for p in ["basal", "inducción", "prueba"]}


def smooth(x, w=25):
    return np.convolve(x, np.ones(w) / w, mode="same")


# ─────────────────────────────────────────────────────────────────────────────
# 7. (OPCIONAL) VERBALIZADOR  ·  punto de enganche del LLM, CIEGO al trastorno
# ─────────────────────────────────────────────────────────────────────────────
def verbalize(state):
    """
    Aquí enchufarías el LLM para traducir el estado interno a habla clínica.
    REGLA: el prompt describe el estado (p. ej. 'expectativa de control = 0.1')
    SIN léxico sintomático ni nombre de trastorno. El síntoma debe salir de la
    traducción honesta del estado, no de recitar el manual. Stub por ahora.
    """
    return (f"[estado] control≈{state['C'].mean():.2f} · premio_esperado≈{state['R']:.2f} "
            f"→ (traducir con LLM ciego a habla de entrevista)")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    log_null = run(update_null)
    log_selig = run(update_seligman, g=0.8)

    ph_null, ph_selig = phenotype(log_null), phenotype(log_selig)
    print("Tasa de implicación (engagement) por fase:")
    print(f"  {'fase':<11}{'nulo':>8}{'seligman':>10}")
    for p in ["basal", "inducción", "prueba"]:
        print(f"  {p:<11}{ph_null[p]:>8.2f}{ph_selig[p]:>10.2f}")
    print(f"\nFENOTIPO EMERGENTE: en 'prueba' (mundo ya controlable de nuevo) el agente")
    print(f"nulo recupera la conducta ({ph_null['prueba']:.2f}) y el de Seligman se")
    print(f"queda pasivo ({ph_selig['prueba']:.2f}) = indefensión aprendida.")
    print(f"\n{verbalize(init_state())}")

    # ── Dial sweep: dosis-respuesta sobre g (globalidad de la atribución) ──
    gs = np.linspace(0.0, 1.0, 11)
    test_eng = []
    for g in gs:
        accum = [phenotype(run(update_seligman, seed=s, g=g))["prueba"] for s in range(8)]
        test_eng.append(np.mean(accum))
    test_eng = np.array(test_eng)
    null_test = np.mean([phenotype(run(update_null, seed=s))["prueba"] for s in range(8)])

    # ── Figura ──
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.4))
    t = np.arange(len(log_null["act"]))
    ax1.plot(t, smooth(log_null["act"]), label="nulo (sin mecanismo)", lw=2, color="#5F5E5A")
    ax1.plot(t, smooth(log_selig["act"]), label="Seligman (mecanismo)", lw=2, color="#534AB7")
    b1, b2 = 200, 400
    ax1.axvspan(b1, b2, color="#D85A30", alpha=0.10)
    ax1.text((b1 + b2) / 2, 1.02, "inducción\n(incontrolable)", ha="center", va="bottom", fontsize=9)
    ax1.text(100, 1.02, "basal", ha="center", va="bottom", fontsize=9)
    ax1.text(500, 1.02, "prueba\n(controlable)", ha="center", va="bottom", fontsize=9)
    ax1.set_xlabel("paso (corriente de eventos)"); ax1.set_ylabel("implicación (conducta)")
    ax1.set_ylim(-0.05, 1.18); ax1.set_title("Emergencia: la indefensión persiste"); ax1.legend(loc="lower left")

    ax2.axhline(null_test, color="#5F5E5A", ls="--", lw=1.5, label="nulo")
    ax2.plot(gs, test_eng, "-o", color="#534AB7", lw=2, label="Seligman")
    ax2.set_xlabel("g  =  globalidad de la atribución (el 'dial')")
    ax2.set_ylabel("implicación en fase 'prueba'")
    ax2.set_title("Perturbación: dosis-respuesta"); ax2.legend()
    for ax in (ax1, ax2):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig("/mnt/user-data/outputs/emergencia_indefension.png", dpi=130, bbox_inches="tight")
    print("\nFigura guardada en emergencia_indefension.png")


if __name__ == "__main__":
    main()
