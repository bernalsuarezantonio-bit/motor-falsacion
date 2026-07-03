"""
Política · de estado interno a conducta, en DOS CANALES SEPARABLES (v2·M1).

v1 tenía un único canal multiplicativo `engagement = σ(C·R)`: acoplaba los dos
loci (control C y premio R) en una sola conducta, de modo que CUALQUIER actividad
en un mundo controlable generaba señal de éxito y recuperaba C. Eso hacía que un
tratamiento de premio (que sube R -> sube actividad -> éxitos) recuperara también
el control de Seligman: la fuga que volvía frágil la doble disociación (48%).

v2 separa la conducta en dos canales, cada uno gobernado por su locus y con su
propia señal de aprendizaje (ver loop.py):
  - INSTRUMENTAL (aproximación / ejercer control): gobernado por la expectativa de
    control C. Los intentos instrumentales son los ÚNICOS que producen señal de
    éxito/controlabilidad -> aprenden C.
  - CONSUMATORIO (búsqueda de premio): gobernado por la tasa de premio esperada R.
    La búsqueda de premio es la ÚNICA que produce premio -> aprende R.
Así las vías de recuperación quedan independientes: devolver control levanta el
canal instrumental sin tocar R; enriquecer premio levanta el canal consumatorio
sin dar señal de control. Nada aquí es puntuable como síntoma: la pasividad EMERGE
de canales con drive bajo, no se estipula.
"""
import numpy as np

# Coste/temperatura compartidos por ambos canales (mismo umbral de activación para
# los dos loci: la asimetría la ponen C y R, no la política).
COST = 0.40
K = 8.0


def p_control(state, d, cost=COST, k=K):
    """
    Canal instrumental: probabilidad de intentar EJERCER control en el dominio `d`.
    Cae del drive de control C[d] menos un coste. Es el canal cuyo actuar genera
    señal de éxito (aprendizaje de C).
    """
    return 1.0 / (1.0 + np.exp(-k * (state["C"][d] - cost)))


def p_reward(state, cost=COST, k=K):
    """
    Canal consumatorio: probabilidad de BUSCAR premio. Cae del drive de premio R
    menos un coste. Es el canal cuyo actuar produce premio (aprendizaje de R), no
    señal de control.
    """
    return 1.0 / (1.0 + np.exp(-k * (state["R"] - cost)))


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
