"""
Entrypoint · doble disociación por tratamiento (patrón oro).

Corre tratamiento × mecanismo y muestra la matriz de recuperación (engagement en
la fase 'post'). La predicción fuerte es la DIAGONAL: cada mecanismo recupera con
su tratamiento EMPAREJADO por encima de los cruzados. Guarda la matriz en
`outputs/matriz_tratamientos.txt`.

Uso:  python scripts/run_tratamientos.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from motor import tratamientos  # noqa: E402

OUT = os.path.join(ROOT, "outputs", "matriz_tratamientos.txt")


def render():
    M, mecs, trats = tratamientos.matriz_recuperacion()
    lineas = []
    etiqueta = "mec / trat"
    cab = f"{etiqueta:<12}" + "".join(f"{t:>10}" for t in trats)
    lineas.append(cab)
    lineas.append("-" * len(cab))
    for i, m in enumerate(mecs):
        fila = "".join(f"{M[i][j]:>9.2f}" + ("*" if j == i else " ") for j in range(len(trats)))
        lineas.append(f"{m:<12}{fila}")
    lineas.append("")
    lineas.append("Recuperación = engagement medio en la fase 'post' (sin intervención).")
    lineas.append("* = tratamiento emparejado (diagonal). Predicción: diagonal > cruzados.")
    todo_ok = True
    for i, m in enumerate(mecs):
        diag = M[i][i]
        cruz = [M[i][j] for j in range(len(trats)) if j != i]
        ok = diag > max(cruz) + 0.05
        todo_ok = todo_ok and ok
        lineas.append(f"  {m:<10} emparejado={diag:.2f}  cruzados={[round(c, 2) for c in cruz]}  "
                      f"margen={diag - max(cruz):+.2f}  {'OK' if ok else 'FALLA'}")
    lineas.append("")
    lineas.append(f"DOBLE DISOCIACIÓN (diagonal domina en todos): {'SÍ' if todo_ok else 'NO'}")
    return "\n".join(lineas)


def main():
    texto = render()
    print(texto)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(texto + "\n")
    print(f"\nMatriz guardada en {OUT}")


if __name__ == "__main__":
    main()
