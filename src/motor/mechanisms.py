"""
Mecanismos · las reglas de actualización del estado. AQUÍ vive cada teoría.

Una teoría = una regla `update_<nombre>(state, d, acted, success, reward, **params)`
que muta `state` in place y NO devuelve nada. El cuerpo solo toca variables de
proceso (C, R, u): el fenotipo debe EMERGER de la dinámica, no estipularse, y no
puede aparecer léxico sintomático en el código (invariantes 1, 2 y 4).

Cada mecanismo expone su "dial" como un `param` con default.
"""
import numpy as np

from .policy import valoracion_sesgada


def update_null(state, d, acted, success, reward, lr=0.08, **_):
    """Agente racional: aprende la controlabilidad real, local y simétrico."""
    if acted:
        target = 1.0 if success else 0.0
        state["C"][d] += lr * (target - state["C"][d])
    state["R"] += lr * (reward - state["R"])
    np.clip(state["C"], 0.0, 1.0, out=state["C"])
    state["R"] = float(np.clip(state["R"], 0.0, 1.0))


def update_seligman(state, d, acted, success, reward,
                    g=0.8, lr_neg=0.18, lr_pos=0.03, lr_u=0.06, lr=0.08, **_):
    """
    Indefensión aprendida (atribución interna-ESTABLE-GLOBAL).
    g       = globalidad: cuánto se generaliza el fracaso a TODOS los dominios.
    lr_neg  = aprendizaje del fracaso.
    lr_pos  = aprendizaje del éxito (lento => 'estable': revisa despacio al alza).
    'u'     = incontrolabilidad percibida; modula la GLOBALIDAD. En un mundo
              controlable (fracasos aislados) u≈0 y el fracaso NO se generaliza;
              cuando el actuar deja de funcionar, u sube y el bajón se vuelve global.
    Nada aquí menciona afecto ni etiqueta: es solo cómo se actualiza la
    expectativa de control ante la evidencia.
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
    state["R"] = float(np.clip(state["R"], 0.0, 1.0))


def update_lewinsohn(state, d, acted, success, reward, slope=0.18, lr=0.08, rinde=0.35, **_):
    """
    Teoría conductual (Lewinsohn): el cuadro como caída del refuerzo positivo
    contingente a la respuesta. El locus es R (tasa de premio), no C.
      - Implicarse aprende R hacia el premio recibido, pero con RENDIMIENTO
        DECRECIENTE (`rinde` < 1): las acciones rinden cada vez menos premio, así
        que la actividad normal NO basta para restaurar R; hace falta más densidad
        o magnitud de premio (un premio grande abre una brecha grande que sí mueve
        R pese al rendimiento bajo). Esto hace la trampa de R persistente y, a la
        vez, específicamente reversible por enriquecimiento de premio (T-trat).
      - Retirarse reduce la EXPOSICIÓN a premio: sin actuar, R relaja (a ritmo
        `slope`) hacia el premio AMBIENTAL disponible (bajo por defecto, 0.1). Así
        la pasividad arrastra R hacia abajo -> menos `p_act` -> más retirada:
        espiral autosostenida que persiste. Pero si el entorno se ENRIQUECE
        (premio ambiental alto), R relaja hacia arriba aunque el agente siga
        pasivo: por eso el déficit es específicamente reversible subiendo la
        densidad/magnitud de premio (T-trat), no devolviendo control.
    C se aprende local y simétrico (no es el locus de esta teoría).
    Dial = slope (pendiente del bucle de retirada).
    """
    if acted:
        target = 1.0 if success else 0.0
        state["C"][d] += lr * (target - state["C"][d])
        state["R"] += lr * rinde * (reward - state["R"])   # premio decreciente
    else:
        state["R"] += slope * (reward - state["R"])  # relaja hacia el premio ambiental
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
    dispare al acumular ambos loci. Así la magnitud queda en la misma escala que
    la de v1 (un solo déficit) —extensión mínima y conservadora— pero ahora
    sensible también a R. Devuelve un escalar en [0, 1].
    """
    d_C = max(0.0, C0 - float(state["C"].mean()))   # déficit de control
    d_R = max(0.0, R0 - float(state["R"]))           # déficit de premio
    return max(d_C, d_R)


def amplificar_rumiacion(state, d, acted, success, reward, r=0.5, lr=0.08,
                         C0=0.7, R0=0.6, **_):
    """
    Amplificación PURA de la rumiación (sin aprendizaje base). Reamplifica el
    ESTADO negativo: es un feedback positivo cuya INTENSIDAD escala con el afecto
    negativo agregado `af_neg` (déficit de C + déficit de R). Cuanto peor el
    estado —da igual por qué locus— más fuerte el bucle.
      - GATILLO coherente en su eje: se dispara con `af_neg > 0`, que integra AMBOS
        loci. Así deja de ignorar el premio (bug de v1: gatillaba solo por déficit
        de C) y queda alineado con el docstring y con el constructo.
      - CONTENIDO autofocalizado: lo que la cavilación deprime es la expectativa
        de CONTROL (valoración del self / la propia eficacia — Nolen-Hoeksema: se
        rumia sobre el self y las causas del malestar, no sobre el placer perdido).
        Por eso el empuje cae sobre C aunque el disparo venga de un déficit de R;
        el locus de premio (R) NO se toca -> se preserva la especificidad
        locus-específica de la quimera (rumiación no infla la anhedonia ajena).
      - Se cavila EN LUGAR de actuar: el bucle se dispara cuando el agente se
        RETIRA (`not acted`), no cuando actúa. En v1 el gate estaba INVERTIDO
        (`if acted`), que apagaba la rumiación justo en el agente inhibido
        —Seligman avanzado— cuando teóricamente debería estar MÁS activa. Corregir
        el signo (a) da más rumiación cuanto más inhibido está el agente, y
        (b) la autolimita: cuando el agente actúa y se recupera, NO cavila, así
        que sola no colapsa (amplificador, no iniciador). Es cavilar vs. actuar
        (Nolen-Hoeksema: rumiación frente a afrontamiento activo).
      - SOLA, el aprendizaje base (recuperación normal en mundo controlable)
        contrarresta este empuje y, al bajar af_neg, el bucle se autolimita ->
        efecto parcial, inerte sin déficit.
      - En QUIMERA con un iniciador que BLOQUEA la recuperación (Seligman: revisa
        lento al alza; Beck: descuenta lo positivo), el empuje no encuentra
        contrapeso y COMPONE -> el déficit de la pareja se amplifica por encima de
        la suma (superaditivo), sobre el locus de control de la pareja.
    No hace aprendizaje de fondo: eso lo pone el mecanismo base. r = intensidad.

    NOTA DE TRANSPARENCIA (preregistro / v2·M4): dos correcciones respecto de v1
    (tag v1.0-formal-frozen), NO ajustes a conveniencia:
      (1) el gatillo pasa de `deficit de C` a `af_neg` (C y R): fidelidad al
          docstring y al constructo (la rumiación responde al afecto negativo,
          no solo al de control);
      (2) el gate `if acted` estaba conceptualmente INVERTIDO; se corrige a
          `if not acted` (cavilar es en lugar de actuar, no mientras se actúa).
    El eje de amplificación sigue siendo C —el contenido autofocalizado de la
    cavilación— por fidelidad a Nolen-Hoeksema y para no romper la especificidad
    locus. El dial r=0.5 NO se toca (es de calibración; se barre en M3).
    """
    af_neg = afecto_negativo(state, C0=C0, R0=R0)
    if (not acted) and af_neg > 0.0:
        # se cavila al retirarse (en lugar de actuar). Empuje sobre el eje de
        # control, en un dominio (globaliza al muestrear dominios distintos por
        # paso). Proporcional al afecto negativo: si la base recupera (af_neg baja)
        # el empuje se apaga; si el iniciador bloquea la recuperación, gana ->
        # superaditividad específica.
        state["C"][d] -= lr * r * af_neg
        np.clip(state["C"], 0.0, 1.0, out=state["C"])


def update_rumiacion(state, d, acted, success, reward, r=0.5, lr=0.08,
                     C0=0.7, R0=0.6, **_):
    """
    Rumiación: AMPLIFICADOR, no iniciador. Modela el bucle autofocalizado que se
    ceba con lo negativo ('dwelling on the negative'). En aislamiento es
    aprendizaje base (nulo) MÁS la amplificación pura:
      - Afecto negativo = las latentes por debajo de su basal, AGREGADO sobre
        ambos loci (`af_neg = déficit_C + déficit_R`; ver `afecto_negativo`). Es
        condición de PROCESO, no un síntoma.
      - Con afecto negativo, deprime la expectativa de control proporcional a
        af_neg (contenido autofocalizado; ver `amplificar_rumiacion`): el déficit
        de control baja más y tarda más en revertir; el control más bajo deprime
        p_act, que es como consume presupuesto de acción. NO depende de `acted`.
      - Sin afecto negativo no se gatilla: idéntico al nulo. Por eso solo no
        genera el cuadro completo (fenotipo parcial) y en un mundo sano es inerte.
    Campo medio (sin sorteo): r escala la intensidad esperada del bucle.
    En quimera 'X+rumiacion', el iniciador X pone el aprendizaje base y rumiación
    aporta SOLO `amplificar_rumiacion` (ver loop._resolve), de modo que amplifica
    el locus de X sin duplicar el aprendizaje. Dial = r (intensidad del bucle).
    """
    update_null(state, d, acted, success, reward, lr=lr)
    amplificar_rumiacion(state, d, acted, success, reward, r=r, lr=lr, C0=C0, R0=R0)
    state["R"] = float(np.clip(state["R"], 0.0, 1.0))


def update_beck(state, d, acted, success, reward,
                beta=0.7, lr=0.08, lr_sesgo=0.05, **_):
    """
    Beck: esquema latente. DUERME hasta que un estresor congruente lo activa
    (`state['estresor_presente']`); una vez despierto, persiste. Activo, sesga la
    VALORACIÓN de los resultados de control (vía `policy.valoracion_sesgada`):
    descuenta lo positivo y aprende ASIMÉTRICO (lo negativo pesa más, escalado por
    el sesgo). El éxito objetivo no actualiza al alza como debería -> el control
    percibido se queda bajo aunque el mundo vuelva a responder (resistencia a la
    desconfirmación).
      - El sesgo SOLO golpea la valoración de control (C), NO el premio (R): R
        aprende del premio real. Por eso Beck no es pérdida de premio.
      - El esquema se ceba con la evidencia congruente (fracasos) y NO se
        desactiva con los éxitos -> el sesgo persiste.
    Con beta=0 (o esquema dormido) la regla es SIMÉTRICA y sin descuento: se
    comporta como la nula y no hay fenotipo. El sesgo EMERGE de la dinámica.
    Dial = beta (fuerza del sesgo).
    """
    if state.get("estresor_presente", False):
        state["esquema_activo"] = 1.0          # el estresor congruente lo despierta
    activo = state.get("esquema_activo", 0.0) >= 1.0

    if acted:
        bruto = 1.0 if success else 0.0
        if activo:
            val = valoracion_sesgada(bruto, state["sesgo"], beta)
            delta = val - state["C"][d]
            # asimetría ESCALADA por el sesgo activo (beta=0 -> simétrico = nulo):
            # lo negativo pesa más y lo positivo cuenta menos.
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
# iniciador X aporta el aprendizaje base y el modulador SOLO su término extra,
# para amplificar a X en vez de duplicar el aprendizaje. (loop._resolve lo usa.)
AMPLIFICADORES = {
    "rumiacion": amplificar_rumiacion,
}
