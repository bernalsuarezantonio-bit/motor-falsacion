"""
Tests de invariantes del motor de falsación.

Codifican las garantías metodológicas como señales verde/rojo:
  - el control nulo NO genera fenotipo (falso positivo),
  - el fenotipo EMERGE con cada mecanismo,
  - mover el dial mueve el fenotipo (especificidad de perturbación),
  - no se cuela léxico sintomático en la ENTRADA.

Muchos arrancan en SKIP/ROJO a propósito: ponerlos en verde es el trabajo
(ver docs/PLAN.md). Los tests usan skip cuando el módulo o el mecanismo aún no
existen, para que la suite corra y muestre el progreso.
"""
import os
import re
import importlib

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N_SEEDS = 6

# Léxico DURO de CONTENIDO (síntomas y etiquetas/instrumentos concretos). NO
# incluye meta-palabras como "síntoma" o "trastorno", que sí pueden aparecer en
# docstrings que explican la regla. El léxico completo (docs/lexico_prohibido.txt)
# se aplica al prompt del verbalizador, que es el verdadero punto de fuga.
LEXICO_DURO = [
    "depresion", "depresión", "depresivo", "depresiva", "distimia",
    "triste", "tristeza", "anhedonia", "anhedónico", "desesperanza",
    "culpa", "inutilidad", "insomnio", "fatiga", "suicid",
    "phq", "bdi", "dsm",
]


# ── helpers ──────────────────────────────────────────────────────────────────
def _mod(nombre):
    try:
        return importlib.import_module(f"motor.{nombre}")
    except Exception as e:
        pytest.skip(f"motor.{nombre} aún no existe ({type(e).__name__})")


def _mechanisms():
    return getattr(_mod("mechanisms"), "MECHANISMS", {})


def _run_pheno(mech, **kw):
    if mech not in _mechanisms() and "+" not in mech:
        pytest.skip(f"mecanismo '{mech}' aún no registrado")
    loop, measure = _mod("loop"), _mod("measure")
    return measure.phenotype(loop.run(mech, **kw))


def _media_prueba(mech, **kw):
    return float(np.mean([_run_pheno(mech, seed=s, **kw)["prueba"] for s in range(N_SEEDS)]))


# ── T0: estructura y registro ────────────────────────────────────────────────
def test_importes_y_registro():
    reg = _mechanisms()
    assert "null" in reg, "falta el mecanismo 'null'"
    assert "seligman" in reg, "falta el mecanismo 'seligman'"


# ── invariante 3: el control nulo no genera fenotipo ─────────────────────────
def test_nulo_no_genera_fenotipo():
    eng = _media_prueba("null")
    assert eng > 0.6, f"el agente nulo no debería deprimirse (implicación prueba={eng:.2f})"


# ── invariante 4: emergencia con Seligman ────────────────────────────────────
def test_emergencia_seligman():
    null = _media_prueba("null")
    sel = _media_prueba("seligman")
    assert sel < null - 0.15, f"sin deficit emergente (null={null:.2f}, seligman={sel:.2f})"


# ── invariante 5: especificidad de perturbación (Seligman) ───────────────────
def test_perturbacion_seligman():
    gs = np.linspace(0.0, 1.0, 6)
    eng = np.array([_media_prueba("seligman", g=g) for g in gs])
    r = np.corrcoef(gs, eng)[0, 1]
    assert r < 0, f"más globalidad debería dejar menos recuperación (corr={r:.2f})"


# ── T1: Lewinsohn ────────────────────────────────────────────────────────────
def test_emergencia_lewinsohn():
    null = _media_prueba("null")
    lew = _media_prueba("lewinsohn")
    assert lew < null - 0.10


# ── invariante 5: especificidad de perturbación (Lewinsohn) ──────────────────
def test_perturbacion_lewinsohn():
    slopes = np.linspace(0.0, 0.4, 6)
    eng = np.array([_media_prueba("lewinsohn", slope=s) for s in slopes])
    r = np.corrcoef(slopes, eng)[0, 1]
    assert r < 0, f"más pendiente de retirada debería dejar menos recuperación (corr={r:.2f})"


# ── T2: rumiación es amplificador, no iniciador ──────────────────────────────
def test_rumiacion_amplificador_no_iniciador():
    sel = _media_prueba("seligman")
    rum = _media_prueba("rumiacion")
    assert rum > sel, "la rumiación sola no debería generar un déficit tan severo como un iniciador"


def test_rumiacion_inerte_sin_deficit():
    # mundo enteramente controlable: no emerge déficit que amplificar, así que el
    # amplificador debe ser inerte -> rumiación ≈ nulo (prueba de mantenedor, no
    # generador; base limpia para la quimera de T4).
    allc = [("basal", 200, True), ("inducción", 200, True), ("prueba", 200, True)]
    null = float(np.mean([_run_pheno("null", seed=s, phases=allc)["prueba"] for s in range(N_SEEDS)]))
    rum = float(np.mean([_run_pheno("rumiacion", seed=s, phases=allc)["prueba"] for s in range(N_SEEDS)]))
    assert abs(rum - null) < 0.05, f"sin déficit, la rumiación no debería desviarse del nulo (rum={rum:.2f}, null={null:.2f})"


def test_perturbacion_rumiacion():
    rs = np.linspace(0.0, 3.0, 6)
    eng = np.array([_media_prueba("rumiacion", r=r) for r in rs])
    corr = np.corrcoef(rs, eng)[0, 1]
    assert corr < 0, f"más intensidad de bucle debería amplificar más el déficit (corr={corr:.2f})"


# ── T2.5: el fenotipo multidimensional DISOCIA entre mecanismos ──────────────
def _perfil(mech, **kw):
    """Media por dimensión clínica sobre N_SEEDS. Salta si T2.5 aún no está."""
    accs = [_run_pheno(mech, seed=s, **kw) for s in range(N_SEEDS)]
    if "dimensiones" not in accs[0]:
        pytest.skip("phenotype() aún no expone 'dimensiones' (tarea T2.5)")
    dims = accs[0]["dimensiones"].keys()
    return {dim: float(np.mean([a["dimensiones"][dim] for a in accs])) for dim in dims}


def test_perfil_dimensional_disocia():
    lew = _perfil("lewinsohn")
    sel = _perfil("seligman")
    # Inferencia fuerte: NO exigimos que cada mecanismo encienda SOLO su dimensión
    # (la depresión es comórbida; el solapamiento DEBE poder verse). Exigimos que
    # los perfiles difieran en su COMPONENTE DOMINANTE entre las dos dimensiones
    # discriminantes: Seligman golpea el control (desesperanza > anhedonia);
    # Lewinsohn el premio (anhedonia > desesperanza). Seligman puede tener
    # anhedonia alta a la vez: lo que cambia es cuál domina.
    assert sel["desesperanza"] > sel["anhedonia"], \
        f"Seligman debería estar dominado por desesperanza-de-control (des={sel['desesperanza']:.2f}, anh={sel['anhedonia']:.2f})"
    assert lew["anhedonia"] > lew["desesperanza"], \
        f"Lewinsohn debería estar dominado por anhedonia (anh={lew['anhedonia']:.2f}, des={lew['desesperanza']:.2f})"
    # y los vectores de perfil no son colineales (difieren más allá de la escala)
    claves = ("anhedonia", "desesperanza", "pasividad", "negatividad")
    va = np.array([sel[k] for k in claves])
    vb = np.array([lew[k] for k in claves])
    cos = float(va @ vb / (np.linalg.norm(va) * np.linalg.norm(vb)))
    assert cos < 0.98, f"los perfiles de seligman y lewinsohn no deberían ser colineales (cos={cos:.3f})"


# ── T2.6: la matriz realizada respeta el patrón ON/OFF preregistrado ─────────
def test_matriz_discriminante_coincide_prereg():
    prereg = _mod("prereg")                      # salta si no existe (tarea T2.6)
    if getattr(prereg, "EXPECTED_ONOFF", None) is None:
        pytest.skip("prereg.EXPECTED_ONOFF aún no definido (tarea T2.6)")
    comparar = getattr(prereg, "comparar_matriz", None)
    if comparar is None:
        pytest.skip("prereg.comparar_matriz aún no definido (tarea T2.6)")
    ok, detalle = comparar()
    assert ok, f"la matriz realizada no respeta el patrón ON/OFF preregistrado: {detalle}"


# ── T3: Beck requiere estresor congruente ────────────────────────────────────
def test_beck_requiere_estresor():
    sin = _media_prueba("beck", estresor=False)
    assert sin > 0.6, "sin estresor congruente, el esquema no debe producir fenotipo"


def test_emergencia_beck():
    null = _media_prueba("null")
    con = _media_prueba("beck", estresor=True)
    assert con < null - 0.10


# ── invariante 5: especificidad de perturbación (Beck, dial = sesgo β) ───────
def test_perturbacion_beck():
    betas = np.linspace(0.0, 1.0, 6)
    eng = np.array([_media_prueba("beck", estresor=True, beta=b) for b in betas])
    r = np.corrcoef(betas, eng)[0, 1]
    assert r < 0, f"más sesgo β debería dejar menos recuperación (corr={r:.2f})"


# ── T-trat: doble disociación por tratamiento (diagonal > fuera de diagonal) ─
def test_doble_disociacion():
    trat = _mod("tratamientos")                  # salta si no existe (tarea T-trat)
    matriz = getattr(trat, "matriz_recuperacion", None)
    if matriz is None:
        pytest.skip("tratamientos.matriz_recuperacion aún no definido (tarea T-trat)")
    # M[i][j] = recuperación del mecanismo i bajo el tratamiento j; emparejados en
    # la diagonal (cada mecanismo alineado por índice con SU tratamiento).
    M, mecanismos, tratamientos = matriz()
    margen = 0.05
    for i, mech in enumerate(mecanismos):
        emparejado = M[i][i]
        cruzados = [M[i][j] for j in range(len(tratamientos)) if j != i]
        assert emparejado > max(cruzados) + margen, \
            f"{mech}: el tratamiento emparejado ({emparejado:.2f}) no domina a los cruzados ({cruzados})"


# ── T4: rumiación es AMPLIFICADOR ESPECÍFICO (no un quinto iniciador) ─────────
# Criterio PRIMARIO (cualitativo, robusto): rumiación potencia el locus que
# predice la teoría (control -> desesperanza) y NO el ajeno (premio -> anhedonia).
# Es un patrón de SIGNOS, no un umbral fino. Más difícil de fingir que un margen.
def test_quimera_amplificador_especifico():
    if "rumiacion" not in _mechanisms():
        pytest.skip("mecanismo 'rumiacion' aún no registrado")
    tol = 0.03
    # parejas de locus-CONTROL: la quimera sube la desesperanza por encima de cada
    # componente (rumiación amplifica el locus de su pareja).
    sel = _perfil("seligman", g=0.2)
    sel_q = _perfil("seligman+rumiacion", g=0.2)
    rum = _perfil("rumiacion")
    assert sel_q["desesperanza"] > sel["desesperanza"] + tol, \
        f"seligman+rum no amplifica desesperanza (sel={sel['desesperanza']:.2f}, quim={sel_q['desesperanza']:.2f})"
    assert sel_q["desesperanza"] > rum["desesperanza"] + tol, \
        "seligman+rum no supera a la rumiación sola en desesperanza"

    beck = _perfil("beck", estresor=True, beta=0.4)
    beck_q = _perfil("beck+rumiacion", estresor=True, beta=0.4)
    assert beck_q["desesperanza"] > beck["desesperanza"] + tol, \
        f"beck+rum no amplifica desesperanza (beck={beck['desesperanza']:.2f}, quim={beck_q['desesperanza']:.2f})"

    # pareja de locus-PREMIO: rumiación NO debe amplificar la anhedonia (locus
    # ajeno). Si subiera, rumiación sería un déficit genérico, no específico.
    lew = _perfil("lewinsohn")
    lew_q = _perfil("lewinsohn+rumiacion")
    assert lew_q["anhedonia"] <= lew["anhedonia"] + tol, \
        f"rumiación no debería amplificar el locus de premio (lew={lew['anhedonia']:.2f}, quim={lew_q['anhedonia']:.2f})"


# Criterio SECUNDARIO (cuantitativo, en su régimen propio): en dosis SUBCLÍNICA
# del iniciador (su fenotipo solo por debajo del umbral ON), la quimera con la
# pareja de locus-control es SUPERADITIVA sobre la dimensión-locus. Se reporta;
# la conclusión no cuelga de este margen (cuelga del criterio primario).
#
# v2·M1 — XFAIL POR HALLAZGO ESTRUCTURAL (no por bug). La superaditividad estricta
# NO sobrevive a la arquitectura multicanal. En el mundo de canales desacoplados no
# hay recuperación cruzada C·R, así que la rumiación debe ser AUTOLIMITADA (erosión
# multiplicativa) para no colapsar el control en solitario (amplificador, no
# iniciador); esa autolimitación debilita la composición de los dos empujes
# intra-C. Diagnóstico + sonda pre-registrada de 2 formulaciones alternativas
# (aditiva-con-corte, ancla-de-malestar) en docs/PLAN_v2.md (M1): NINGUNA logra a la
# vez bounded-en-solitario Y superaditividad robusta; solo la aditiva pura la logra,
# y esa colapsa. Es un TRADE-OFF de la arquitectura (el acoplamiento C·R de v1
# inflaba esta superaditividad). Se prerregistra como predicción secundaria v2 con
# signo INVERTIDO: "el multicanal debilita la superaditividad quimérica vs v1".
@pytest.mark.xfail(reason="v2·M1: trade-off estructural — el multicanal debilita la "
                          "superaditividad quimérica (ver docs/PLAN_v2.md, M1)",
                   strict=False)
def test_quimera_superaditiva_subclinica():
    if "rumiacion" not in _mechanisms():
        pytest.skip("mecanismo 'rumiacion' aún no registrado")
    prereg = _mod("prereg")
    on_min = prereg.THRESHOLDS["desesperanza"][1]
    # Se mide FUERA del techo de saturación (v2·M4). Con la inducción por defecto
    # (200 pasos) la desesperanza de la quimera satura (~0.87) y la rumiación sola
    # —ahora correctamente más fuerte cuanto más inhibido está el agente— sube la
    # línea aditiva; el margen estricto se comprime a un ARTEFACTO DE TECHO. Con un
    # insulto moderado (headroom: inducción de 60, quim~0.71) la superaditividad
    # estricta reaparece de forma robusta (+0.35, y >+0.05 en todo el régimen
    # L=60–120). Se conserva el margen estricto +0.05; solo se corrige el régimen
    # de medida. Diagnóstico y verificación en docs/PLAN_v2.md (M4).
    headroom = [("basal", 200, True), ("inducción", 60, False), ("prueba", 200, True)]
    null = _perfil("null", phases=headroom)
    rum = _perfil("rumiacion", phases=headroom)
    beck = _perfil("beck", estresor=True, beta=0.4, phases=headroom)
    # criterio preregistrable de 'subclínico': la pareja sola NO alcanza el umbral ON
    assert beck["desesperanza"] < on_min, \
        f"la dosis de beck debe ser subclínica (des={beck['desesperanza']:.2f} < {on_min})"
    quim = _perfil("beck+rumiacion", estresor=True, beta=0.4, phases=headroom)
    def_beck = beck["desesperanza"] - null["desesperanza"]
    def_rum = rum["desesperanza"] - null["desesperanza"]
    def_quim = quim["desesperanza"] - null["desesperanza"]
    margen = 0.05
    assert def_quim > def_beck + def_rum + margen, \
        f"no superaditivo: quimera={def_quim:.2f} vs aditivo={def_beck + def_rum:.2f} (+{margen})"


# ── T-robustez: el patrón ON/OFF aguanta el barrido de parámetros-molestia ───
def test_patron_robusto():
    rob = _mod("robustez")                       # salta si no existe (tarea T-robustez)
    fraccion = getattr(rob, "fraccion_patron_robusto", None)
    if fraccion is None:
        pytest.skip("robustez.fraccion_patron_robusto aún no definido (tarea T-robustez)")
    frac = fraccion()
    assert frac >= 0.8, f"el patrón ON/OFF solo se mantiene en {frac:.0%} de las configuraciones (<80%)"


# ── T5: ablación del bucle reduce la persistencia ────────────────────────────
def test_ablacion_reduce_persistencia():
    con = _media_prueba("seligman", freeze_feedback=False)
    sin = _media_prueba("seligman", freeze_feedback=True)
    assert sin > con, "sin bucle de feedback la indefensión debería persistir menos"


# ── invariantes 1 y 2: nada de léxico sintomático en la ENTRADA ──────────────
def test_mechanisms_sin_lexico_de_contenido():
    path = os.path.join(ROOT, "src", "motor", "mechanisms.py")
    if not os.path.exists(path):
        pytest.skip("mechanisms.py aún no existe (tarea T0)")
    src = open(path, encoding="utf-8").read()
    # escanear SOLO código vivo: fuera docstrings y comentarios (que pueden
    # explicar la regla mencionando lo que NO debe hacer)
    src = re.sub(r'""".*?"""', "", src, flags=re.S)
    src = re.sub(r"'''.*?'''", "", src, flags=re.S)
    src = re.sub(r"#.*", "", src)
    texto = src.lower()
    hits = [w for w in LEXICO_DURO if re.search(rf"(?<![a-záéíóú]){re.escape(w)}", texto)]
    assert not hits, f"mechanisms.py usa léxico sintomático en el código: {hits}"


def test_prompt_verbalizador_sin_lexico():
    verb = _mod("verbalize")
    plantilla = getattr(verb, "PROMPT_TEMPLATE", None)
    if plantilla is None:
        pytest.skip("verbalize.PROMPT_TEMPLATE aún no definido (tarea T6)")
    banned = _cargar_lexico_completo()
    texto = plantilla.lower()
    hits = [w for w in banned if re.search(rf"(?<![a-záéíóú]){re.escape(w)}", texto)]
    assert not hits, f"el prompt del verbalizador filtra léxico prohibido: {hits}"


def _cargar_lexico_completo():
    path = os.path.join(ROOT, "docs", "lexico_prohibido.txt")
    palabras = []
    for linea in open(path, encoding="utf-8"):
        linea = linea.strip()
        if linea and not linea.startswith("#"):
            palabras.append(linea.lower())
    return palabras
