"""
CORRIDA CONFIRMATORIA v2 — protocolo sellado en docs/PREREGISTRO_v2.md
(tag v2.1-prereg-sealed). §3 (primaria) y §4 (secundaria), UNA sola vez.

MANDA EL DOCUMENTO SELLADO. Este harness es PLUMBING (rutas/argv/asignación de
semillas): NO cambia ningún criterio. Criterios tomados del documento:
  - espacio de parámetros-molestia RANGOS (idéntico a M3, scripts/run_m2_familias.py),
  - config_seed = 2026 (regenera las 1000 configs/familia),
  - medida limpia W=600 (generadores de scripts/run_m2b_familias.py),
  - §3: doble disociación COMPLETA = dominancia diagonal en las 3 filas de tratamiento,
  - §4: rejilla β×r de M3, margen superaditivo estricto (max sobre L=60-120), criterios
        mediana < 0.05 y frac(>0.15) = 0%,
  - semillas de agente: bloque reservado 100-199.

DECISIONES DE PLUMBING (declaradas; el documento no fija el nº de semillas de agente
POR unidad de evaluación, solo el bloque 100-199):
  - §3: cada config se evalúa sobre 3 semillas de agente (mismo nº que M3, que promedió
        sobre SW=(0,1,2)), tomadas del bloque 100-199 ROTANDO por índice de config
        (config i -> {100+(3i+j) mod 100 : j=0,1,2}), de modo que las 1000 configs
        ejercitan el bloque reservado COMPLETO. World-seed = 1000 + agent_seed. Las
        1000 configs son las MISMAS en las 4 familias (rng reseteado por familia, como
        M3). Motivo del nº: 1000 configs × 100 semillas × 9 celdas es inviable (~13 h);
        3/ config replica el procedimiento de M3 y usa el bloque completo entre configs.
  - §4: cada celda de la rejilla se evalúa sobre las 100 semillas reservadas 100-199
        (viable por precómputo de null/rum/beck), lectura literal de "semillas 100-199".

NO se interpreta ningún resultado aquí: se calcula y se guarda.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import numpy as np  # noqa: E402
from motor import loop, measure, tratamientos  # noqa: E402
from run_m2_familias import RANGOS, FAMILIAS  # noqa: E402  (espacio de M3)
from run_m2b_familias import trat_limpia, pheno_limpia  # noqa: E402  (generadores limpios W=600)

CONFIG_SEED = 2026
N_CONFIGS = 1000
AGENT_BLOCK = list(range(100, 200))          # bloque reservado
OUT_P = os.path.join(ROOT, "outputs", "confirmatorio_v2_primaria.txt")
OUT_S = os.path.join(ROOT, "outputs", "confirmatorio_v2_secundaria.txt")


def set_cost(c):
    loop.p_control = lambda st, d, cost=c: 1.0 / (1.0 + np.exp(-8.0 * (st["C"][d] - cost)))
    loop.p_reward = lambda st, cost=c: 1.0 / (1.0 + np.exp(-8.0 * (st["R"] - cost)))


def _seeds_de_config(i):
    """3 semillas de agente para la config i, rotando por el bloque 100-199."""
    return [100 + (3 * i + j) % 100 for j in range(3)]


def _recup(mech, tipo, fam, par, agent_seeds):
    kw = dict(tratamientos.RUN_KWARGS.get(mech, {}))
    cb = tratamientos._callback(tipo)
    vals = []
    for s in agent_seeds:
        L = loop.run(mech, seed=s, phases=trat_limpia(fam, 1000 + s), on_phase_start=cb, **par, **kw)
        vals.append(float(L["act"][L["phase"] == "post"].mean()))
    return float(np.mean(vals))


def primaria():
    lin = []

    def P(*a):
        print(*a); lin.append(" ".join(str(x) for x in a))
    P("=" * 84)
    P("CONFIRMATORIO v2 · §3 PRIMARIA — doble disociación completa por familia")
    P(f"config_seed={CONFIG_SEED}, {N_CONFIGS} configs/familia (espacio RANGOS de M3), medida limpia W=600.")
    P("Semillas de agente: bloque 100-199 (3/config, rotando). Vara sellada: FULL >= 75% por familia.")
    P("=" * 84)
    P(f"{'familia':<15}{'FULL%':>8}{'selRow%':>9}{'lewRow%':>9}{'beckRow%':>9}   veredicto §3")
    res = {}
    for fam in FAMILIAS:
        rng = np.random.default_rng(CONFIG_SEED)   # mismas 1000 configs en las 4 familias
        c = {"full": 0, "sel": 0, "lew": 0, "beck": 0}
        orig = (tratamientos.FORZAR, tratamientos.PREMIO_EXTRA, loop.p_control, loop.p_reward)
        try:
            for i in range(N_CONFIGS):
                cf = {k: float(rng.uniform(*RANGOS[k])) for k in RANGOS}
                set_cost(cf["cost"])
                tratamientos.FORZAR, tratamientos.PREMIO_EXTRA = cf["FORZAR"], cf["PREMIO_EXTRA"]
                par = {"lr": cf["lr"], "g": cf["g"], "beta": cf["beta"], "slope": cf["slope"], "r": cf["r"]}
                sds = _seeds_de_config(i)
                M = [[_recup(m, t, fam, par, sds) for t in tratamientos.TRATAMIENTOS]
                     for m in tratamientos.MECANISMOS]
                fil = [M[k][k] > max(M[k][j] for j in range(3) if j != k) for k in range(3)]
                c["full"] += all(fil); c["sel"] += fil[0]; c["lew"] += fil[1]; c["beck"] += fil[2]
        finally:
            tratamientos.FORZAR, tratamientos.PREMIO_EXTRA, loop.p_control, loop.p_reward = orig
        full = c["full"] / N_CONFIGS
        ver = "(a) CONFIRMADA" if full >= 0.75 else ("(b) direccional no confirmada" if full >= 0.70 else "(c) FALLIDA")
        res[fam] = full
        P(f"{fam:<15}{full:>8.1%}{c['sel']/N_CONFIGS:>9.1%}{c['lew']/N_CONFIGS:>9.1%}{c['beck']/N_CONFIGS:>9.1%}   {ver}")
    todas = all(v >= 0.75 for v in res.values())
    P("")
    P(f"VEREDICTO GLOBAL §3: {'CONFIRMADA (FULL>=75% en las 4)' if todas else 'NO confirmada en todas — ver por familia arriba'}")
    with open(OUT_P, "w", encoding="utf-8") as f:
        f.write("\n".join(lin) + "\n")


def secundaria():
    lin = []

    def P(*a):
        print(*a); lin.append(" ".join(str(x) for x in a))
    NB = 14
    BETAS = np.linspace(0.2, 0.6, NB)
    RS = np.linspace(0.2, 0.9, NB)
    LS = [60, 80, 100, 120]

    def block(L, Wc=600):
        return [("basal", 200, True), ("inducción", L, False), ("prueba", Wc, True)]

    def des(mech, L, **kw):
        return float(np.mean([measure.phenotype(loop.run(mech, seed=s, phases=block(L), **kw))
                              ["dimensiones"]["desesperanza"] for s in AGENT_BLOCK]))
    P("=" * 84)
    P("CONFIRMATORIO v2 · §4 SECUNDARIA — supresión superaditiva (multicanal)")
    P(f"Rejilla β×r {NB}x{NB} de M3, mundo bloque, medida limpia W=600, semillas de agente 100-199 (todas).")
    P("Margen = max sobre L=60-120 de def_quim-(def_beck+def_rum), desesperanza. Criterios sellados:")
    P("  principal: mediana < 0.05 ; secundario estricto: frac(margen>0.15) = 0%")
    P("=" * 84)
    nulls = {L: des("null", L) for L in LS}
    rum = {(round(r, 4), L): des("rumiacion", L, r=r) for r in RS for L in LS}
    Z = np.zeros((NB, NB))
    for ib, be in enumerate(BETAS):
        beck = {L: des("beck", L, estresor=True, beta=be) for L in LS}
        for ir, r in enumerate(RS):
            mg = []
            for L in LS:
                q = des("beck+rumiacion", L, estresor=True, beta=be, r=r)
                mg.append((q - nulls[L]) - ((beck[L] - nulls[L]) + (rum[(round(r, 4), L)] - nulls[L])))
            Z[ir, ib] = max(mg)
    mediana = float(np.median(Z)); fr15 = float((Z > 0.15).mean()); fr05 = float((Z > 0.05).mean())
    P(f"rejilla {NB}x{NB}: margen range {Z.min():+.4f} .. {Z.max():+.4f}")
    P(f"  MEDIANA del margen = {mediana:+.4f}   (criterio principal: < 0.05 -> {'CUMPLE' if mediana < 0.05 else 'NO'})")
    P(f"  frac(margen > 0.15) = {fr15:.1%}       (criterio estricto: = 0% -> {'CUMPLE' if fr15 == 0.0 else 'NO'})")
    P(f"  (frac(margen > 0.05) = {fr05:.1%}, informativo)")
    P("")
    P(f"VEREDICTO §4: {'SUPRESIÓN confirmada (ambos criterios)' if (mediana < 0.05 and fr15 == 0.0) else 'no cumple algún criterio — ver arriba'}")
    with open(OUT_S, "w", encoding="utf-8") as f:
        f.write("\n".join(lin) + "\n")


if __name__ == "__main__":
    primaria()
    secundaria()
    print("\nCONFIRMATORIO v2 COMPLETO.")
