"""Visualizacion 3D de la trayectoria de una mision AERIX.

Uso:
    python visualizar.py ..\\escenario_A.dsl
    python visualizar.py ..\\escenario_A.dsl --salida trayectoria.png
    python visualizar.py ..\\escenario_A.dsl --animar trayectoria.gif
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "interprete"))

from evaluador import ErrorEjecucion, Evaluador  # noqa: E402
from lexer import ErrorLexico  # noqa: E402
from parser import ErrorSintactico, parsear  # noqa: E402


def cargar(archivo: Path):
    fuente = archivo.read_text(encoding="utf-8-sig")
    mision = parsear(fuente, archivo.name)
    simulador = Evaluador().ejecutar(mision)
    return mision, simulador


def crear_figura(mision, simulador):
    historial = simulador.historial
    xs = [punto["x"] for punto in historial]
    ys = [punto["y"] for punto in historial]
    zs = [punto["z"] for punto in historial]
    baterias = [punto["bateria"] for punto in historial]

    figura = plt.figure(figsize=(10, 7))
    ejes = figura.add_subplot(projection="3d")

    ejes.plot(xs, ys, zs, color="0.55", linewidth=1.2, zorder=1)

    dispersion = ejes.scatter(
        xs,
        ys,
        zs,
        c=baterias,
        cmap="viridis",
        s=24,
        depthshade=False,
        zorder=2,
    )
    figura.colorbar(dispersion, ax=ejes, shrink=0.6, pad=0.1, label="Bateria (%)")

    ejes.scatter(
        [xs[0]], [ys[0]], [zs[0]],
        marker="o", s=120, color="tab:green", label="Inicio", zorder=3,
    )
    ejes.scatter(
        [xs[-1]], [ys[-1]], [zs[-1]],
        marker="s", s=100, color="tab:red", label="Fin", zorder=3,
    )

    if simulador.obstaculos:
        ox, oy, oz = zip(*simulador.obstaculos)
        ejes.scatter(
            ox, oy, oz,
            marker="X", s=160, color="crimson", label="Obstaculos", zorder=4,
        )

    ejes.set_xlabel("x (m)")
    ejes.set_ylabel("y (m)")
    ejes.set_zlabel("altitud (m)")
    ejes.set_title(f"AERIX - {mision.nombre}")
    ejes.legend(loc="upper left")
    ejes.view_init(elev=24, azim=-62)

    # Proporcion real de los ejes; si el vuelo es recto se abre el eje y
    # para que la vista no colapse en una linea.
    rango_x = max(xs) - min(xs) or 1.0
    rango_y = max(ys) - min(ys)
    rango_z = max(zs) - min(zs) or 1.0
    if rango_y < 1e-9:
        rango_y = 10.0
        ejes.set_ylim(-5.0, 5.0)
        ejes.set_yticks([-5.0, 0.0, 5.0])
    ejes.set_box_aspect((rango_x, rango_y, max(rango_z, 4.0)))

    figura.tight_layout()
    return figura, ejes


def animar(figura, ejes, salida: Path) -> None:
    def actualizar(cuadro: int):
        ejes.view_init(elev=24, azim=cuadro)
        return ()

    animacion = FuncAnimation(
        figura,
        actualizar,
        frames=range(-180, 180, 12),
        interval=100,
        blit=False,
    )
    animacion.save(salida, writer=PillowWriter(fps=10), dpi=90)


def main() -> int:
    analizador = argparse.ArgumentParser(
        description="Genera una vista 3D de la trayectoria de una mision AERIX."
    )
    analizador.add_argument("archivo", help="archivo .dsl a visualizar")
    analizador.add_argument(
        "--salida", default="trayectoria.png", help="archivo de imagen de salida"
    )
    analizador.add_argument(
        "--animar", metavar="GIF", help="genera un GIF con la camara girando"
    )
    opciones = analizador.parse_args()

    ruta = Path(opciones.archivo)
    if not ruta.exists():
        print(f"No existe el archivo '{ruta}'")
        return 1

    try:
        mision, simulador = cargar(ruta)
    except (ErrorLexico, ErrorSintactico, ErrorEjecucion) as error:
        print(error)
        return 1

    figura, ejes = crear_figura(mision, simulador)

    destino = Path(opciones.salida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    figura.savefig(destino, dpi=160)
    print(f"Imagen guardada en {destino}")

    if opciones.animar:
        gif = Path(opciones.animar)
        gif.parent.mkdir(parents=True, exist_ok=True)
        animar(figura, ejes, gif)
        print(f"Animacion guardada en {gif}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
