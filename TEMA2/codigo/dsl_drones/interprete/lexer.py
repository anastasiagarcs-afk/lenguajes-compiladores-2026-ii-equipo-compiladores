"""Analizador léxico de AERIX.

Convierte el texto de un archivo .dsl en una lista de tokens segun la
especificacion de `especificacion_lexica.md`.
"""

from __future__ import annotations

from dataclasses import dataclass


class ErrorLexico(Exception):
    """Error de analisis lexico con ubicacion exacta."""

    def __init__(self, mensaje: str, linea: int, columna: int):
        super().__init__(f"Error lexico (linea {linea}, columna {columna}): {mensaje}")
        self.mensaje = mensaje
        self.linea = linea
        self.columna = columna


@dataclass
class Token:
    tipo: str
    valor: object = None
    unidad: str | None = None
    linea: int = 1
    columna: int = 1

    def __repr__(self) -> str:
        if self.unidad:
            return f"{self.tipo}({self.valor} {self.unidad}) @ {self.linea}:{self.columna}"
        if self.valor is not None:
            return f"{self.tipo}({self.valor!r}) @ {self.linea}:{self.columna}"
        return f"{self.tipo} @ {self.linea}:{self.columna}"


# Palabras reservadas: se emiten con su propio lexema como tipo de token.
RESERVADAS = frozenset(
    {
        # Estructura
        "mision", "fin_mision", "variable", "constante", "verdadero", "falso",
        # Control
        "si", "entonces", "sino_si", "sino", "fin_si",
        "mientras", "hacer", "fin_mientras", "repetir", "hasta",
        # Operadores logicos y aritmeticos
        "y", "o", "no", "mod",
        # Actuacion de vuelo
        "armar_motores", "desarmar_motores", "despegar", "aterrizar_seguro",
        "mover_a", "girar_a", "mantener_posicion", "activar_retorno_base",
        "liberar_carga", "esperar",
        # Sensores y telemetria
        "leer_altitud", "leer_bateria", "distancia_obstaculo",
        "leer_orientacion", "leer_velocidad", "leer_temperatura",
        "leer_x", "leer_y",
        # Registro
        "registrar_evento",
    }
)

# Unidades ordenadas de mayor a menor para que "m/s" gane a "m".
UNIDADES = ("m/s", "m", "s", "%", "V", "°C")

DIGITOS = "0123456789"
ESPACIOS = " \t\r"
SIMBOLOS_UNIDAD = "%/°"


class Lexer:
    def __init__(self, codigo: str, archivo: str = "<entrada>"):
        self.codigo = codigo
        self.archivo = archivo
        self.pos = 0
        self.linea = 1
        self.columna = 1
        self.tokens: list[Token] = []

    # ------------------------------------------------------------------
    # Utilidades de recorrido
    # ------------------------------------------------------------------
    def _actual(self) -> str:
        return self.codigo[self.pos] if self.pos < len(self.codigo) else ""

    def _siguiente(self, k: int = 1) -> str:
        i = self.pos + k
        return self.codigo[i] if i < len(self.codigo) else ""

    def _avanzar(self) -> str:
        ch = self.codigo[self.pos]
        self.pos += 1
        if ch == "\n":
            self.linea += 1
            self.columna = 1
        else:
            self.columna += 1
        return ch

    @staticmethod
    def _es_letra(ch: str) -> bool:
        return ch.isalpha() or ch == "_"

    @staticmethod
    def _es_digito(ch: str) -> bool:
        return ch in DIGITOS

    # ------------------------------------------------------------------
    # Analisis principal
    # ------------------------------------------------------------------
    def analizar(self) -> list[Token]:
        while self.pos < len(self.codigo):
            ch = self._actual()

            if ch in ESPACIOS:
                self._avanzar()
            elif ch == "#":
                while self.pos < len(self.codigo) and self._actual() != "\n":
                    self._avanzar()
            elif ch == "\n":
                linea, columna = self.linea, self.columna
                self._avanzar()
                self.tokens.append(Token("NL", None, None, linea, columna))
            elif ch == '"':
                self._cadena()
            elif self._es_digito(ch):
                self._numero()
            elif self._es_letra(ch):
                self._identificador()
            else:
                self._operador(ch)

        self.tokens.append(Token("EOF", None, None, self.linea, self.columna))
        return self.tokens

    # ------------------------------------------------------------------
    # Reglas por token
    # ------------------------------------------------------------------
    def _identificador(self) -> None:
        linea, columna = self.linea, self.columna
        inicio = self.pos
        while self.pos < len(self.codigo):
            ch = self._actual()
            if self._es_letra(ch) or self._es_digito(ch):
                self._avanzar()
            else:
                break
        lexema = self.codigo[inicio:self.pos]
        if lexema in RESERVADAS:
            self.tokens.append(Token(lexema, None, None, linea, columna))
        else:
            self.tokens.append(Token("IDENT", lexema, None, linea, columna))

    def _cadena(self) -> None:
        linea, columna = self.linea, self.columna
        self._avanzar()  # comilla de apertura
        escapes = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}
        partes: list[str] = []

        while True:
            if self.pos >= len(self.codigo):
                raise ErrorLexico("cadena sin cerrar", linea, columna)
            ch = self._actual()
            if ch == "\n":
                raise ErrorLexico("cadena sin cerrar", linea, columna)
            if ch == '"':
                self._avanzar()
                break
            if ch == "\\":
                self._avanzar()
                esc = self._actual()
                if esc not in escapes:
                    raise ErrorLexico(
                        f"secuencia de escape no valida '\\{esc}'",
                        self.linea,
                        self.columna,
                    )
                partes.append(escapes[esc])
                self._avanzar()
            else:
                partes.append(ch)
                self._avanzar()

        self.tokens.append(Token("CADENA", "".join(partes), None, linea, columna))

    def _numero(self) -> None:
        linea, columna = self.linea, self.columna
        inicio = self.pos

        while self.pos < len(self.codigo) and self._es_digito(self._actual()):
            self._avanzar()

        es_decimal = False
        if self._actual() == "." and self._es_digito(self._siguiente()):
            es_decimal = True
            self._avanzar()  # punto
            while self.pos < len(self.codigo) and self._es_digito(self._actual()):
                self._avanzar()

        if self._actual() == ".":
            raise ErrorLexico("numero mal formado", linea, columna)

        texto = self.codigo[inicio:self.pos]
        valor = float(texto) if es_decimal else int(texto)

        unidad = self._unidad()
        if unidad is None and self.pos < len(self.codigo):
            ch = self._actual()
            if self._es_letra(ch) or ch in SIMBOLOS_UNIDAD:
                candidato = self._candidato_unidad()
                raise ErrorLexico(f"unidad no reconocida '{candidato}'", linea, columna)

        self.tokens.append(Token("NUMERO", valor, unidad, linea, columna))

    def _unidad(self) -> str | None:
        for unidad in UNIDADES:
            fin = self.pos + len(unidad)
            if not self.codigo.startswith(unidad, self.pos):
                continue
            borde = self.codigo[fin] if fin < len(self.codigo) else ""
            # Solo se rechaza si el candidato continua como identificador.
            # Un "/" posterior es el operador de division, no parte de la unidad
            # (el caso "m/s" ya se habria probado antes por ser mas largo).
            if borde and (self._es_letra(borde) or self._es_digito(borde)):
                continue
            for _ in unidad:
                self._avanzar()
            return unidad
        return None

    def _candidato_unidad(self) -> str:
        inicio = self.pos
        while self.pos < len(self.codigo):
            ch = self._actual()
            if self._es_letra(ch) or ch in SIMBOLOS_UNIDAD:
                self._avanzar()
            else:
                break
        return self.codigo[inicio:self.pos]

    def _operador(self, ch: str) -> None:
        linea, columna = self.linea, self.columna

        doble = self.codigo[self.pos:self.pos + 2]
        if doble in ("==", "!=", "<=", ">="):
            self._avanzar()
            self._avanzar()
            self.tokens.append(Token(doble, None, None, linea, columna))
            return

        if ch in "=+-*/<>(),:":
            self._avanzar()
            self.tokens.append(Token(ch, None, None, linea, columna))
            return

        if ch == "%":
            raise ErrorLexico("'%' solo es valido como sufijo de numero", linea, columna)

        raise ErrorLexico(f"caracter no valido '{ch}'", linea, columna)


def tokenizar(codigo: str, archivo: str = "<entrada>") -> list[Token]:
    """Punto de entrada del analizador lexico."""
    return Lexer(codigo, archivo).analizar()


if __name__ == "__main__":
    import sys
    from pathlib import Path

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if len(sys.argv) < 2:
        print("Uso: python lexer.py <archivo.dsl>")
        raise SystemExit(1)

    ruta = Path(sys.argv[1])
    fuente = ruta.read_text(encoding="utf-8-sig")
    try:
        lista = tokenizar(fuente, ruta.name)
    except ErrorLexico as error:
        print(error)
        raise SystemExit(1)

    print(f"{'LINEA':>5}  {'COL':>4}  {'TIPO':<20} VALOR")
    print("-" * 60)
    for token in lista:
        valor = "" if token.valor is None else str(token.valor)
        if token.unidad:
            valor = f"{valor} {token.unidad}"
        print(f"{token.linea:>5}  {token.columna:>4}  {token.tipo:<20} {valor}")
    print("-" * 60)
    print(f"Total: {len(lista)} tokens")
