"""Generador programatico de la gramatica estricta de FEN (17 reglas de conteo)."""

from pathlib import Path


def generar_reglas_conteo() -> list[str]:
    """Genera las 17 producciones <c8>..<c0> y <d7>..<d0> para filas FEN.

    Garantiza sintacticamente que cada fila sume exactamente 8 casillas
    y que nunca aparezcan dos digitos adyacentes.
    """
    reglas: list[str] = ["fila: c8"]

    for r in range(8, 0, -1):
        alternativas = [f"PIECE c{r - 1}"]
        for k in range(1, r + 1):
            alternativas.append(f"D{k} d{r - k}")
        reglas.append(f"c{r}: " + " | ".join(alternativas))
    reglas.append("c0:")

    for r in range(7, 0, -1):
        reglas.append(f"d{r}: PIECE c{r - 1}")
    reglas.append("d0:")

    return reglas


def construir_gramatica_fen() -> str:
    """Construye la gramatica completa de FEN en sintaxis Lark (LALR(1))."""
    conteo = "\n".join(generar_reglas_conteo())
    return f"""// Gramatica estricta de FEN con 17 reglas de conteo (Lark / LALR(1))
start: fen

fen: colocacion SPACE turno SPACE enroques SPACE al_paso SPACE medio_mov SPACE num_jugada

colocacion: fila SLASH fila SLASH fila SLASH fila SLASH fila SLASH fila SLASH fila SLASH fila

{conteo}

turno: TURN
enroques: CASTLING
al_paso: EN_PASSANT
medio_mov: HALFMOVE
num_jugada: FULLMOVE

SPACE: " "
SLASH: "/"
PIECE: /[PNBRQKpnbrqk]/
D1: "1"
D2: "2"
D3: "3"
D4: "4"
D5: "5"
D6: "6"
D7: "7"
D8: "8"
TURN: /[wb]/
CASTLING: /(-|KQ?k?q?|Qk?q?|kq?|q)/
EN_PASSANT: /(-|[a-h][36])/
HALFMOVE: /(0|[1-9][0-9]*)/
FULLMOVE: /[1-9][0-9]*/
"""


FEN_GRAMMAR: str = construir_gramatica_fen()


def exportar_gramatica_fen(destino: Path | str = Path("gramaticas/fen.lark")) -> Path:
    """Exporta la gramatica FEN generada a un archivo .lark."""
    ruta = Path(destino)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(FEN_GRAMMAR, encoding="utf-8")
    return ruta


if __name__ == "__main__":
    salida = exportar_gramatica_fen()
    print(f"Gramatica FEN exportada en: {salida}")
