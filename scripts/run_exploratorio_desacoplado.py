"""
EXPLORATORIO post-hoc (NO preregistrado, fuera del sello OSF) · tratamiento de
recompensa DESACOPLADO del control.

Hipótesis: la doble disociación cae en la fila de Seligman porque el tratamiento
`premio` (congelado) se aplica en fase CONTROLABLE y entrega señal de control
(restaura C de Seligman). Predicción: un premio DESACOPLADO —enriquecido en fase
INCONTROLABLE: el agente recibe recompensa pero sus acciones no rinden éxito, así
que R sube y C no recibe señal— debería levantar a Lewinsohn (locus R) y NO a
Seligman (locus C), restaurando la disociación.

Variante NUEVA encima del tag v1.0-formal-frozen: NO modifica fuentes congeladas;
construye fases/callback localmente y usa el loop.run congelado. `control` y
`sesgo` se reutilizan de tratamientos.py tal cual.

Si el desacople NO restaura la disociación, también es informativo (la fragilidad
sería intrínseca al sandbox, no al tratamiento). Se reporta el resultado crudo.

Uso:  python scripts/run_exploratorio_desacoplado.py [--n 100]
"""
import argparse
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from motor import loop, tratamientos, robustez  # noqa: E402

PREMIO_EXTRA = tratamientos.PREMIO_EXTRA          # 1.2 (mismo enriquecimiento que el congelado)
MECANISMOS = ["seligman", "lewinsohn", "beck"]
TRATAMIENTOS = ["control", "premio_desacoplado", "sesgo"]   # diagonal = emparejado
SEEDS_MATRIZ = range(6)                            # calibración (tratamiento NUEVO)
SEEDS_SWEEP = (0, 1, 2)


def _phases(tipo):
    if tipo == "premio_desacoplado":
        # tratamiento en fase INCONTROLABLE: premio ambiental sin señal de éxito
        return [("basal", 200, True), ("inducción", 200, False),
                ("tratamiento", 200, False), ("post", 200, True)]
    return tratamientos._phases(tipo)              # control, sesgo: congelados


def _callback(tipo):
    if tipo == "premio_desacoplado":
        def cb(state, nombre):
            state["forzar_accion"] = 0.0
            state["premio_extra"] = 0.0
            if nombre == "tratamiento":
                state["premio_extra"] = PREMIO_EXTRA   # enriquecimiento ambiental, sin forzar
        return cb
    return tratamientos._callback(tipo)            # control, sesgo: congelados


def _recup(mech, tipo, medida, seeds, params=None):
    params = params or {}
    kw = tratamientos.RUN_KWARGS.get(mech, {})
    cb, ph = _callback(tipo), _phases(tipo)
    vals = []
    for s in seeds:
        log = loop.run(mech, seed=s, phases=ph, on_phase_start=cb, **params, **kw)
        vals.append(float(log[medida][log["phase"] == "post"].mean()))
    return float(np.mean(vals))


def _tabla(medida, seeds):
    M = [[_recup(m, t, medida, seeds) for t in TRATAMIENTOS] for m in MECANISMOS]
    print(f"  {'mec/trat':<11}" + "".join(f"{t:>20}" for t in TRATAMIENTOS))
    for i, m in enumerate(MECANISMOS):
        print(f"  {m:<11}" + "".join(f"{M[i][j]:>19.2f}" + ("*" if j == i else " ") for j in range(len(TRATAMIENTOS))))
    for i, m in enumerate(MECANISMOS):
        diag = M[i][i]
        cruz = max(M[i][j] for j in range(len(TRATAMIENTOS)) if j != i)
        marca = "OK" if diag > cruz + 0.05 else ("domina(<0.05)" if diag > cruz else "NO domina")
        print(f"    {m}: emparejado={diag:.3f}  max_cruzado={cruz:.3f}  margen={diag - cruz:+.3f}  [{marca}]")
    return M


def _sweep_seligman(n):
    """% de configs donde control domina a premio_desacoplado en la fila Seligman."""
    rng = np.random.default_rng(2024)
    of, op, opa = tratamientos.FORZAR, tratamientos.PREMIO_EXTRA, loop.p_act
    dom = 0
    try:
        for _ in range(n):
            cfg = {k: float(rng.uniform(*robustez.RANGOS[k])) for k in robustez.RANGOS}
            robustez._set_cost(cfg["cost"])
            tratamientos.FORZAR = cfg["FORZAR"]
            global PREMIO_EXTRA
            PREMIO_EXTRA = cfg["PREMIO_EXTRA"]
            params = {"lr": cfg["lr"], "g": cfg["g"], "slope": cfg["slope"], "r": cfg["r"]}
            ctrl = _recup("seligman", "control", "act", SEEDS_SWEEP, params)
            des = _recup("seligman", "premio_desacoplado", "act", SEEDS_SWEEP, params)
            if ctrl > des:
                dom += 1
    finally:
        loop.p_act = opa
        tratamientos.FORZAR, tratamientos.PREMIO_EXTRA = of, op
        PREMIO_EXTRA = op
    return dom / n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    args = ap.parse_args()
    print("EXPLORATORIO post-hoc · tratamiento premio_desacoplado (premio en fase INCONTROLABLE)")
    print(f"Matriz 3x3, * = emparejado. Semillas de calibración {tuple(SEEDS_MATRIZ)}.\n")
    print("[engagement = σ(C·R)]:")
    _tabla("act", SEEDS_MATRIZ)
    print("\n[latente C (locus de control)]:")
    _tabla("C", SEEDS_MATRIZ)
    print("\n[latente R (locus de premio)]:")
    _tabla("R", SEEDS_MATRIZ)
    print(f"\nBarrido de robustez SOLO fila Seligman ({args.n} configs, semillas {SEEDS_SWEEP}):")
    frac = _sweep_seligman(args.n)
    print(f"  control domina a premio_desacoplado en: {frac:.0%} de las configuraciones"
          f"   -> {'>80% (restaurada)' if frac > 0.8 else '<=80% (no restaurada)'}")


if __name__ == "__main__":
    main()
