"""
T-robustez (PREREGISTRADO §6) · barrido de parámetros-molestia sobre el código
congelado. Reporta la fracción de configuraciones en que el patrón CUALITATIVO se
mantiene (criterio preregistrado: >=80%).

Uso:  python scripts/run_robustez.py [--n 100]
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from motor import robustez  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    args = ap.parse_args()
    print(f"T-ROBUSTEZ (preregistrado §6) · {args.n} configuraciones · semillas {tuple(robustez.SEEDS_BARRIDO)}")
    print("Rangos de parámetros-molestia:")
    for k, (a, b) in robustez.RANGOS.items():
        print(f"  {k:<14} [{a}, {b}]")
    print()
    fr, n = robustez.barrido(n=args.n)
    print(f"Fracción que mantiene el patrón cualitativo (de {n} configs):")
    print(f"  (a) matriz ON/OFF (H5)          : {fr['matriz']:.0%}")
    print(f"  (b) doble disociación diagonal  : {fr['disoc']:.0%}")
    print(f"  (c) signos de la quimera (CHI)  : {fr['chimera']:.0%}")
    glob = min(fr["matriz"], fr["disoc"], fr["chimera"])
    print(f"  patrón global (mínimo de a/b/c) : {glob:.0%}   -> criterio >=80%: {'CUMPLE' if glob >= 0.8 else 'NO CUMPLE'}")
    print()
    print(f"Detalle fila Seligman — 'control' domina a 'premio' en: {fr['sel_ctrl_premio']:.0%} de las configs")
    print("  (cualitativo: si domina aunque sea por poco; el margen +0.05 NO se exige aquí)")
    print()
    print("Variante rumiación CAMPO-MEDIO vs ESTOCÁSTICA (signos sobre semillas 0-5):")
    comp = robustez.comparar_campo_medio_vs_estocastica()
    for etiq, d in comp.items():
        print(f"  [{etiq}] control-locus sube={d['control_locus_sube']} "
              f"(sel {d['sel_des']:.2f}->{d['selq_des']:.2f}) · "
              f"premio-locus NO sube={d['premio_locus_no_sube']} "
              f"(lew_anh {d['lew_anh']:.2f}->{d['lewq_anh']:.2f}) · "
              f"rum>sel={d['rum_mayor_sel']} ({d['rum_eng']:.2f}>{d['sel_eng']:.2f})")


if __name__ == "__main__":
    main()
