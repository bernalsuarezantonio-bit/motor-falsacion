"""
T-robustez (preregistrado §6) · barrido de parámetros-molestia.

Análisis NUEVO construido ENCIMA del estado congelado (tag v1.0-formal-frozen).
NO modifica mecanismos, umbrales ni diales congelados: los VARÍA en runtime como
parámetros del barrido —
  - diales y tasas de aprendizaje (lr, g, beta, slope, r): vía `params` a loop.run
    (cada mecanismo toma los que usa; el resto los absorbe su `**_`);
  - coste de la política: override temporal de `loop.p_act` (la fuente policy.py
    queda intacta), restaurado al final;
  - dosis de tratamiento (FORZAR, PREMIO_EXTRA): atributos de módulo de
    `tratamientos`, guardados y restaurados.

Criterio preregistrado: el PATRÓN CUALITATIVO (no los márgenes) se mantiene en
>=80% de las configuraciones, para cada uno de tres componentes:
  (a) matriz ON/OFF (H5),  (b) diagonal de la doble disociación (H6 cualitativo:
  diagonal domina en cada fila, SIN exigir +0.05),  (c) signos de la quimera (CHI).
Las semillas del barrido son de calibración (0..2 por defecto); NO se reutilizan
las 100-199 (gastadas como confirmatorias).
"""
import numpy as np

from . import loop, measure, prereg, tratamientos, mechanisms, policy

# Rangos plausibles fijados a priori para los parámetros-molestia.
RANGOS = {
    "lr":           (0.05, 0.12),
    "cost":         (0.10, 0.20),
    "slope":        (0.12, 0.25),
    "g":            (0.60, 1.00),
    "beta":         (0.55, 0.85),
    "r":            (0.30, 0.80),
    "FORZAR":       (0.70, 0.90),
    "PREMIO_EXTRA": (0.80, 1.60),
}
SEEDS_BARRIDO = (0, 1, 2)     # calibración; NUNCA 100-199
G_CHIMERA = 0.2               # dosis mild de Seligman para la quimera
BETA_SUBCLINICA = 0.4         # dosis subclínica de Beck para la quimera


def _set_cost(cost):
    """Override en runtime de p_act con un coste dado (fuente policy.py intacta)."""
    loop.p_act = lambda state, d, c=cost: 1.0 / (1.0 + np.exp(-8.0 * (state["C"][d] * state["R"] - c)))


def _dim(mech, dim, params, seeds, **kw):
    return float(np.mean([measure.phenotype(loop.run(mech, seed=s, **params, **kw))["dimensiones"][dim]
                          for s in seeds]))


def _recuperacion(mech, tipo, params, seeds):
    kw = dict(tratamientos.RUN_KWARGS.get(mech, {}))
    cb = tratamientos._callback(tipo)
    ph = tratamientos._phases(tipo)
    vals = []
    for s in seeds:
        log = loop.run(mech, seed=s, phases=ph, on_phase_start=cb, **params, **kw)
        vals.append(float(log["act"][log["phase"] == "post"].mean()))
    return float(np.mean(vals))


def _matriz_ok(params, seeds):
    for mech, fila in prereg.EXPECTED_ONOFF.items():
        if not fila:
            continue
        kw = prereg.RUN_KWARGS.get(mech, {})
        accs = [measure.phenotype(loop.run(mech, seed=s, **params, **kw)) for s in seeds]
        for dim, esperado in fila.items():
            v = float(np.mean([a["dimensiones"][dim] for a in accs]))
            if prereg.clasifica(dim, v) != esperado:
                return False
    return True


def _disoc(params, seeds):
    mecs, trats = tratamientos.MECANISMOS, tratamientos.TRATAMIENTOS
    M = [[_recuperacion(m, t, params, seeds) for t in trats] for m in mecs]
    filas = [M[i][i] > max(M[i][j] for j in range(len(trats)) if j != i) for i in range(len(mecs))]
    sel_ctrl_gt_premio = M[0][0] > M[0][1]   # seligman: control > premio
    return all(filas), sel_ctrl_gt_premio


def _chimera_ok(params, seeds):
    p_sel = {**params, "g": G_CHIMERA}
    p_beck = {**params, "beta": BETA_SUBCLINICA}
    sel = _dim("seligman", "desesperanza", p_sel, seeds)
    selq = _dim("seligman+rumiacion", "desesperanza", p_sel, seeds)
    beck = _dim("beck", "desesperanza", p_beck, seeds, estresor=True)
    beckq = _dim("beck+rumiacion", "desesperanza", p_beck, seeds, estresor=True)
    lew = _dim("lewinsohn", "anhedonia", params, seeds)
    lewq = _dim("lewinsohn+rumiacion", "anhedonia", params, seeds)
    return (selq > sel) and (beckq > beck) and (lewq <= lew)


def barrido(n=100, seeds=SEEDS_BARRIDO, sampler_seed=2024):
    """Muestrea n configuraciones y devuelve la fracción que mantiene cada patrón."""
    rng = np.random.default_rng(sampler_seed)
    orig_forzar, orig_premio = tratamientos.FORZAR, tratamientos.PREMIO_EXTRA
    orig_pact = loop.p_act
    cuenta = {"matriz": 0, "disoc": 0, "chimera": 0, "sel_ctrl_premio": 0}
    try:
        for _ in range(n):
            cfg = {k: float(rng.uniform(*RANGOS[k])) for k in RANGOS}
            _set_cost(cfg["cost"])
            tratamientos.FORZAR = cfg["FORZAR"]
            tratamientos.PREMIO_EXTRA = cfg["PREMIO_EXTRA"]
            params = {"lr": cfg["lr"], "g": cfg["g"], "beta": cfg["beta"],
                      "slope": cfg["slope"], "r": cfg["r"]}
            if _matriz_ok(params, seeds):
                cuenta["matriz"] += 1
            ok, selcp = _disoc(params, seeds)
            if ok:
                cuenta["disoc"] += 1
            if selcp:
                cuenta["sel_ctrl_premio"] += 1
            if _chimera_ok(params, seeds):
                cuenta["chimera"] += 1
    finally:
        loop.p_act = orig_pact
        tratamientos.FORZAR, tratamientos.PREMIO_EXTRA = orig_forzar, orig_premio
    return {k: v / n for k, v in cuenta.items()}, n


def fraccion_patron_robusto(n=30, seeds=SEEDS_BARRIDO):
    """
    Fracción global del patrón cualitativo = mínimo de los tres componentes
    principales (matriz, disociación, quimera). Usado por test_patron_robusto.
    """
    fr, _ = barrido(n=n, seeds=seeds)
    return min(fr["matriz"], fr["disoc"], fr["chimera"])


# ── variante rumiación ESTOCÁSTICA (campo-medio vs. estocástica) ─────────────
_STOCH_RNG = np.random.default_rng(0)


def _amplificar_rumiacion_estoc(state, d, acted, success, reward, r=0.5, lr=0.08,
                                C0=0.7, R0=0.6, **_):
    """
    Variante estocástica: con prob. r ENTRA en el bucle y aplica un empuje FIJO
    (lr*deficit), en vez del empuje de campo medio (lr*r*deficit) en cada paso.
    El valor esperado coincide (E[empuje]=r·lr·deficit), así que comprobamos si el
    patrón aguanta cuando la amplificación es un sorteo y no su media.
    """
    deficit = C0 - float(state["C"].mean())
    if acted and deficit > 0.0 and _STOCH_RNG.random() < min(1.0, r):
        state["C"][d] -= lr * deficit
        np.clip(state["C"], 0.0, 1.0, out=state["C"])


def _update_rumiacion_estoc(state, d, acted, success, reward, r=0.5, lr=0.08,
                            C0=0.7, R0=0.6, **_):
    mechanisms.update_null(state, d, acted, success, reward, lr=lr)
    _amplificar_rumiacion_estoc(state, d, acted, success, reward, r=r, lr=lr, C0=C0, R0=R0)
    state["R"] = float(np.clip(state["R"], 0.0, 1.0))


def comparar_campo_medio_vs_estocastica(seeds=range(6)):
    """
    Inyecta en runtime una rumiación estocástica y comprueba si el patrón de la
    quimera (signos) y 'rum>sel' se mantienen, frente a la versión campo-medio.
    NO altera las fuentes congeladas: inyecta en los dicts en memoria y restaura.
    """
    seeds = list(seeds)
    mech_orig = dict(mechanisms.MECHANISMS)
    amp_orig = dict(mechanisms.AMPLIFICADORES)
    out = {}
    try:
        for etiqueta, ampfn, updfn in [
            ("campo_medio", mechanisms.amplificar_rumiacion, mechanisms.update_rumiacion),
            ("estocastica", _amplificar_rumiacion_estoc, _update_rumiacion_estoc),
        ]:
            mechanisms.MECHANISMS["rumiacion"] = updfn
            mechanisms.AMPLIFICADORES["rumiacion"] = ampfn
            global _STOCH_RNG
            _STOCH_RNG = np.random.default_rng(777)
            sel = _dim("seligman", "desesperanza", {"g": G_CHIMERA}, seeds)
            selq = _dim("seligman+rumiacion", "desesperanza", {"g": G_CHIMERA}, seeds)
            lew = _dim("lewinsohn", "anhedonia", {}, seeds)
            lewq = _dim("lewinsohn+rumiacion", "anhedonia", {}, seeds)
            rum = float(np.mean([measure.phenotype(loop.run("rumiacion", seed=s))["prueba"] for s in seeds]))
            sole = float(np.mean([measure.phenotype(loop.run("seligman", seed=s))["prueba"] for s in seeds]))
            out[etiqueta] = {
                "sel_des": sel, "selq_des": selq, "control_locus_sube": selq > sel,
                "lew_anh": lew, "lewq_anh": lewq, "premio_locus_no_sube": lewq <= lew,
                "rum_eng": rum, "sel_eng": sole, "rum_mayor_sel": rum > sole,
            }
    finally:
        mechanisms.MECHANISMS.clear(); mechanisms.MECHANISMS.update(mech_orig)
        mechanisms.AMPLIFICADORES.clear(); mechanisms.AMPLIFICADORES.update(amp_orig)
    return out
