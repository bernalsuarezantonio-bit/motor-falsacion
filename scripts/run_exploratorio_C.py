"""
EXPLORATORIO (post-hoc, NO preregistrado) · ¿por qué 'premio' rescata a Seligman?

Hipótesis: en el LOCUS LATENTE C (lo que de verdad daña Seligman) la doble
disociación es nítida —'premio' no restaura C—; la difuminación de H6 viene del
acoplamiento multiplicativo engagement = σ(C·R), donde una R alta (premio) rescata
parcialmente el engagement pese a C baja.

Mide la matriz de recuperación 3x3 sobre la latente C (media de C en la fase
'post') y la compara con la de engagement. Se ejecuta sobre las semillas
CONFIRMATORIAS 100-199 (caracteriza el resultado confirmatorio), etiquetado como
EXPLORATORIO. No modifica el código congelado.

Uso:  python scripts/run_exploratorio_C.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from motor import loop, tratamientos  # noqa: E402

SEEDS = range(100, 200)   # caracteriza la corrida confirmatoria


def _recup(mech, tipo, medida):
    """medida='act' (engagement) o 'C' (latente de control), media en 'post'."""
    kw = tratamientos.RUN_KWARGS.get(mech, {})
    cb = tratamientos._callback(tipo)
    ph = tratamientos._phases(tipo)
    vals = []
    for s in SEEDS:
        log = loop.run(mech, seed=s, phases=ph, on_phase_start=cb, **kw)
        vals.append(float(log[medida][log["phase"] == "post"].mean()))
    return float(np.mean(vals))


def _tabla(medida):
    mecs, trats = tratamientos.MECANISMOS, tratamientos.TRATAMIENTOS
    M = [[_recup(m, t, medida) for t in trats] for m in mecs]
    print(f"  {'mec/trat':<11}" + "".join(f"{t:>10}" for t in trats))
    for i, m in enumerate(mecs):
        print(f"  {m:<11}" + "".join(f"{M[i][j]:>9.2f}" + ("*" if j == i else " ") for j in range(len(trats))))
    for i, m in enumerate(mecs):
        diag = M[i][i]
        cruz = max(M[i][j] for j in range(len(trats)) if j != i)
        print(f"    {m}: emparejado={diag:.3f}  max_cruzado={cruz:.3f}  margen={diag - cruz:+.3f}")
    return M


def main():
    print("EXPLORATORIO post-hoc (NO preregistrado) · semillas 100-199")
    print("Matriz de recuperación, * = emparejado (diagonal)\n")
    print("[engagement = σ(C·R)] (la medida del confirmatorio H6):")
    _tabla("act")
    print()
    print("[latente C (locus de control), media en 'post']:")
    _tabla("C")
    print()
    print("Lectura: si en C la diagonal domina con MÁS margen que en engagement —y en")
    print("especial si Seligman: control >> premio en C—, la difuminación de H6 es del")
    print("acoplamiento multiplicativo (R alta rescata engagement), no del locus.")


if __name__ == "__main__":
    main()
