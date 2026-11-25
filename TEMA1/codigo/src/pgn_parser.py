"""Analizador sintactico (Lark LALR(1)), AST y validador semantico para PGN."""

from dataclasses import dataclass
from typing import Any, Union

from lark import Lark, Token, Transformer, UnexpectedInput

from src.fen_parser import parse_fen, validar_fen
from src.pgn_grammar import PGN_GRAMMAR

SEVEN_TAG_ROSTER: tuple[str, ...] = (
    "Event",
    "Site",
    "Date",
    "Round",
    "White",
    "Black",
    "Result",
)


@dataclass(frozen=True)
class TagPair:
    nombre: str
    valor: str


@dataclass(frozen=True)
class MoveNumNode:
    numero: int
    es_negra: bool


@dataclass(frozen=True)
class SanMoveNode:
    jugada: str


@dataclass(frozen=True)
class NagNode:
    codigo: int


@dataclass(frozen=True)
class RavNode:
    elementos: tuple["MovetextElement", ...]


MovetextElement = Union[MoveNumNode, SanMoveNode, NagNode, RavNode]


@dataclass(frozen=True)
class PgnGame:
    etiquetas: tuple[TagPair, ...]
    elementos: tuple[MovetextElement, ...]
    terminacion: str

    def contar_jugadas_san(self, incluir_variantes: bool = False) -> int:
        """Cuenta las jugadas SAN en la linea principal (o incluyendo variantes)."""
        def _contar(elems: tuple[MovetextElement, ...]) -> int:
            total = 0
            for el in elems:
                if isinstance(el, SanMoveNode):
                    total += 1
                elif incluir_variantes and isinstance(el, RavNode):
                    total += _contar(el.elementos)
            return total

        return _contar(self.elementos)


class _PgnTransformer(Transformer):
    """Construye el AST tipado de partidas PGN a partir del arbol de Lark."""

    def tag_pair(self, items: list[Any]) -> TagPair:
        tokens = [x for x in items if isinstance(x, Token) and x.type in ("TAG_NAME", "TAG_VALUE")]
        nombre = str(tokens[0])
        bruto = str(tokens[1])[1:-1]
        valor = bruto.replace('\\"', '"').replace("\\\\", "\\")
        return TagPair(nombre=nombre, valor=valor)

    def tag_section(self, items: list[Any]) -> tuple[TagPair, ...]:
        return tuple(items)

    def move_num(self, items: list[Any]) -> MoveNumNode:
        texto = str(items[0])
        es_negra = texto.endswith("...")
        numero = int(texto.rstrip("."))
        return MoveNumNode(numero=numero, es_negra=es_negra)

    def san_move(self, items: list[Any]) -> SanMoveNode:
        return SanMoveNode(jugada=str(items[0]))

    def nag(self, items: list[Any]) -> NagNode:
        return NagNode(codigo=int(str(items[0])[1:]))

    def variation(self, items: list[Any]) -> RavNode:
        elems = [x for x in items if not isinstance(x, Token)]
        return RavNode(elementos=tuple(elems))

    def variation_elem(self, items: list[Any]) -> RavNode:
        return items[0]

    def termination(self, items: list[Any]) -> str:
        return str(items[0])

    def movetext(self, items: list[Any]) -> tuple[tuple[MovetextElement, ...], str]:
        terminacion = items[-1]
        elementos = tuple(items[:-1])
        return elementos, terminacion

    def game(self, items: list[Any]) -> PgnGame:
        etiquetas = items[0]
        elementos, terminacion = items[1]
        return PgnGame(etiquetas=etiquetas, elementos=elementos, terminacion=terminacion)

    def start(self, items: list[Any]) -> list[PgnGame]:
        return list(items)


_PGN_PARSER = Lark(PGN_GRAMMAR, parser="lalr", start="start")


def parse_pgn(texto: str) -> list[PgnGame]:
    """Analiza sintacticamente una base PGN con Lark LALR(1) y devuelve la lista de partidas."""
    arbol = _PGN_PARSER.parse(texto)
    return _PgnTransformer().transform(arbol)


def _validar_nags(elementos: tuple[MovetextElement, ...], idx_partida: int, errores: list[str]) -> None:
    """Recorre recursivamente elementos y variantes comprobando que todo NAG este en 0..255."""
    for el in elementos:
        if isinstance(el, NagNode):
            if not (0 <= el.codigo <= 255):
                errores.append(
                    f"Partida {idx_partida}: NAG ${el.codigo} fuera del rango valido (0-255)."
                )
        elif isinstance(el, RavNode):
            _validar_nags(el.elementos, idx_partida, errores)


def validar_pgn(partidas: list[PgnGame]) -> list[str]:
    """Ejecuta las validaciones semanticas sobre una lista de partidas PGN."""
    errores: list[str] = []

    for idx, partida in enumerate(partidas, start=1):
        vistas: set[str] = set()
        mapa_tags: dict[str, str] = {}
        for tag in partida.etiquetas:
            if tag.nombre in vistas:
                errores.append(f"Partida {idx}: etiqueta duplicada [{tag.nombre}].")
            vistas.add(tag.nombre)
            mapa_tags[tag.nombre] = tag.valor

        faltantes = [t for t in SEVEN_TAG_ROSTER if t not in mapa_tags]
        if faltantes:
            errores.append(
                f"Partida {idx}: faltan etiquetas del Seven Tag Roster: {', '.join(faltantes)}."
            )

        if "Result" in mapa_tags and mapa_tags["Result"] != partida.terminacion:
            errores.append(
                f'Partida {idx}: Result "{mapa_tags["Result"]}" no coincide con el marcador final {partida.terminacion}.'
            )

        _validar_nags(partida.elementos, idx, errores)

        ultimo_num = 0
        for el in partida.elementos:
            if isinstance(el, MoveNumNode):
                if el.numero < ultimo_num:
                    errores.append(
                        f"Partida {idx}: numero de jugada {el.numero} fuera de orden despues de {ultimo_num}."
                    )
                ultimo_num = el.numero

        if mapa_tags.get("SetUp") == "1":
            if "FEN" not in mapa_tags:
                errores.append(f'Partida {idx}: SetUp "1" requiere la etiqueta FEN.')
            else:
                try:
                    reg_fen = parse_fen(mapa_tags["FEN"])
                except UnexpectedInput as exc:
                    errores.append(f"Partida {idx}: etiqueta FEN invalida en sintaxis ({exc}).")
                else:
                    for err_fen in validar_fen(reg_fen):
                        errores.append(f"Partida {idx} (FEN): {err_fen}")

    return errores


__all__ = [
    "MoveNumNode",
    "NagNode",
    "PgnGame",
    "RavNode",
    "SEVEN_TAG_ROSTER",
    "SanMoveNode",
    "TagPair",
    "UnexpectedInput",
    "parse_pgn",
    "validar_pgn",
]
