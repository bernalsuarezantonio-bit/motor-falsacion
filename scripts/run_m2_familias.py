"""
M2 · Caracterización por FAMILIA DE MUNDO sobre el motor congelado
(tag `v2.0-mechanism-frozen`).

REGLA DURA (freeze de mecanismo, etapa 1): NADA de `src/motor` se toca. Las
familias de mundo son generadores EXTERNOS (schedules de controlabilidad por paso,
que se pasan como el argumento `phases` de `loop.run`). El barrido de
parámetros-molestia monkeypatchea en runtime el coste de la política (`loop.p_control`
/ `loop.p_reward`) y las dosis de tratamiento, restaurando siempre. `git diff
v2.0-mechanism-frozen -- src/motor/` debe seguir vacío.

Familias (misma MASA de insulto salvo crónica; ventana de medida = 'prueba'):
  - control       : bloque incontrolable contiguo (clásico).
  - distribuida   : misma masa de eventos incontrolables en posiciones aleatorias.
  - intermitente  : rachas cortas de incontrolabilidad separadas por recuperación.
  - cronica_difusa: 30% incontrolable SOSTENIDO en todo el run (incl. la ventana de
                    medida): éxito efectivo degradado, sin ventana limpia. [medida-v1]

Umbrales (80/90%) DESCRIPTIVOS, no criterios de paso (se fijan en el preregistro
tras M3). Semillas 0-99 exploratorias; 100-199 INTACTAS.

Uso:  python scripts/run_m2_familias.py   ->  imprime y guarda outputs/m2_familias.txt
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

import numpy as np                                    # noqa: E402
from motor import loop, measure, prereg, tratamientos  # noqa: E402

FAMILIAS = ["control", "distribuida", "intermitente", "cronica_difusa"]
OUT = os.path.join(ROOT, "outputs", "m2_familias.txt")


# ── generadores de mundo (EXTERNOS al motor) ─────────────────────────────────
def _seg(nombres, ctrl):
    """Agrupa pasos consecutivos con mismo (nombre, controllable) en segmentos
    (name, n, controllable) para el argumento `phases` de loop.run."""
    ph, i, n = [], 0, len(nombres)
    while i < n:
        j = i
        while j < n and nombres[j] == nombres[i] and ctrl[j] == ctrl[i]:
            j += 1
        ph.append((nombres[i], j - i, bool(ctrl[i])))
        i = j
    return ph


def pheno_phases(fam, seed_mundo, L=200):
    """basal(200,limpio) + inducción(fam) + prueba(200). [medida-v1: crónica degrada
    también la prueba]. La masa de insulto = L salvo crónica (tasa sostenida)."""
    rng = np.random.default_rng(seed_mundo)
    if fam == "control":
        nom = ["basal"] * 200 + ["inducción"] * L + ["prueba"] * 200
        ctrl = [True] * len(nom)
        for k in range(200, 200 + L):
            ctrl[k] = False
    elif fam == "distribuida":
        W = 2 * L
        nom = ["basal"] * 200 + ["inducción"] * W + ["prueba"] * 200
        ctrl = [True] * len(nom)
        for k in rng.choice(np.arange(200, 200 + W), size=L, replace=False):
            ctrl[k] = False
    elif fam == "intermitente":
        W = 2 * L
        nom = ["basal"] * 200 + ["inducción"] * W + ["prueba"] * 200
        ctrl = [True] * len(nom)
        k, puestos = 200, 0
        while k < 200 + W and puestos < L:
            b = min(25, L - puestos)
            for t in range(k, min(k + b, 200 + W)):
                ctrl[t] = False
            puestos += b
            k += b + 25
    elif fam == "cronica_difusa":
        tot = 200 + 2 * L + 200
        nom = ["basal"] * 200 + ["inducción"] * (2 * L) + ["prueba"] * 200
        ctrl = [rng.random() >= 0.30 for _ in range(tot)]
    return _seg(nom, ctrl)


def trat_phases(fam, seed_mundo, L=200):
    """basal + inducción(fam) + tratamiento(200) + post(200,limpio). La familia
    modela SOLO la instalación del déficit; tratamiento+post estándar y LIMPIOS."""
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
        k, puestos = 200, 0
        while k < 200 + W and puestos < L:
            b = min(25, L - puestos)
            for t in range(k, min(k + b, 200 + W)):
                ctrl[t] = False
            puestos += b
            k += b + 25
    elif fam == "cronica_difusa":
        W = 2 * L
        nom = ["basal"] * 200 + ["inducción"] * W
        ctrl = [rng.random() >= 0.30 for _ in range(200 + W)]
    nom += ["tratamiento"] * 200 + ["post"] * 200
    ctrl += [True] * 400
    return _seg(nom, ctrl)


def set_cost(c):
    """Override en runtime del coste de política (fuentes intactas)."""
    loop.p_control = lambda st, d, cost=c: 1.0 / (1.0 + np.exp(-8.0 * (st["C"][d] - cost)))
    loop.p_reward = lambda st, cost=c: 1.0 / (1.0 + np.exp(-8.0 * (st["R"] - cost)))


# ── parámetros del barrido ───────────────────────────────────────────────────
RANGOS = {"lr": (0.05, 0.12), "cost": (0.30, 0.50), "slope": (0.12, 0.25),
          "g": (0.60, 1.00), "beta": (0.55, 0.85), "r": (0.30, 0.80),
          "FORZAR": (0.70, 0.90), "PREMIO_EXTRA": (0.80, 1.60)}
SW = (0, 1, 2)
N = 40
SEEDS_PUNTO = range(6)
ALLC = [("basal", 200, True), ("inducción", 200, True), ("prueba", 200, True)]


def _rec(mech, tipo, fam, par, phases_fn):
    kw = dict(tratamientos.RUN_KWARGS.get(mech, {}))
    cb = tratamientos._callback(tipo)
    vals = []
    for s in SW:
        L = loop.run(mech, seed=s, phases=phases_fn(fam, 1000 + s), on_phase_start=cb, **par, **kw)
        vals.append(float(L["act"][L["phase"] == "post"].mean()))
    return float(np.mean(vals))


def caracteriza(pheno_fn, trat_fn, emit):
    """Corre el cuadro M2 completo con un par de generadores (pheno, trat) dados.
    `emit(str)` recoge las líneas del reporte. Devuelve dict de resultados."""
    DIM = prereg.DIMENSIONES
    res = {}

    # 1) matriz + 2) doble disociación (punto, semillas 0-5)
    for fam in FAMILIAS:
        emit(f"\n----- {fam} -----")
        emit("  matriz mecanismo x dimensión (media semillas 0-5):")
        emit(f"    {'mech':<10}" + "".join(f"{d[:5]:>8}" for d in DIM) + "   firma vs prereg")
        matz = {}
        for mech in prereg.EXPECTED_ONOFF:
            kw = prereg.RUN_KWARGS.get(mech, {})
            accs = [measure.phenotype(loop.run(mech, seed=s, phases=pheno_fn(fam, 1000 + s), **kw))
                    for s in SEEDS_PUNTO]
            fila = {d: float(np.mean([a["dimensiones"][d] for a in accs])) for d in DIM}
            matz[mech] = fila
            exp = prereg.EXPECTED_ONOFF[mech]
            rompe = [d for d in exp if prereg.clasifica(d, fila[d]) != exp[d]]
            emit(f"    {mech:<10}" + "".join(f"{fila[d]:>8.2f}" for d in DIM)
                 + f"   {'OK' if not rompe else 'ROMPE ' + ','.join(rompe)}")
        M = [[_rec(m, t, fam, {}, trat_fn) for t in tratamientos.TRATAMIENTOS]
             for m in tratamientos.MECANISMOS]
        fil = [M[i][i] > max(M[i][j] for j in range(3) if j != i) for i in range(3)]
        emit("  doble disociación (punto): "
             + " ".join(f"{tratamientos.MECANISMOS[i]}={'OK' if fil[i] else 'NO'}" for i in range(3))
             + f"  FULL={'SI' if all(fil) else 'NO'}")
        res.setdefault(fam, {})["null_off"] = all(
            prereg.clasifica(d, matz["null"][d]) == "off" for d in DIM)

    # 3) barrido: robustez disociación + re-validación de rumiación
    emit("\n" + "=" * 78)
    emit(f"BARRIDO parámetros-molestia (N={N} configs, semillas {SW}):")
    emit("=" * 78)
    emit(f"{'familia':<15}{'DISOCfull':>10}{'sel':>6}{'lew':>6}{'beck':>6}"
         f" | {'inert':>7}{'ampl.b':>8}{'eros.c':>8}{'noColap':>8}")
    loc = []
    for fam in FAMILIAS:
        rng = np.random.default_rng(2024)
        c = {k: 0 for k in ["full", "sel", "lew", "beck", "inert", "b", "cc", "nocol"]}
        fb = []
        orig = (tratamientos.FORZAR, tratamientos.PREMIO_EXTRA, loop.p_control, loop.p_reward)
        try:
            for _ in range(N):
                cf = {k: float(rng.uniform(*RANGOS[k])) for k in RANGOS}
                set_cost(cf["cost"])
                tratamientos.FORZAR, tratamientos.PREMIO_EXTRA = cf["FORZAR"], cf["PREMIO_EXTRA"]
                par = {"lr": cf["lr"], "g": cf["g"], "beta": cf["beta"],
                       "slope": cf["slope"], "r": cf["r"]}
                M = [[_rec(m, t, fam, par, trat_fn) for t in tratamientos.TRATAMIENTOS]
                     for m in tratamientos.MECANISMOS]
                fil = [M[i][i] > max(M[i][j] for j in range(3) if j != i) for i in range(3)]
                c["full"] += all(fil); c["sel"] += fil[0]; c["lew"] += fil[1]; c["beck"] += fil[2]
                php = [pheno_fn(fam, 1000 + s) for s in SW]

                def phe(mech, **kw):
                    return [measure.phenotype(loop.run(mech, seed=s, phases=php[i], **par, **kw))
                            for i, s in enumerate(SW)]
                sp, rp = phe("seligman"), phe("rumiacion")
                se = np.mean([a["prueba"] for a in sp]); re = np.mean([a["prueba"] for a in rp])
                sd = np.mean([a["dimensiones"]["desesperanza"] for a in sp])
                rd = np.mean([a["dimensiones"]["desesperanza"] for a in rp])
                rc = np.mean([a["C_final"] for a in rp])
                rn = np.mean([measure.phenotype(loop.run("rumiacion", seed=s, phases=ALLC, **par))["prueba"] for s in SW])
                nn = np.mean([measure.phenotype(loop.run("null", seed=s, phases=ALLC, **par))["prueba"] for s in SW])
                c["inert"] += abs(rn - nn) < 0.05
                c["b"] += re > se
                c["cc"] += rd < sd
                c["nocol"] += rc > 0.10
                if not (re > se):
                    fb.append(cf)
        finally:
            tratamientos.FORZAR, tratamientos.PREMIO_EXTRA, loop.p_control, loop.p_reward = orig
        emit(f"{fam:<15}{c['full']/N:>10.0%}{c['sel']/N:>6.0%}{c['lew']/N:>6.0%}{c['beck']/N:>6.0%}"
             f" | {c['inert']/N:>7.0%}{c['b']/N:>8.0%}{c['cc']/N:>8.0%}{c['nocol']/N:>8.0%}")
        res[fam].update({"full": c["full"]/N, "sel": c["sel"]/N, "lew": c["lew"]/N,
                         "beck": c["beck"]/N, "inert": c["inert"]/N, "b": c["b"]/N,
                         "cc": c["cc"]/N, "nocol": c["nocol"]/N})
        if c["b"]/N < 0.90 and fb:
            med = {k: np.median([f[k] for f in fb]) for k in RANGOS}
            loc.append(f"  <90% {fam}.ampl-b ({c['b']/N:.0%}, {len(fb)} fallos): "
                       f"región r={med['r']:.2f} cost={med['cost']:.2f} g={med['g']:.2f}")
    emit("  b=rum_eng>sel_eng · c=rum_des<sel_des · noColap=rum_C_final>0.10 "
         "(guardián directo del runaway erosión→inhibición)")
    for line in loc:
        emit(line)

    # 4) margen superaditivo L=60-120 (solo medir)
    emit("\n" + "=" * 78)
    emit("MARGEN SUPERADITIVO (desesperanza) por familia y L — SOLO MEDIR:")
    emit("=" * 78)
    emit(f"{'familia':<15}" + "".join(f"{'L=' + str(L):>9}" for L in [60, 80, 100, 120]))

    def desf(mech, fam, L, **kw):
        return float(np.mean([measure.phenotype(loop.run(mech, seed=s, phases=pheno_fn(fam, 1000 + s, L), **kw))
                              ["dimensiones"]["desesperanza"] for s in SEEDS_PUNTO]))
    for fam in FAMILIAS:
        mg = []
        for L in [60, 80, 100, 120]:
            n = desf("null", fam, L); r = desf("rumiacion", fam, L)
            b = desf("beck", fam, L, estresor=True, beta=0.4)
            q = desf("beck+rumiacion", fam, L, estresor=True, beta=0.4)
            mg.append((q - n) - ((b - n) + (r - n)))
        emit(f"{fam:<15}" + "".join(f"{m:>+9.3f}" for m in mg))
        res[fam]["superad"] = mg
    return res


def main():
    lineas = []

    def emit(s):
        print(s)
        lineas.append(s)
    emit("=" * 78)
    emit("M2 · CARACTERIZACIÓN POR FAMILIA (motor congelado v2.0-mechanism-frozen) [MEDIDA-v1]")
    emit("Semillas exploratorias (world-seed 1000+s, s<6 punto / 0-2 sweep); 100-199 INTACTAS.")
    emit("Umbrales DESCRIPTIVOS, no criterios de paso. src/motor NO tocado.")
    emit("=" * 78)
    caracteriza(pheno_phases, trat_phases, emit)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    emit(f"\n>> guardado en {OUT}")


if __name__ == "__main__":
    main()
