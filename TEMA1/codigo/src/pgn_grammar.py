"""Gramatica PGN basada en la seccion 18 del estandar (Edwards, 1994) para Lark LALR(1)."""

from pathlib import Path

PGN_GRAMMAR: str = r"""// Gramatica PGN con variantes recursivas y tokens lexicos SAN y NAG (Lark / LALR(1))
start: game*

game: tag_section movetext

tag_section: tag_pair*
tag_pair: LBRACKET TAG_NAME TAG_VALUE RBRACKET

movetext: element* termination

element: MOVE_NUM      -> move_num
       | SAN           -> san_move
       | NAG           -> nag
       | variation     -> variation_elem

variation: LPAREN element* RPAREN

termination: TERMINATION

LBRACKET: "["
RBRACKET: "]"
LPAREN: "("
RPAREN: ")"

TAG_NAME: /[A-Za-z][A-Za-z0-9_]*/
TAG_VALUE: /"([^"\\]|\\.)*"/

TERMINATION: /(1-0|0-1|1\/2-1\/2|\*)/
MOVE_NUM: /[1-9][0-9]*(\.\.\.|\.)/
NAG: /\$[0-9]+/
SAN: /(O-O-O|O-O|[KQRBN][a-h]?[1-8]?x?[a-h][1-8]|[a-h]x[a-h][18]=[QRBN]|[a-h]x[a-h][2-7]|[a-h][18]=[QRBN]|[a-h][2-7])[+#]?/

COMMENT_BRACE: /\{[^}]*\}/
COMMENT_LINE: /;[^\n]*/

%import common.WS
%ignore WS
%ignore COMMENT_BRACE
%ignore COMMENT_LINE
"""


def exportar_gramatica_pgn(destino: Path | str = Path("gramaticas/pgn.lark")) -> Path:
    """Exporta la gramatica PGN a un archivo .lark."""
    ruta = Path(destino)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(PGN_GRAMMAR, encoding="utf-8")
    return ruta


if __name__ == "__main__":
    salida = exportar_gramatica_pgn()
    print(f"Gramatica PGN exportada en: {salida}")
