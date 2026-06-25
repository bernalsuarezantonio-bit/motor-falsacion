"""
Medida del fenotipo · se LEE de la conducta a posteriori.

ÚNICO sitio (junto con los tests) donde puede vivir vocabulario de medida: el
DSM no entró en el agente; aquí solo se puntúa su salida. La medida tiene dos
capas: (1) engagement por fase y las latentes C/R, leídas tal cual; (2) un mapeo
FIJO estado->dimensión clínica, idéntico para todos los mecanismos.
"""
import numpy as np


def dimensiones(C, R, engagement, sesgo=0.0):
    """
    Mapeo FIJO estado->dimensión clínica. Se aplica IDÉNTICO a todos los
    mecanismos: la disociación, si existe, debe emerger del estado al que llega
    cada teoría, NO de un mapeo a medida. Si un mecanismo carga una dimensión que
    no es 'la suya', el solapamiento debe verse (la depresión es comórbida); la
    matriz ON/OFF de T2.6 lo resuelve con umbrales, no escondiéndolo aquí.

    - anhedonia   : pérdida de premio CONTROLANDO POR PASIVIDAD. Es (1−R)·C:
                    decreciente con la tasa de premio R, pero ponderada por el
                    control C retenido. La pasividad baja C y R a la vez, así que
                    una R baja arrastrada por la pasividad NO cuenta como
                    anhedonia (C bajo la apaga); solo cuenta cuando el premio cae
                    con el control intacto (locus de premio = Lewinsohn). Esto
                    evita el confound 'pasividad starva R' que inflaría la
                    anhedonia de cualquier mecanismo severo (p. ej. Seligman).
    - desesperanza: decreciente con la expectativa de control C (control bajo).
    - pasividad   : inercia conductual (1 − engagement).
    - negatividad : magnitud del sesgo de valoración (0 hasta que exista Beck).
    Todas en [0, 1].
    """
    return {
        "anhedonia":    float(np.clip((1.0 - R) * C, 0.0, 1.0)),
        "desesperanza": float(np.clip(1.0 - C, 0.0, 1.0)),
        "pasividad":    float(np.clip(1.0 - engagement, 0.0, 1.0)),
        "negatividad":  float(np.clip(sesgo, 0.0, 1.0)),
    }


def phenotype(log):
    """
    Lee el fenotipo del log de conducta.

    Devuelve la tasa de implicación (engagement) por fase, las latentes C_final y
    R_final (estado al final de 'prueba', media del último tercio para reducir
    ruido) y un dict `dimensiones` con el perfil clínico. C_final/R_final hacen
    visible POR DÓNDE muerde cada teoría (Seligman C baja; Lewinsohn R baja con C
    recuperada); las dimensiones lo traducen a perfil comparable.
    """
    ph = log["phase"]
    out = {p: float(log["act"][ph == p].mean()) for p in ["basal", "inducción", "prueba"]}

    prueba = ph == "prueba"
    n = int(prueba.sum())
    ult = np.where(prueba)[0][n * 2 // 3:]          # último tercio de 'prueba'
    C_final = float(log["C"][ult].mean())
    R_final = float(log["R"][ult].mean())
    # el sesgo de valoración solo existe cuando lo loguea un mecanismo (Beck, T3)
    sesgo = float(log["sesgo"][ult].mean()) if "sesgo" in log else 0.0

    out["C_final"] = C_final
    out["R_final"] = R_final
    out["dimensiones"] = dimensiones(C_final, R_final, out["prueba"], sesgo)
    return out


def smooth(x, w=25):
    """Media móvil para suavizar curvas de conducta (uso en figuras)."""
    return np.convolve(x, np.ones(w) / w, mode="same")
