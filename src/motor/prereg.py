"""
Preregistro de la matriz discriminante ON/OFF · salida PRIMARIA del estudio.

La hipótesis fuerte no es "emerge depresión" sino "cada teoría enciende un patrón
DISTINTO de dimensiones, y NIEGA otras". Aquí se fija ESE patrón ANTES de mirar
los resultados (preregistro), y `comparar_matriz()` contrasta la matriz realizada
contra él. Como es capa de medida, el vocabulario clínico está permitido.

Principio anti-sobreajuste: por cada mecanismo solo se preregistran las celdas a
las que la teoría SE COMPROMETE (ON = debe aparecer; OFF = debe estar ausente).
Las celdas no listadas quedan LIBRES: el solapamiento comórbido (p. ej. la
anhedonia secundaria de Seligman) se deja ver, no se castiga. Lo que discrimina
es lo que cada teoría afirma y lo que niega, con margen.
"""
import numpy as np

from . import loop, measure

# Banda muerta de decisión POR DIMENSIÓN (off_max, on_min): cada dimensión tiene
# su escala natural (la anhedonia controlada por pasividad vive en un rango más
# estrecho que desesperanza). ON si media >= on_min; OFF si <= off_max; una celda
# PREREGISTRADA dentro de la banda es ambigua y cuenta como fallo.
THRESHOLDS = {
    "anhedonia":    (0.24, 0.28),
    "desesperanza": (0.45, 0.55),
    "pasividad":    (0.35, 0.45),
    "negatividad":  (0.25, 0.45),
}
N_SEEDS = 6

DIMENSIONES = ("anhedonia", "desesperanza", "pasividad", "negatividad")

# Predicción TEÓRICA por mecanismo (preregistrada). Solo celdas comprometidas.
#   - null:      sin fenotipo -> todo OFF (claim fuerte de falso positivo).
#   - seligman:  golpea el control -> desesperanza ON; sin sesgo -> negatividad OFF.
#   - lewinsohn: golpea el premio -> anhedonia ON; control intacto -> desesperanza
#                OFF (DISCRIMINADOR clave frente a Seligman); negatividad OFF.
#   - rumiacion: amplificador, no iniciador. En AISLAMIENTO no se compromete a
#                ninguna celda (libre): su perfil solo aislado es débil y rozaría
#                la banda muerta, y afirmarlo "todo OFF" sería declararlo ≡ null
#                como preregistro cuando solo es una observación. Su compromiso
#                real es en quimera (T4): debe AMPLIFICAR el locus de su pareja.
#   - beck:      negatividad ON (sello único) + anhedonia OFF (con la anhedonia
#                controlada por pasividad, el premio no es su locus). desesperanza
#                LIBRE a propósito: la tríada de Beck incluye visión negativa del
#                futuro = desesperanza de pleno derecho; la COMPARTE con Seligman
#                (matriz: 0.77 vs 0.73, ambas ON pero no preregistradas aquí). Lo
#                que separa a Beck de Seligman NO es la firma sintomática sino el
#                tratamiento (T-trat): resetear el sesgo levanta a Beck, no a
#                Seligman; devolver control levanta a Seligman, no a Beck.
# NB sobre anhedonia: tras refinarla a (1−R)·C (controla por pasividad), la R baja
# secundaria de Seligman/Beck ya NO cuenta como anhedonia (su C bajo la apaga);
# solo Lewinsohn, que daña R con C intacta, queda ON. Por eso Seligman puede
# preregistrar anhedonia OFF sin amaño: es el locus de premio el que está ausente,
# no el premio realizado.
EXPECTED_ONOFF = {
    "null":      {"anhedonia": "off", "desesperanza": "off",
                  "pasividad": "off", "negatividad": "off"},
    "seligman":  {"desesperanza": "on", "anhedonia": "off", "negatividad": "off"},
    "lewinsohn": {"anhedonia": "on", "desesperanza": "off", "negatividad": "off"},
    "rumiacion": {},  # libre en aislamiento; su compromiso se prerregistra en T4
    "beck":      {"negatividad": "on", "anhedonia": "off"},
}

# kwargs de corrida por mecanismo (Beck necesita el estresor congruente).
RUN_KWARGS = {"beck": {"estresor": True}}


def _semillas(seeds, n_seeds):
    """Resuelve el conjunto de semillas: explícito `seeds`, o range(n_seeds)."""
    return list(seeds) if seeds is not None else list(range(n_seeds))


def matriz_realizada(n_seeds=N_SEEDS, seeds=None):
    """
    Media de cada dimensión por mecanismo. Por defecto sobre las semillas de
    CALIBRACIÓN range(n_seeds); para el confirmatorio se pasa `seeds` (el conjunto
    reservado, p. ej. range(100, 200)).
    """
    ss = _semillas(seeds, n_seeds)
    M = {}
    for mech in EXPECTED_ONOFF:
        kw = RUN_KWARGS.get(mech, {})
        accs = [measure.phenotype(loop.run(mech, seed=s, **kw)) for s in ss]
        M[mech] = {d: float(np.mean([a["dimensiones"][d] for a in accs])) for d in DIMENSIONES}
    return M


def clasifica(dim, valor):
    """ON / OFF / ambigua según la banda muerta de la dimensión `dim`."""
    off_max, on_min = THRESHOLDS[dim]
    if valor >= on_min:
        return "on"
    if valor <= off_max:
        return "off"
    return "ambigua"


def comparar_matriz(n_seeds=N_SEEDS, seeds=None):
    """
    Contrasta la matriz realizada con la preregistrada.
    Devuelve (ok, detalle): ok=True si TODAS las celdas preregistradas coinciden
    con su clasificación realizada; detalle lista las discrepancias.
    `seeds` permite el conjunto reservado del confirmatorio.
    """
    M = matriz_realizada(n_seeds, seeds=seeds)
    fallos = []
    for mech, fila in EXPECTED_ONOFF.items():
        for dim, esperado in fila.items():
            obtenido = clasifica(dim, M[mech][dim])
            if obtenido != esperado:
                fallos.append(
                    f"{mech}.{dim}: preregistrado={esperado}, realizado={obtenido} "
                    f"(valor={M[mech][dim]:.2f})"
                )
    return (len(fallos) == 0, fallos)
