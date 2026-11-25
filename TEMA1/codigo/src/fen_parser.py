"""Analizador sintactico (Lark LALR(1)) y validador semantico para FEN."""

from dataclasses import dataclass
from typing import Any

from lark import Lark, Token, Transformer, UnexpectedInput

from src.fen_grammar import FEN_GRAMMAR


@dataclass(frozen=True)
class FenRecord:
    """Representacion tipada de los seis campos de un registro FEN."""

    colocacion: str
    filas: tuple[str, ...]
    turno: str
    enroques: str
    al_paso: str
    medias: int
    jugada: int


class _FenTransformer(Transformer):
    """Convierte el arbol de sintaxis concreta de Lark en un FenRecord."""

    def _concat(self, items: list[Any]) -> str:
        return "".join(str(x) for x in items)

    c8 = c7 = c6 = c5 = c4 = c3 = c2 = c1 = c0 = _concat
    d7 = d6 = d5 = d4 = d3 = d2 = d1 = d0 = _concat

    def fila(self, items: list[Any]) -> str:
        return "".join(str(x) for x in items)

    def colocacion(self, items: list[Any]) -> tuple[str, ...]:
        return tuple(str(x) for x in items if not (isinstance(x, Token) and x.type == "SLASH"))

    def turno(self, items: list[Any]) -> str:
        return str(items[0])

    def enroques(self, items: list[Any]) -> str:
        return str(items[0])

    def al_paso(self, items: list[Any]) -> str:
        return str(items[0])

    def medio_mov(self, items: list[Any]) -> int:
        return int(str(items[0]))

    def num_jugada(self, items: list[Any]) -> int:
        return int(str(items[0]))

    def fen(self, items: list[Any]) -> FenRecord:
        datos = [x for x in items if not (isinstance(x, Token) and x.type == "SPACE")]
        filas: tuple[str, ...] = datos[0]
        return FenRecord(
            colocacion="/".join(filas),
            filas=filas,
            turno=datos[1],
            enroques=datos[2],
            al_paso=datos[3],
            medias=datos[4],
            jugada=datos[5],
        )

    def start(self, items: list[Any]) -> FenRecord:
        return items[0]


_FEN_PARSER = Lark(FEN_GRAMMAR, parser="lalr", start="start")


def parse_fen(cadena: str) -> FenRecord:
    """Analiza sintacticamente una cadena FEN con Lark LALR(1)."""
    texto = cadena.rstrip("\r\n")
    arbol = _FEN_PARSER.parse(texto)
    return _FenTransformer().transform(arbol)


def _expandir_tablero(filas: tuple[str, ...]) -> list[list[str]]:
    """Convierte las 8 filas FEN en una matriz 8x8 (fila 0 = fila 8 del tablero)."""
    tablero: list[list[str]] = []
    for fila in filas:
        casillas: list[str] = []
        for ch in fila:
            if ch.isdigit():
                casillas.extend(["."] * int(ch))
            else:
                casillas.append(ch)
        tablero.append(casillas)
    return tablero


def validar_fen(registro: FenRecord) -> list[str]:
    """Ejecuta las comprobaciones semanticas que exceden la GLC."""
    errores: list[str] = []
    tablero = _expandir_tablero(registro.filas)

    reyes_blancos = sum(fila.count("K") for fila in tablero)
    reyes_negros = sum(fila.count("k") for fila in tablero)
    if reyes_blancos != 1:
        errores.append(f"Debe existir exactamente un rey blanco (encontrados: {reyes_blancos}).")
    if reyes_negros != 1:
        errores.append(f"Debe existir exactamente un rey negro (encontrados: {reyes_negros}).")

    if "P" in tablero[0] or "p" in tablero[0]:
        errores.append("No puede haber peones en la fila 8.")
    if "P" in tablero[7] or "p" in tablero[7]:
        errores.append("No puede haber peones en la fila 1.")

    if registro.enroques != "-":
        if "K" in registro.enroques and (tablero[7][4] != "K" or tablero[7][7] != "R"):
            errores.append("Enroque corto blanco (K) incoherente con la posicion del rey o la torre en h1.")
        if "Q" in registro.enroques and (tablero[7][4] != "K" or tablero[7][0] != "R"):
            errores.append("Enroque largo blanco (Q) incoherente con la posicion del rey o la torre en a1.")
        if "k" in registro.enroques and (tablero[0][4] != "k" or tablero[0][7] != "r"):
            errores.append("Enroque corto negro (k) incoherente con la posicion del rey o la torre en h8.")
        if "q" in registro.enroques and (tablero[0][4] != "k" or tablero[0][0] != "r"):
            errores.append("Enroque largo negro (q) incoherente con la posicion del rey o la torre en a8.")

    if registro.al_paso != "-":
        col_idx = ord(registro.al_paso[0]) - ord("a")
        fila_ep = registro.al_paso[1]
        if fila_ep == "3":
            if registro.turno != "b":
                errores.append("Captura al paso en fila 3 solo es valida cuando el turno es de negras (b).")
            if tablero[4][col_idx] != "P" or tablero[5][col_idx] != "." or tablero[6][col_idx] != ".":
                errores.append(
                    f"Captura al paso en {registro.al_paso} incoherente: se espera peon blanco en {registro.al_paso[0]}4 y casillas de paso vacias."
                )
        elif fila_ep == "6":
            if registro.turno != "w":
                errores.append("Captura al paso en fila 6 solo es valida cuando el turno es de blancas (w).")
            if tablero[3][col_idx] != "p" or tablero[2][col_idx] != "." or tablero[1][col_idx] != ".":
                errores.append(
                    f"Captura al paso en {registro.al_paso} incoherente: se espera peon negro en {registro.al_paso[0]}5 y casillas de paso vacias."
                )

    if registro.medias < 0:
        errores.append("El reloj de medias jugadas no puede ser negativo.")
    if registro.jugada < 1:
        errores.append("El numero de jugada debe ser un entero positivo.")

    return errores


__all__ = ["FenRecord", "UnexpectedInput", "parse_fen", "validar_fen"]
