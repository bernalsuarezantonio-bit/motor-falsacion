"""
Mecanismos · las reglas de actualización del estado. AQUÍ vive cada teoría.

Una teoría = una regla `update_<nombre>(state, d, acted_c, acted_r, success,
reward, **params)` que muta `state` in place y NO devuelve nada. El cuerpo solo
toca variables de proceso (C, R, u, sesgo): el fenotipo debe EMERGER de la
dinámica, no estipularse, y no puede aparecer léxico sintomático en el código
(invariantes 1, 2 y 4).

v2·M1 — CONDUCTA MULTICANAL. La firma tiene DOS conductas separables:
  - `acted_c` = intento instrumental (canal de control); con `success` alimenta el
    aprendizaje de la expectativa de control C.
  - `acted_r` = búsqueda de premio (canal consumatorio); con `reward` alimenta el
    aprendizaje de la tasa de premio R.
Cada mecanismo actualiza su locus por SU canal, de modo que las vías de
recuperación quedan independientes (ver policy.py / loop.py). Cada mecanismo
expone su "dial" como un `param` con default.
"""
import numpy as np

from .policy import valoracion_sesgada


def update_null(state, d, acted_c, acted_r, success, reward, lr=0.08, **_):
    """Agente racional: aprende control (canal instrumental) y premio (canal
    consumatorio), local y simétrico."""
    if acted_c:
        target = 1.0 if success else 0.0
        state["C"][d] += lr * (target - state["C"][d])
    state["R"] += lr * (reward - state["R"])
    np.clip(state["C"], 0.0, 1.0, out=state["C"])
    state["R"] = float(np.clip(state["R"], 0.0, 1.0))


def update_seligman(state, d, acted_c, acted_r, success, reward,
                    g=0.8, lr_neg=0.18, lr_pos=0.03, lr_u=0.06, lr=0.08, **_):
    """
    Indefensión aprendida (atribución interna-ESTABLE-GLOBAL) sobre el canal de
    CONTROL. El fracaso instrumental pese a actuar sube la incontrolabilidad
    percibida `u`, que ABRE la globalidad `g`: el bajón se generaliza a todos los
    dominios. El éxito revisa al alza local y lento (lr_pos = 'estable'). Locus = C;
    el premio (R) se aprende sin sesgo (no es su locus).
    g      = globalidad; lr_neg/lr_pos = aprendizaje de fracaso/éxito; lr_u = 'u'.
    """
    if acted_c:
        state["u"] += lr_u * ((0.0 if success else 1.0) - state["u"])
        target = 1.0 if success else 0.0
        delta = target - state["C"][d]
        if delta < 0:                                   # fracaso
            glob = lr_neg * g * state["u"]              # abierto por la incontrolabilidad
            loc = lr_neg * (1.0 - g) * 0.5              # reacción local siempre presente
            state["C"][:] += glob * delta               # a todos los dominios
            state["C"][d] += loc * delta                # extra en el dominio actuado
        else:                                           # éxito -> local y lento (estable)
            state["C"][d] += lr_pos * delta
    state["R"] += lr * (reward - state["R"])
    np.clip(state["C"], 0.0, 1.0, out=state["C"])
    state["R"] = float(np.clip(state["R"], 0.0, 1.0))


def update_lewinsohn(state, d, acted_c, acted_r, success, reward,
                     slope=0.18, lr=0.08, rinde=0.35, **_):
    """
    Teoría conductual (Lewinsohn): caída del refuerzo positivo contingente a la
    respuesta. Locus = R (canal CONSUMATORIO), no C.
      - Buscar premio aprende R hacia el premio recibido pero con RENDIMIENTO
        DECRECIENTE (`rinde` < 1): la búsqueda normal NO basta para restaurar R;
        hace falta más densidad/magnitud de premio (que abre una brecha grande).
      - Retirarse del premio reduce la EXPOSICIÓN: sin buscarlo, R relaja (a ritmo
        `slope`) hacia el premio AMBIENTAL disponible (bajo por defecto). La
        pasividad de premio arrastra R abajo -> menos `p_reward` -> más retirada:
        espiral autosostenida y persistente. Pero si el entorno se ENRIQUECE
        (premio ambiental alto), R relaja hacia arriba aunque el agente no lo
        busque -> específicamente reversible subiendo la densidad de premio, sin
        devolver control.
    El control (C) se aprende local y simétrico por el canal instrumental.
    Dial = slope (pendiente del bucle de retirada de premio).
    """
    if acted_c:
        target = 1.0 if success else 0.0
        state["C"][d] += lr * (target - state["C"][d])
    if acted_r:
        state["R"] += lr * rinde * (reward - state["R"])   # premio decreciente
    else:
        state["R"] += slope * (reward - state["R"])        # relaja hacia el ambiental
    np.clip(state["C"], 0.0, 1.0, out=state["C"])
    state["R"] = float(np.clip(state["R"], 0.0, 1.0))


def afecto_negativo(state, C0=0.7, R0=0.6):
    """
    Afecto negativo AGREGADO: cuánto están las latentes por debajo de su basal,
    integrando el eje de control (C) y el de premio (R). Es una variable de
    PROCESO derivada del estado (no un síntoma): el "estado negativo" sobre el que
    se cavila, venga el malestar del locus que venga.

    Se toma el MÁXIMO de los dos déficits, no la suma: el afecto negativo es una
    INTENSIDAD acotada fijada por el locus que peor esté, no una cantidad que se
    dispare al acumular ambos loci. Devuelve un escalar en [0, 1].
    """
    d_C = max(0.0, C0 - float(state["C"].mean()))   # déficit de control
    d_R = max(0.0, R0 - float(state["R"]))           # déficit de premio
    return max(d_C, d_R)


def amplificar_rumiacion(state, d, acted_c, acted_r, success, reward, r=0.5, lr=0.08,
                         C0=0.7, R0=0.6, **_):
    """
    Amplificación PURA de la rumiación (sin aprendizaje base). Feedback positivo
    cuya INTENSIDAD escala con el afecto negativo agregado `af_neg` (ver
    `afecto_negativo`): cuanto peor el estado —da igual por qué locus— más fuerte.
      - GATILLO coherente: se dispara con `af_neg > 0`, que integra AMBOS loci (no
        ignora el premio).
      - CONTENIDO autofocalizado: lo que la cavilación deprime es la expectativa de
        CONTROL (valoración del self / la propia eficacia — Nolen-Hoeksema: se rumia
        sobre el self y las causas del malestar, no sobre el placer perdido). Por
        eso el empuje cae sobre C aunque el disparo venga de un déficit de R; los
        canales de premio (R) NO se tocan -> se preserva la especificidad locus.
      - Se cavila EN LUGAR de actuar: se dispara cuando el agente NO actúa en NINGÚN
        canal (retirada plena). Da más rumiación cuanto más inhibido está el agente
        y se autolimita (al recuperarse y actuar, no cavila) -> amplificador, no
        iniciador.
      - En QUIMERA con un iniciador que BLOQUEA la recuperación (Seligman: revisa
        lento al alza; Beck: descuenta lo positivo), el empuje no encuentra
        contrapeso y COMPONE -> superaditivo sobre el locus de control de la pareja.
    No hace aprendizaje de fondo: eso lo pone el mecanismo base. r = intensidad.
    """
    af_neg = afecto_negativo(state, C0=C0, R0=R0)
    if (not acted_c) and (not acted_r) and af_neg > 0.0:
        # cavila al retirarse de todo. EROSIÓN MULTIPLICATIVA del eje de control en
        # un dominio (globaliza al muestrear dominios distintos por paso): descuenta
        # una fracción de la expectativa de control que aún se percibe, escalada por
        # el afecto negativo. Es autolimitada —el descuento se desvanece cuando C→0,
        # así que sola no colapsa (amplificador, no iniciador)— pero compone cuando
        # un iniciador mantiene alto el déficit (superaditividad específica).
        state["C"][d] *= (1.0 - lr * r * af_neg)
        np.clip(state["C"], 0.0, 1.0, out=state["C"])


def update_rumiacion(state, d, acted_c, acted_r, success, reward, r=0.5, lr=0.08,
                     C0=0.7, R0=0.6, **_):
    """
    Rumiación: AMPLIFICADOR, no iniciador. Bucle autofocalizado que se ceba con lo
    negativo ('dwelling on the negative'). En aislamiento = aprendizaje base (nulo)
    MÁS la amplificación pura:
      - Afecto negativo agregado sobre ambos loci (ver `afecto_negativo`); condición
        de PROCESO, no un síntoma.
      - Con afecto negativo y retirada plena, deprime la expectativa de control
        proporcional a af_neg (contenido autofocalizado); el control más bajo
        deprime el canal instrumental -> consume presupuesto de acción.
      - Sin afecto negativo no se gatilla: idéntico al nulo (fenotipo parcial;
        inerte en un mundo sano).
    Campo medio (sin sorteo): r escala la intensidad esperada del bucle. En quimera
    'X+rumiacion', X pone el aprendizaje base y rumiación aporta SOLO
    `amplificar_rumiacion` (ver loop._resolve). Dial = r.
    """
    update_null(state, d, acted_c, acted_r, success, reward, lr=lr)
    amplificar_rumiacion(state, d, acted_c, acted_r, success, reward, r=r, lr=lr, C0=C0, R0=R0)
    state["R"] = float(np.clip(state["R"], 0.0, 1.0))


def update_beck(state, d, acted_c, acted_r, success, reward,
                beta=0.7, lr=0.08, lr_sesgo=0.05, **_):
    """
    Beck: esquema latente. DUERME hasta que un estresor congruente lo activa
    (`state['estresor_presente']`); una vez despierto, persiste. Activo, sesga la
    VALORACIÓN de los resultados de control del canal instrumental (vía
    `policy.valoracion_sesgada`): descuenta lo positivo y aprende ASIMÉTRICO (lo
    negativo pesa más, escalado por el sesgo). El éxito objetivo no actualiza al
    alza como debería -> el control percibido se queda bajo aunque el mundo vuelva
    a responder (resistencia a la desconfirmación).
      - El sesgo SOLO golpea la valoración de control (C), NO el premio (R): R
        aprende del premio real. Por eso Beck no es pérdida de premio.
      - El esquema se ceba con la evidencia congruente (fracasos) y NO se desactiva
        con los éxitos -> el sesgo persiste.
    Con beta=0 (o esquema dormido) la regla es SIMÉTRICA y sin descuento: como la
    nula. El sesgo EMERGE de la dinámica. Dial = beta (fuerza del sesgo).
    """
    if state.get("estresor_presente", False):
        state["esquema_activo"] = 1.0
    activo = state.get("esquema_activo", 0.0) >= 1.0

    if acted_c:
        bruto = 1.0 if success else 0.0
        if activo:
            val = valoracion_sesgada(bruto, state["sesgo"], beta)
            delta = val - state["C"][d]
            peso = beta * state["sesgo"]
            lrate = lr * (1.0 + peso) if delta < 0 else lr * (1.0 - peso)
            state["C"][d] += lrate * delta
            if not success:                            # evidencia congruente refuerza el esquema
                state["sesgo"] += lr_sesgo * (beta - state["sesgo"])
        else:
            state["C"][d] += lr * (bruto - state["C"][d])
    state["R"] += lr * (reward - state["R"])           # el premio se aprende sin sesgo
    np.clip(state["C"], 0.0, 1.0, out=state["C"])
    state["R"] = float(np.clip(state["R"], 0.0, 1.0))
    state["sesgo"] = float(np.clip(state["sesgo"], 0.0, 1.0))


# Registro de teorías. Cada nueva tarea del backlog añade su entrada aquí.
MECHANISMS = {
    "null":      update_null,
    "seligman":  update_seligman,
    "lewinsohn": update_lewinsohn,
    "rumiacion": update_rumiacion,
    "beck":      update_beck,
}

# Versión SOLO-amplificación de los moduladores: en una quimera 'X+modulador' el
# iniciador X aporta el aprendizaje base y el modulador SOLO su término extra.
AMPLIFICADORES = {
    "rumiacion": amplificar_rumiacion,
}
