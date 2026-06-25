"""
Estado interno del agente · variables continuas AGUAS ARRIBA (no son síntomas).

Aquí solo viven variables de PROCESO: expectativa de control por dominio,
tasa de premio esperada e incontrolabilidad percibida. Ninguna es puntuable
como síntoma (ver invariante 2 en CLAUDE.md).
"""
import numpy as np

N_DOMAINS = 3  # el agente vive en varios "dominios" de vida (trabajo, social, self)


def init_state():
    """Devuelve el estado latente inicial. Sin síntomas: solo proceso."""
    return {
        "C": np.full(N_DOMAINS, 0.7),  # expectativa de control, por dominio
        "R": 0.6,                       # tasa de premio esperada
        "u": 0.0,                       # incontrolabilidad percibida (fracaso pese a actuar)
        "sesgo": 0.0,                   # sesgo de valoración (esquema latente; 0 = dormido)
        "esquema_activo": 0.0,          # ¿el esquema se ha despertado? (lo activa el estresor)
    }
