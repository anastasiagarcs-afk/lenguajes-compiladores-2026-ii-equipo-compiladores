"""Ejecuta las corridas principales y guarda los registros de evidencia en texto plano.

Uso desde la carpeta codigo/:
    python generar_evidencias.py
"""

import subprocess
import sys
from pathlib import Path


def correr(comando: list[str]) -> tuple[int, str]:
    proc = subprocess.run(
        comando,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    salida = proc.stdout
    if proc.stderr:
        salida += ("\n" if salida and not salida.endswith("\n") else "") + proc.stderr
    return proc.returncode, salida


def main() -> int:
    py = sys.executable
    carpeta_salida = Path("../evidencias") if Path("../evidencias").exists() else Path("evidencias_generadas")
    carpeta_salida.mkdir(parents=True, exist_ok=True)

    corridas = [
        (
            "01_pytest_43_pruebas.txt",
            "Suite completa de 43 pruebas automatizadas",
            [py, "-m", "pytest", "-v"],
        ),
        (
            "02_cli_fen_valido_1e4.txt",
            "CLI FEN valido (segundo ejemplo oficial del estandar)",
            [py, "-m", "src.cli", "fen", "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1"],
        ),
        (
            "03_cli_fen_error_semantico.txt",
            "CLI FEN valido en sintaxis pero con error semantico (al paso incoherente con turno)",
            [py, "-m", "src.cli", "fen", "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR w KQkq e3 0 1"],
        ),
        (
            "04_cli_fen_error_sintactico.txt",
            "CLI FEN invalido en sintaxis (digitos adyacentes 44)",
            [py, "-m", "src.cli", "fen", "rnbqkbnr/pppppppp/44/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"],
        ),
        (
            "05_cli_pgn_fischer.txt",
            "CLI PGN valido (partida Fischer vs. Spassky 1992)",
            [py, "-m", "src.cli", "pgn", "tests/fixtures/fischer.pgn"],
        ),
    ]

    for archivo, descripcion, cmd in corridas:
        codigo, salida = correr(cmd)
        contenido = (
            f"=== {descripcion} ===\n"
            f"$ {' '.join(cmd)}\n"
            f"Codigo de salida: {codigo}\n\n"
            f"{salida}"
        )
        destino = carpeta_salida / archivo
        destino.write_text(contenido, encoding="utf-8")
        print(f"[OK] {destino} (codigo de salida: {codigo})")

    print(f"\nEvidencias guardadas en: {carpeta_salida.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
