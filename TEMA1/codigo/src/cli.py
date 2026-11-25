"""Interfaz de linea de comandos para validar registros FEN y archivos PGN.

Codigos de salida:
  0 -> Valido en sintaxis y semantica.
  1 -> Valido en sintaxis, con hallazgos semanticos.
  2 -> Error de sintaxis, de lectura de archivo o de uso.
"""

import argparse
import sys
from pathlib import Path

from lark import UnexpectedInput

from src.fen_parser import parse_fen, validar_fen
from src.pgn_parser import parse_pgn, validar_pgn


def _cmd_fen(entrada: str) -> int:
    try:
        registro = parse_fen(entrada)
    except UnexpectedInput as exc:
        print(f"Error de sintaxis en FEN (linea {exc.line}, columna {exc.column}): {exc}", file=sys.stderr)
        return 2

    print("FEN valido en sintaxis")
    print(f"colocacion : {registro.colocacion}")
    print(f"turno      : {registro.turno}")
    print(f"enroques   : {registro.enroques}")
    print(f"al paso    : {registro.al_paso}")
    print(f"medias     : {registro.medias}")
    print(f"jugada     : {registro.jugada}")

    errores = validar_fen(registro)
    if not errores:
        print("Sin hallazgos semanticos")
        return 0

    print("Hallazgos semanticos:")
    for err in errores:
        print(f"  - {err}")
    return 1


def _cmd_pgn(ruta_str: str) -> int:
    ruta = Path(ruta_str)
    try:
        contenido = ruta.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"Error al leer archivo PGN: {exc}", file=sys.stderr)
        return 2

    try:
        partidas = parse_pgn(contenido)
    except UnexpectedInput as exc:
        print(f"Error de sintaxis en PGN (linea {exc.line}, columna {exc.column}): {exc}", file=sys.stderr)
        return 2

    print(f"PGN valido en sintaxis: {len(partidas)} partida(s)")
    for idx, partida in enumerate(partidas, start=1):
        n_san = partida.contar_jugadas_san(incluir_variantes=False)
        print(
            f"  partida {idx}: {n_san} jugadas SAN, resultado {partida.terminacion}, {len(partida.etiquetas)} etiquetas"
        )

    errores = validar_pgn(partidas)
    if not errores:
        print("Sin hallazgos semanticos")
        return 0

    print("Hallazgos semanticos:")
    for err in errores:
        print(f"  - {err}")
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m src.cli",
        description="Validador sintactico y semantico de FEN y PGN (Tema 1 - Planteamiento 13).",
    )
    sub = parser.add_subparsers(dest="comando", required=True)

    p_fen = sub.add_parser("fen", help="Valida una cadena FEN.")
    p_fen.add_argument("cadena", help="Cadena FEN entre comillas.")

    p_pgn = sub.add_parser("pgn", help="Valida un archivo PGN.")
    p_pgn.add_argument("archivo", help="Ruta al archivo .pgn.")

    args = parser.parse_args(argv)
    if args.comando == "fen":
        return _cmd_fen(args.cadena)
    if args.comando == "pgn":
        return _cmd_pgn(args.archivo)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
