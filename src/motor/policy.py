"""
Política · de estado interno a conducta (implicarse vs. retirarse).

La conducta cae de una función del estado de proceso: el valor esperado de
actuar es el control esperado por la tasa de premio, menos un coste. No hay
nada puntuable como síntoma aquí; la pasividad EMERGE de un control esperado
bajo, no se estipula.
"""
import numpy as np


def p_act(state, d, cost=0.15, k=8.0):
    """Probabilidad de implicarse en el dominio `d` dado el estado actual."""
    # valor esperado de actuar = control esperado * premio esperado − coste
    ev = state["C"][d] * state["R"] - cost
    return 1.0 / (1.0 + np.exp(-k * ev))


def valoracion_sesgada(bruto, sesgo, beta):
    """
    Valoración (interpretación) de un resultado de control bajo un sesgo activo.

    Es PROCESO, no síntoma: con el esquema dormido (sesgo=0) la valoración es el
    resultado bruto; con el esquema activo, lo positivo se DESCUENTA según el
    sesgo (los buenos resultados se interpretan a la baja), mientras lo negativo
    se mantiene. Por eso un éxito objetivo no actualiza al alza la expectativa de
    control como debería: ahí está la 'resistencia a la desconfirmación' del
    esquema, sin nombrar ningún síntoma. Devuelve un valor en [0, 1].
    """
    return bruto * (1.0 - beta * sesgo)
