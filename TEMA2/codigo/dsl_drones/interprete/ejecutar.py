"""Punto de entrada del interprete de AERIX.

Uso:
    python ejecutar.py escenario_A.dsl
    python ejecutar.py escenario_B.dsl --arbol
    python ejecutar.py escenario_A.dsl --sin-trayectoria --salida out.txt
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ast_nodos import dibujar_arbol
from evaluador import ErrorEjecucion, Evaluador
from lexer import ErrorLexico
from parser import ErrorSintactico, parsear


def construir_salida(mision, simulador, mostrar_trayectoria: bool, mostrar_arbol: bool) -> str:
    lineas: list[str] = []

    lineas.append("=" * 68)
    lineas.append("AERIX - ejecucion de mision")
    lineas.append("=" * 68)
    lineas.append(f"Mision          : {mision.nombre}")
    lineas.append(f"Sentencias      : {len(mision.cuerpo)}")
    lineas.append("")

    lineas.append(f"Bitacora ({len(simulador.bitacora)} eventos):")
    for indice, evento in enumerate(simulador.bitacora, 1):
        lineas.append(f"  {indice:2d}. {evento}")
    lineas.append("")

    estado = simulador.estado_final()
    lineas.append("Estado final:")
    lineas.append(f"  posicion      : ({estado['x']:.2f}, {estado['y']:.2f}, {estado['z']:.2f}) m")
    lineas.append(f"  orientacion   : {estado['yaw']:.2f} grados")
    lineas.append(f"  bateria       : {estado['bateria']:.2f} %")
    lineas.append(f"  temperatura   : {estado['temperatura']:.2f} C")
    lineas.append(f"  tiempo        : {estado['tiempo']:.2f} s")
    lineas.append(f"  motores       : {'armados' if estado['armado'] else 'desarmados'}")
    lineas.append(f"  carga util    : {'liberada' if estado['carga_liberada'] else 'no liberada'}")
    lineas.append("")

    lineas.append("Verificaciones:")
    lineas.append(f"  [{'OK' if not estado['armado'] else 'FALLA'}] motores desarmados al finalizar")
    lineas.append(f"  [{'OK' if estado['z'] == 0.0 else 'FALLA'}] altitud final en cero")
    lineas.append(f"  [{'OK' if 0.0 <= estado['bateria'] <= 100.0 else 'FALLA'}] bateria en rango")
    lineas.append("")

    if mostrar_trayectoria:
        lineas.append(f"Trayectoria ({len(simulador.historial)} puntos):")
        lineas.append(f"  {'t (s)':>7} {'x (m)':>9} {'y (m)':>9} {'z (m)':>9} {'bat %':>8}")
        for punto in simulador.historial:
            lineas.append(
                f"  {punto['t']:>7.2f} {punto['x']:>9.2f} {punto['y']:>9.2f} "
                f"{punto['z']:>9.2f} {punto['bateria']:>8.2f}"
            )
        lineas.append("")

    if mostrar_arbol:
        lineas.append("Arbol sintactico:")
        lineas.append(dibujar_arbol(mision))
        lineas.append("")

    return "\n".join(lineas)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    analizador = argparse.ArgumentParser(
        description="Interpreta un programa AERIX y simula la mision."
    )
    analizador.add_argument("archivo", help="archivo .dsl a ejecutar")
    analizador.add_argument("--arbol", action="store_true", help="incluye el arbol sintactico")
    analizador.add_argument(
        "--sin-trayectoria", action="store_true", help="omite la tabla de trayectoria"
    )
    analizador.add_argument("--salida", help="guarda el resultado en un archivo de texto")
    opciones = analizador.parse_args()

    ruta = Path(opciones.archivo)
    if not ruta.exists():
        print(f"No existe el archivo '{ruta}'")
        return 1

    fuente = ruta.read_text(encoding="utf-8-sig")

    try:
        mision = parsear(fuente, ruta.name)
    except (ErrorLexico, ErrorSintactico) as error:
        print(error)
        return 1

    try:
        simulador = Evaluador().ejecutar(mision)
    except ErrorEjecucion as error:
        print(error)
        return 1

    texto = construir_salida(
        mision,
        simulador,
        mostrar_trayectoria=not opciones.sin_trayectoria,
        mostrar_arbol=opciones.arbol,
    )

    print(texto)

    if opciones.salida:
        destino = Path(opciones.salida)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto + "\n", encoding="utf-8")
        print(f"Resultado guardado en {destino}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
