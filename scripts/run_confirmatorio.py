"""
Análisis CONFIRMATORIO preregistrado del tier formal (H1-H6 + quimera + ablación).

Evalúa cada hipótesis con su CRITERIO DE DECISIÓN preregistrado sobre un conjunto
de semillas. La calibración usó 0-5; el confirmatorio usa el conjunto RESERVADO
(por defecto 100-199, n=100), nunca visto durante el desarrollo. Este script ES
el plan de análisis: se congela junto al código (tag) ANTES de mirar las semillas
reservadas. Imprime PASS/FAIL por hipótesis y un veredicto global.

Uso:
  python scripts/run_confirmatorio.py                 # confirmatorio: semillas 100..199
  python scripts/run_confirmatorio.py --start 0 --n 6 # sanity sobre calibración
"""
import argparse
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from motor import loop, measure, prereg, tratamientos  # noqa: E402

# Umbrales preregistrados (heredados de la calibración; NO se tocan en confirmatorio)
TH = prereg.THRESHOLDS
DES_ON = TH["desesperanza"][1]      # 0.55
ANH_ON = TH["anhedonia"][1]         # 0.28
ANH_OFF = TH["anhedonia"][0]        # 0.24
NEG_ON = TH["negatividad"][1]       # 0.45
DEFICIT_MIN = 0.10                  # déficit de engagement mínimo para 'emergencia'
MARGEN_DISOC = 0.05                 # margen diagonal>fuera-de-diagonal
MARGEN_SUPER = 0.05                 # superaditividad subclínica (secundario)
ABLACION_MIN = 0.10                 # caída mínima de persistencia por ablación
BETA_SUBCLINICA = 0.4              # dosis subclínica de Beck para la quimera


def _dim(mech, dim, seeds, **kw):
    return float(np.mean([measure.phenotype(loop.run(mech, seed=s, **kw))["dimensiones"][dim]
                          for s in seeds]))


def _eng(mech, seeds, **kw):
    return float(np.mean([measure.phenotype(loop.run(mech, seed=s, **kw))["prueba"]
                          for s in seeds]))


def _corr_dial(mech, dial, valores, seeds, **kw):
    eng = [np.mean([measure.phenotype(loop.run(mech, seed=s, **{dial: v}, **kw))["prueba"]
                    for s in seeds]) for v in valores]
    return float(np.corrcoef(valores, eng)[0, 1])


def evaluar(seeds):
    seeds = list(seeds)
    R = []  # (id, descripción, ok, detalle)
    null_eng = _eng("null", seeds)

    # H1 — el control nulo no genera fenotipo
    R.append(("H1", "null no genera fenotipo",
              null_eng > 0.6, f"engagement prueba={null_eng:.2f} (>0.6)"))

    # H2 — Seligman: locus control (desesperanza ON, anhedonia OFF) + dosis-respuesta
    des = _dim("seligman", "desesperanza", seeds)
    anh = _dim("seligman", "anhedonia", seeds)
    eng = _eng("seligman", seeds)
    corr = _corr_dial("seligman", "g", np.linspace(0, 1, 6), seeds)
    ok = des >= DES_ON and anh <= ANH_OFF and (null_eng - eng) > 0.15 and corr < 0
    R.append(("H2", "Seligman emerge en locus CONTROL + dosis-respuesta", ok,
              f"des={des:.2f}(ON) anh={anh:.2f}(OFF) defic={null_eng-eng:.2f} corr_g={corr:.2f}"))

    # H3 — Lewinsohn: locus premio (anhedonia ON, desesperanza OFF) + dosis-respuesta
    anh = _dim("lewinsohn", "anhedonia", seeds)
    des = _dim("lewinsohn", "desesperanza", seeds)
    eng = _eng("lewinsohn", seeds)
    corr = _corr_dial("lewinsohn", "slope", np.linspace(0, 0.4, 6), seeds)
    ok = anh >= ANH_ON and des <= TH["desesperanza"][0] and (null_eng - eng) > DEFICIT_MIN and corr < 0
    R.append(("H3", "Lewinsohn emerge en locus PREMIO + dosis-respuesta", ok,
              f"anh={anh:.2f}(ON) des={des:.2f}(OFF) defic={null_eng-eng:.2f} corr_slope={corr:.2f}"))

    # H4 — Beck: requiere estresor; con él, negatividad ON (sello) + anhedonia OFF; dosis-respuesta
    eng_sin = _eng("beck", seeds, estresor=False)
    neg_sin = _dim("beck", "negatividad", seeds, estresor=False)
    neg_con = _dim("beck", "negatividad", seeds, estresor=True)
    anh_con = _dim("beck", "anhedonia", seeds, estresor=True)
    eng_con = _eng("beck", seeds, estresor=True)
    corr = _corr_dial("beck", "beta", np.linspace(0, 1, 6), seeds, estresor=True)
    ok = (eng_sin > 0.6 and neg_sin <= TH["negatividad"][0]
          and neg_con >= NEG_ON and anh_con <= ANH_OFF
          and (null_eng - eng_con) > DEFICIT_MIN and corr < 0)
    R.append(("H4", "Beck requiere estresor; sello negatividad + dosis-respuesta", ok,
              f"sin:eng={eng_sin:.2f},neg={neg_sin:.2f} con:neg={neg_con:.2f}(ON),anh={anh_con:.2f}(OFF) corr_beta={corr:.2f}"))

    # H5 — matriz discriminante ON/OFF coincide con el preregistro
    ok, detalle = prereg.comparar_matriz(seeds=seeds)
    R.append(("H5", "Matriz discriminante coincide con preregistro", ok,
              "OK" if ok else f"discrepancias: {detalle}"))

    # H6 — doble disociación por tratamiento (diagonal domina)
    M, mecs, trats = tratamientos.matriz_recuperacion(seeds=seeds)
    filas_ok, det = [], []
    for i, m in enumerate(mecs):
        diag = M[i][i]
        cruz = max(M[i][j] for j in range(len(trats)) if j != i)
        filas_ok.append(diag > cruz + MARGEN_DISOC)
        det.append(f"{m}:{diag:.2f}>{cruz:.2f}")
    R.append(("H6", "Doble disociación por tratamiento (diagonal>fuera+0.05)",
              all(filas_ok), " ".join(det)))

    # Quimera — rumiación amplificador ESPECÍFICO (primario: signos)
    sel = _dim("seligman", "desesperanza", seeds, g=0.2)
    selq = _dim("seligman+rumiacion", "desesperanza", seeds, g=0.2)
    beck = _dim("beck", "desesperanza", seeds, estresor=True, beta=BETA_SUBCLINICA)
    beckq = _dim("beck+rumiacion", "desesperanza", seeds, estresor=True, beta=BETA_SUBCLINICA)
    lew = _dim("lewinsohn", "anhedonia", seeds)
    lewq = _dim("lewinsohn+rumiacion", "anhedonia", seeds)
    signos = selq > sel and beckq > beck and lewq <= lew  # sube control, NO sube premio
    R.append(("QUI", "Quimera: rumiación amplifica locus CONTROL, no PREMIO (signos)",
              signos, f"sel {sel:.2f}->{selq:.2f}  beck {beck:.2f}->{beckq:.2f}  lew_anh {lew:.2f}->{lewq:.2f}"))

    # Quimera secundario — superaditividad subclínica (reportado, no decisivo)
    nullD = _dim("null", "desesperanza", seeds)
    rumD = _dim("rumiacion", "desesperanza", seeds)
    sup = (beckq - nullD) - ((beck - nullD) + (rumD - nullD))
    subclinica = beck < DES_ON
    R.append(("QUI2", "[secundario] Superaditividad subclínica desesperanza (+0.05)",
              subclinica and sup > MARGEN_SUPER, f"subclinica={subclinica} superadit={sup:+.2f}"))

    # Ablación — la persistencia viene del bucle dinámico
    con = _eng("seligman", seeds, freeze_feedback=False)
    sin = _eng("seligman", seeds, freeze_feedback=True)
    R.append(("ABL", "Ablación del bucle reduce la persistencia (>=0.10)",
              (sin - con) >= ABLACION_MIN, f"con bucle={con:.2f} sin bucle={sin:.2f} delta={sin-con:+.2f}"))
    return R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=100, help="primera semilla (confirmatorio: 100)")
    ap.add_argument("--n", type=int, default=100, help="nº de semillas (confirmatorio: 100)")
    args = ap.parse_args()
    seeds = range(args.start, args.start + args.n)
    modo = "CONFIRMATORIO (reservado)" if args.start >= 100 else "SANITY/calibración"
    print(f"Análisis {modo} · semillas {args.start}..{args.start + args.n - 1} (n={args.n})\n")
    R = evaluar(seeds)
    todo = True
    for hid, desc, ok, det in R:
        todo = todo and (ok or hid.startswith("QUI2"))   # el secundario no decide
        print(f"  [{'PASS' if ok else 'FALLA'}] {hid:<4} {desc}")
        print(f"         {det}")
    print(f"\nVEREDICTO confirmatorio (sin contar secundarios): {'TODAS LAS HIPÓTESIS CONFIRMADAS' if todo else 'HAY HIPÓTESIS NO CONFIRMADAS'}")


if __name__ == "__main__":
    main()
