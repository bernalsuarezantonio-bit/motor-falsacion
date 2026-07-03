"""
M2b · Corrección de MEDIDA (no de motor) sobre `v2.0-mechanism-frozen`.

CONTEXTO: M2 [medida-v1] reveló que el chequeo de falso positivo (null) se
contamina sin ventana de medida limpia (distribuida/crónica). El constructo que el
motor dice medir es DÉFICIT PERSISTENTE (rasgo, persistencia más allá del estresor),
no reactividad a adversidad en curso (estado). Corregir la ventana es fidelidad al
constructo; se decide ANTES de ver el efecto sobre la disociación.

ALCANCE: cambio de MEDIDA post-freeze-de-mecanismo. El freeze de etapa 1 cubre
mecanismos/reglas/canales; la definición de medida NO quedó congelada. `src/motor`
NO se toca (solo generadores externos + monkeypatch runtime del coste, restaurado).

VENTANA LIMPIA W_clean=600, criterio A PRIORI: la ventana debe EXCEDER la
recuperación del agente SANO, para que el residuo sea persistencia (rasgo) y no
recuperación incompleta (estado). Derivada del sistema sano, no del mínimo que pasa:
  - t_rec de null (R dentro del 95% del basal sano 0.816), semillas 0-5, robusto:
    control 129 · intermitente 164 · crónica 339 · DISTRIBUIDA 373 (la más lenta).
  - W_clean = ceil(373 * 1.5) = 560 -> redondeo 50 = 600.
  - Recuperación ASIMÉTRICA del motor (dato para el paper): C recupera rápido
    (limpio ya a 200), R (canal de premio) recupera lento (hasta ~373). La ventana
    la fija la variable lenta (R).
Validación bilateral a config por defecto (previa a este re-corrido): (a) null OFF
en las 4; (b) los 3 trastornos mantienen su locus (no se lavan) -> el déficit es
RASGO. Ambas pasaron.

Produce `outputs/m2b_familias.txt` con el cuadro limpio y la tabla comparativa
medida-v1 vs medida-limpia lado a lado (las dos lecturas quedan registradas).

Uso:  python scripts/run_m2b_familias.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402
# reutiliza la tooling de M2 (generadores v1, barrido, caracteriza) sin duplicar
from run_m2_familias import (_seg, caracteriza, pheno_phases, trat_phases,  # noqa: E402
                             FAMILIAS)

W_CLEAN = 600
OUT = os.path.join(ROOT, "outputs", "m2b_familias.txt")


# ── generadores con VENTANA LIMPIA (crónica: degradación CONFINADA a inducción) ──
def pheno_limpia(fam, seed_mundo, L=200):
    rng = np.random.default_rng(seed_mundo)
    Wc = W_CLEAN
    if fam == "control":
        nom = ["basal"] * 200 + ["inducción"] * L + ["prueba"] * Wc
        ctrl = [True] * len(nom)
        for k in range(200, 200 + L):
            ctrl[k] = False
    elif fam == "distribuida":
        W = 2 * L
        nom = ["basal"] * 200 + ["inducción"] * W + ["prueba"] * Wc
        ctrl = [True] * len(nom)
        for k in rng.choice(np.arange(200, 200 + W), size=L, replace=False):
            ctrl[k] = False
    elif fam == "intermitente":
        W = 2 * L
        nom = ["basal"] * 200 + ["inducción"] * W + ["prueba"] * Wc
        ctrl = [True] * len(nom)
        k, p = 200, 0
        while k < 200 + W and p < L:
            b = min(25, L - p)
            for t in range(k, min(k + b, 200 + W)):
                ctrl[t] = False
            p += b
            k += b + 25
    elif fam == "cronica_difusa":
        W = 2 * L
        nom = ["basal"] * 200 + ["inducción"] * W + ["prueba"] * Wc
        ctrl = [True] * 200 + [rng.random() >= 0.30 for _ in range(W)] + [True] * Wc
    return _seg(nom, ctrl)


def trat_limpia(fam, seed_mundo, L=200):
    rng = np.random.default_rng(seed_mundo)
    if fam == "control":
        nom, ctrl = ["basal"] * 200 + ["inducción"] * L, [True] * 200 + [False] * L
    elif fam == "distribuida":
        W = 2 * L
        nom, ctrl = ["basal"] * 200 + ["inducción"] * W, [True] * (200 + W)
        for k in rng.choice(np.arange(200, 200 + W), size=L, replace=False):
            ctrl[k] = False
    elif fam == "intermitente":
        W = 2 * L
        nom, ctrl = ["basal"] * 200 + ["inducción"] * W, [True] * (200 + W)
        k, p = 200, 0
        while k < 200 + W and p < L:
            b = min(25, L - p)
            for t in range(k, min(k + b, 200 + W)):
                ctrl[t] = False
            p += b
            k += b + 25
    elif fam == "cronica_difusa":
        W = 2 * L
        nom = ["basal"] * 200 + ["inducción"] * W
        ctrl = [True] * 200 + [rng.random() >= 0.30 for _ in range(W)]
    nom += ["tratamiento"] * 200 + ["post"] * W_CLEAN
    ctrl += [True] * (200 + W_CLEAN)
    return _seg(nom, ctrl)


def _lado(res_v1, res_cl, emit):
    emit("\n" + "=" * 78)
    emit(f"TABLA COMPARATIVA — medida-v1 vs medida-limpia (W_clean={W_CLEAN}), por familia")
    emit("=" * 78)
    emit(f"{'familia':<15}| {'null OFF':^13}| {'DISOC full':^13}| {'sel row':^13}| {'lew row':^13}")
    emit(f"{'':15}| {'v1':>5} {'limpia':>6}| {'v1':>5} {'limpia':>6}| {'v1':>5} {'limpia':>6}| {'v1':>5} {'limpia':>6}")
    for fam in FAMILIAS:
        v, c = res_v1[fam], res_cl[fam]
        emit(f"{fam:<15}| {('OFF' if v['null_off'] else 'NO'):>5} {('OFF' if c['null_off'] else 'NO'):>6}"
             f"| {v['full']:>5.0%} {c['full']:>6.0%}| {v['sel']:>5.0%} {c['sel']:>6.0%}| {v['lew']:>5.0%} {c['lew']:>6.0%}")
    emit("\n  rumiación (inert / ampl-b / eros-c / noColap) y superaditivo L=60-120 en las secciones de detalle.")


def main():
    lineas = []

    def emit(s):
        print(s)
        lineas.append(s)
    emit("=" * 78)
    emit(f"M2b · CARACTERIZACIÓN CON VENTANA DE MEDIDA LIMPIA (W_clean={W_CLEAN})")
    emit("Motor congelado v2.0-mechanism-frozen (src/motor intacto). Semillas 0-99; 100-199 INTACTAS.")
    emit("W_clean derivado del t_rec del agente SANO (más lento: distribuida R, 373) + 50% margen.")
    emit("Recuperación asimétrica del motor: C rápido (limpio a 200) / R lento (~373).")
    emit("=" * 78)

    buf_v1 = []
    emit("\n########## MEDIDA-v1 (referencia) ##########")
    res_v1 = caracteriza(pheno_phases, trat_phases, buf_v1.append)
    lineas.extend(buf_v1)

    buf_cl = []
    emit("\n########## MEDIDA-LIMPIA (W_clean=600) ##########")
    res_cl = caracteriza(pheno_limpia, trat_limpia, buf_cl.append)
    lineas.extend(buf_cl)

    _lado(res_v1, res_cl, emit)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    emit(f"\n>> guardado en {OUT}")


if __name__ == "__main__":
    main()
