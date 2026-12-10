"""Analizador sintactico de AERIX (descenso recursivo).

Construye el arbol sintactico definido en `ast_nodos.py` a partir de la
gramatica de `especificacion_sintactica.md`.
"""

from __future__ import annotations

from ast_nodos import (
    NodoAccion,
    NodoAsignacion,
    NodoBinario,
    NodoBooleano,
    NodoCadena,
    NodoDeclaracion,
    NodoIdentificador,
    NodoMientras,
    NodoMision,
    NodoNumero,
    NodoRama,
    NodoRepetir,
    NodoSensor,
    NodoSi,
    NodoUnario,
    Nodo,
    dibujar_arbol,
)
from lexer import Token, tokenizar

ACCIONES_SIN_ARGS = {
    "armar_motores",
    "desarmar_motores",
    "aterrizar_seguro",
    "mantener_posicion",
    "activar_retorno_base",
    "liberar_carga",
}

ACCIONES_CON_ARGS = {
    "despegar",
    "mover_a",
    "girar_a",
    "esperar",
    "registrar_evento",
}

SENSORES = {
    "leer_altitud",
    "leer_bateria",
    "distancia_obstaculo",
    "leer_orientacion",
    "leer_velocidad",
    "leer_temperatura",
    "leer_x",
    "leer_y",
}

COMPARADORES = {"==", "!=", "<", "<=", ">", ">="}


def _ubicar(nodo: Nodo, token: Token) -> Nodo:
    """Adjunta la ubicacion del token de inicio al nodo (para errores)."""
    nodo.linea = token.linea
    nodo.columna = token.columna
    return nodo



class ErrorSintactico(Exception):
    """Error de analisis sintactico con ubicacion exacta."""

    def __init__(self, mensaje: str, token: Token):
        super().__init__(
            f"Error sintactico (linea {token.linea}, columna {token.columna}): "
            f"{mensaje}; se encontro '{token.tipo}'"
        )
        self.mensaje = mensaje
        self.token = token


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    # ------------------------------------------------------------------
    # Utilidades
    # ------------------------------------------------------------------
    def actual(self) -> Token:
        return self.tokens[self.pos]

    def avanzar(self) -> Token:
        token = self.tokens[self.pos]
        if token.tipo != "EOF":
            self.pos += 1
        return token

    def verificar(self, tipo: str) -> Token:
        token = self.actual()
        if token.tipo != tipo:
            raise ErrorSintactico(f"se esperaba '{tipo}'", token)
        return self.avanzar()

    def saltar_nl(self) -> None:
        while self.actual().tipo == "NL":
            self.avanzar()

    def fin_sentencia(self) -> None:
        if self.actual().tipo not in ("NL", "EOF"):
            raise ErrorSintactico("se esperaba fin de linea", self.actual())

    # ------------------------------------------------------------------
    # Programa y bloques
    # ------------------------------------------------------------------
    def parsear_programa(self) -> NodoMision:
        self.saltar_nl()
        self.verificar("mision")
        nombre = self.verificar("IDENT")
        self.verificar(":")
        self.saltar_nl()

        cuerpo = self.bloque({"fin_mision"})
        self.verificar("fin_mision")
        self.saltar_nl()

        if self.actual().tipo != "EOF":
            raise ErrorSintactico("contenido despues de 'fin_mision'", self.actual())

        return NodoMision(str(nombre.valor), cuerpo)

    def bloque(self, terminadores: set[str]) -> list[Nodo]:
        sentencias: list[Nodo] = []
        while True:
            self.saltar_nl()
            if self.actual().tipo in terminadores or self.actual().tipo == "EOF":
                return sentencias
            sentencias.append(self.sentencia())

    # ------------------------------------------------------------------
    # Sentencias
    # ------------------------------------------------------------------
    def sentencia(self) -> Nodo:
        tipo = self.actual().tipo

        if tipo == "si":
            return self.condicional()
        if tipo == "mientras":
            return self.bucle_mientras()
        if tipo == "repetir":
            return self.bucle_repetir()
        if tipo in ("variable", "constante"):
            return self.declaracion()
        if tipo in ACCIONES_SIN_ARGS or tipo in ACCIONES_CON_ARGS:
            return self.accion()
        if tipo == "IDENT":
            return self.asignacion()

        raise ErrorSintactico("se esperaba una sentencia", self.actual())

    def declaracion(self) -> NodoDeclaracion:
        inicio = self.actual()
        clase = self.avanzar().tipo
        nombre = self.verificar("IDENT")
        self.verificar("=")
        expresion = self.expresion()
        self.fin_sentencia()
        return _ubicar(NodoDeclaracion(clase, str(nombre.valor), expresion), inicio)

    def asignacion(self) -> NodoAsignacion:
        inicio = self.verificar("IDENT")
        self.verificar("=")
        expresion = self.expresion()
        self.fin_sentencia()
        return _ubicar(NodoAsignacion(str(inicio.valor), expresion), inicio)

    def accion(self) -> NodoAccion:
        inicio = self.avanzar()
        nombre = inicio.tipo
        self.verificar("(")

        argumentos: list[Nodo] = []
        if nombre == "mover_a":
            argumentos.append(self.expresion())
            self.verificar(",")
            argumentos.append(self.expresion())
            self.verificar(",")
            argumentos.append(self.expresion())
        elif nombre in ("despegar", "girar_a", "esperar"):
            argumentos.append(self.expresion())
        elif nombre == "registrar_evento":
            texto = self.verificar("CADENA")
            argumentos.append(NodoCadena(str(texto.valor)))

        self.verificar(")")
        self.fin_sentencia()
        return _ubicar(NodoAccion(nombre, argumentos), inicio)

    def condicional(self) -> NodoSi:
        inicio = self.verificar("si")
        condicion = self.expresion()
        self.verificar("entonces")
        self.saltar_nl()

        ramas = [NodoRama(condicion, self.bloque({"sino_si", "sino", "fin_si"}))]

        while self.actual().tipo == "sino_si":
            self.avanzar()
            cond = self.expresion()
            self.verificar("entonces")
            self.saltar_nl()
            ramas.append(NodoRama(cond, self.bloque({"sino_si", "sino", "fin_si"})))

        sino = None
        if self.actual().tipo == "sino":
            self.avanzar()
            self.saltar_nl()
            sino = self.bloque({"fin_si"})

        self.verificar("fin_si")
        return _ubicar(NodoSi(ramas, sino), inicio)

    def bucle_mientras(self) -> NodoMientras:
        inicio = self.verificar("mientras")
        condicion = self.expresion()
        self.verificar("hacer")
        self.saltar_nl()
        cuerpo = self.bloque({"fin_mientras"})
        self.verificar("fin_mientras")
        return _ubicar(NodoMientras(condicion, cuerpo), inicio)

    def bucle_repetir(self) -> NodoRepetir:
        inicio = self.verificar("repetir")
        self.saltar_nl()
        cuerpo = self.bloque({"hasta"})
        self.verificar("hasta")
        condicion = self.expresion()
        self.fin_sentencia()
        return _ubicar(NodoRepetir(cuerpo, condicion), inicio)

    # ------------------------------------------------------------------
    # Expresiones (de menor a mayor precedencia)
    # ------------------------------------------------------------------
    def expresion(self) -> Nodo:
        return self.expr_o()

    def expr_o(self) -> Nodo:
        nodo = self.expr_y()
        while self.actual().tipo == "o":
            self.avanzar()
            nodo = NodoBinario("o", nodo, self.expr_y())
        return nodo

    def expr_y(self) -> Nodo:
        nodo = self.expr_no()
        while self.actual().tipo == "y":
            self.avanzar()
            nodo = NodoBinario("y", nodo, self.expr_no())
        return nodo

    def expr_no(self) -> Nodo:
        if self.actual().tipo == "no":
            self.avanzar()
            return NodoUnario("no", self.expr_no())
        return self.expr_rel()

    def expr_rel(self) -> Nodo:
        nodo = self.expr_arit()
        if self.actual().tipo in COMPARADORES:
            operador = self.avanzar().tipo
            nodo = NodoBinario(operador, nodo, self.expr_arit())
            if self.actual().tipo in COMPARADORES:
                raise ErrorSintactico(
                    "las comparaciones no se pueden encadenar", self.actual()
                )
        return nodo

    def expr_arit(self) -> Nodo:
        nodo = self.expr_termino()
        while self.actual().tipo in ("+", "-"):
            operador = self.avanzar().tipo
            nodo = NodoBinario(operador, nodo, self.expr_termino())
        return nodo

    def expr_termino(self) -> Nodo:
        nodo = self.expr_unario()
        while self.actual().tipo in ("*", "/", "mod"):
            operador = self.avanzar().tipo
            nodo = NodoBinario(operador, nodo, self.expr_unario())
        return nodo

    def expr_unario(self) -> Nodo:
        if self.actual().tipo == "-":
            self.avanzar()
            return NodoUnario("-", self.expr_unario())
        return self.primario()

    def primario(self) -> Nodo:
        token = self.actual()

        if token.tipo == "NUMERO":
            self.avanzar()
            return NodoNumero(token.valor, token.unidad)

        if token.tipo == "CADENA":
            self.avanzar()
            return NodoCadena(str(token.valor))

        if token.tipo == "verdadero":
            self.avanzar()
            return NodoBooleano(True)

        if token.tipo == "falso":
            self.avanzar()
            return NodoBooleano(False)

        if token.tipo == "IDENT":
            self.avanzar()
            return NodoIdentificador(str(token.valor))

        if token.tipo in SENSORES:
            self.avanzar()
            self.verificar("(")
            self.verificar(")")
            return NodoSensor(token.tipo)

        if token.tipo == "(":
            self.avanzar()
            nodo = self.expresion()
            self.verificar(")")
            return nodo

        raise ErrorSintactico("se esperaba una expresion", token)


def parsear(codigo: str, archivo: str = "<entrada>") -> NodoMision:
    """Analiza un programa completo y devuelve la mision."""
    tokens = tokenizar(codigo, archivo)
    return Parser(tokens).parsear_programa()


if __name__ == "__main__":
    import sys
    from pathlib import Path

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if len(sys.argv) < 2:
        print("Uso: python parser.py <archivo.dsl>")
        raise SystemExit(1)

    ruta = Path(sys.argv[1])
    fuente = ruta.read_text(encoding="utf-8-sig")

    try:
        mision = parsear(fuente, ruta.name)
    except Exception as error:  # noqa: BLE001
        print(error)
        raise SystemExit(1)

    print(dibujar_arbol(mision))
