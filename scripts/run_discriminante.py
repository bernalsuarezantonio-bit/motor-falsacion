"""
Entrypoint · matriz discriminante ON/OFF (salida primaria).

Calcula la matriz realizada (mecanismo × dimensión), la clasifica con la banda
muerta del preregistro, la compara con `EXPECTED_ONOFF` e imprime la tabla.
Guarda el resultado en `outputs/matriz_discriminante.txt`.

Uso:  python scripts/run_discriminante.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from motor import prereg  # noqa: E402

OUT = os.path.join(ROOT, "outputs", "matriz_discriminante.txt")


def _marca(dim, valor):
    cls = prereg.clasifica(dim, valor)
    simbolo = {"on": "ON ", "off": " . ", "ambigua": " ? "}[cls]
    return f"{valor:.2f}{simbolo}"


def render():
    M = prereg.matriz_realizada()
    dims = prereg.DIMENSIONES
    lineas = []
    cab = f"{'mecanismo':<11}" + "".join(f"{d:>16}" for d in dims)
    lineas.append(cab)
    lineas.append("-" * len(cab))
    for mech, fila in M.items():
        lineas.append(f"{mech:<11}" + "".join(f"{_marca(d, fila[d]):>16}" for d in dims))
    ok, detalle = prereg.comparar_matriz()
    lineas.append("")
    lineas.append("Bandas (off_max, on_min) por dimensión: "
                  + ", ".join(f"{d}={prereg.THRESHOLDS[d]}" for d in dims))
    lineas.append("Símbolos: 'ON'=ON · ' . '=OFF · ' ? '=ambigua (solo celdas "
                  "preregistradas se evalúan)")
    lineas.append(f"Coincide con preregistro: {'SÍ' if ok else 'NO'}")
    if not ok:
        for d in detalle:
            lineas.append(f"  - {d}")
    return "\n".join(lineas)


def main():
    texto = render()
    print(texto)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(texto + "\n")
    print(f"\nTabla guardada en {OUT}")


if __name__ == "__main__":
    main()
