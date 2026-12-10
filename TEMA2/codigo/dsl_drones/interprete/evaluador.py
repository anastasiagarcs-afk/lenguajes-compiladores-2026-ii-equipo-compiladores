"""Evaluador del arbol sintactico de AERIX.

Recorre el AST, valida tipos y unidades, ejecuta las acciones sobre el
simulador del dron y resuelve las expresiones.
"""

from __future__ import annotations

from dataclasses import dataclass

from ast_nodos import (
    Nodo,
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
    NodoRepetir,
    NodoSensor,
    NodoSi,
    NodoUnario,
)
from simulador_dron import SimuladorDron

MAX_ITERACIONES = 100_000


class ErrorEjecucion(Exception):
    """Error en tiempo de ejecucion (semantica o simulacion)."""

    def __init__(self, mensaje: str, nodo: Nodo | None = None):
        self.mensaje = mensaje
        self.nodo = nodo
        super().__init__(mensaje)

    def ubicar(self, nodo: Nodo) -> None:
        """Adjunta la sentencia contenedora si el error aun no tiene linea."""
        if getattr(self.nodo, "linea", None) is None:
            self.nodo = nodo

    def __str__(self) -> str:
        linea = getattr(self.nodo, "linea", None) if self.nodo is not None else None
        prefijo = (
            f"Error de ejecucion (linea {linea})" if linea else "Error de ejecucion"
        )
        return f"{prefijo}: {self.mensaje}"


@dataclass
class Valor:
    tipo: str  # "numero" | "cadena" | "booleano"
    valor: object
    unidad: str | None = None

    def __str__(self) -> str:
        if self.tipo == "numero":
            texto = f"{self.valor:g}" if isinstance(self.valor, float) else str(self.valor)
            return f"{texto} {self.unidad}" if self.unidad else texto
        if self.tipo == "booleano":
            return "verdadero" if self.valor else "falso"
        return f'"{self.valor}"'


class Evaluador:
    def __init__(self, simulador: SimuladorDron | None = None):
        self.sim = simulador or SimuladorDron()
        self.variables: dict[str, Valor] = {}
        self.constantes: set[str] = set()

    # ------------------------------------------------------------------
    # Entrada
    # ------------------------------------------------------------------
    def ejecutar(self, mision: NodoMision) -> SimuladorDron:
        for sentencia in mision.cuerpo:
            self.ejecutar_sentencia(sentencia)
        return self.sim

    # ------------------------------------------------------------------
    # Sentencias
    # ------------------------------------------------------------------
    def ejecutar_sentencia(self, nodo: Nodo) -> None:
        try:
            self._despachar(nodo)
        except ErrorEjecucion as error:
            error.ubicar(nodo)
            raise

    def _despachar(self, nodo: Nodo) -> None:
        if isinstance(nodo, NodoDeclaracion):
            self._declaracion(nodo)
        elif isinstance(nodo, NodoAsignacion):
            self._asignacion(nodo)
        elif isinstance(nodo, NodoAccion):
            self._accion(nodo)
        elif isinstance(nodo, NodoSi):
            self._si(nodo)
        elif isinstance(nodo, NodoMientras):
            self._mientras(nodo)
        elif isinstance(nodo, NodoRepetir):
            self._repetir(nodo)
        else:
            raise ErrorEjecucion(
                f"sentencia no soportada ({type(nodo).__name__})", nodo
            )

    def _declaracion(self, nodo: NodoDeclaracion) -> None:
        if nodo.nombre in self.variables:
            raise ErrorEjecucion(f"la variable '{nodo.nombre}' ya fue declarada", nodo)
        valor = self.evaluar(nodo.expresion)
        self.variables[nodo.nombre] = valor
        if nodo.tipo == "constante":
            self.constantes.add(nodo.nombre)

    def _asignacion(self, nodo: NodoAsignacion) -> None:
        if nodo.nombre not in self.variables:
            raise ErrorEjecucion(f"variable no declarada '{nodo.nombre}'", nodo)
        if nodo.nombre in self.constantes:
            raise ErrorEjecucion(f"no se puede reasignar la constante '{nodo.nombre}'", nodo)

        valor = self.evaluar(nodo.expresion)
        actual = self.variables[nodo.nombre]

        if valor.tipo != actual.tipo:
            raise ErrorEjecucion(
                f"'{nodo.nombre}' es {actual.tipo} y se le asigna {valor.tipo}", nodo
            )
        if valor.tipo == "numero" and valor.unidad != actual.unidad:
            raise ErrorEjecucion(
                f"'{nodo.nombre}' usa la unidad '{actual.unidad}' y se le asigna '{valor.unidad}'",
                nodo,
            )

        self.variables[nodo.nombre] = valor

    def _accion(self, nodo: NodoAccion) -> None:
        nombre = nodo.nombre

        try:
            if nombre in ("armar_motores",):
                self.sim.armar_motores()
            elif nombre == "desarmar_motores":
                self.sim.desarmar_motores()
            elif nombre == "aterrizar_seguro":
                self.sim.aterrizar_seguro()
            elif nombre == "mantener_posicion":
                self.sim.mantener_posicion()
            elif nombre == "activar_retorno_base":
                self.sim.activar_retorno_base()
            elif nombre == "liberar_carga":
                self.sim.liberar_carga()
            elif nombre == "despegar":
                self.sim.despegar(self._longitud(nodo.argumentos[0], nodo, "despegar"))
            elif nombre == "mover_a":
                x = self._longitud(nodo.argumentos[0], nodo, "mover_a")
                y = self._longitud(nodo.argumentos[1], nodo, "mover_a")
                z = self._longitud(nodo.argumentos[2], nodo, "mover_a")
                self.sim.mover_a(x, y, z)
            elif nombre == "girar_a":
                grados = self._numero_puro(nodo.argumentos[0], nodo, "girar_a")
                self.sim.girar_a(grados)
            elif nombre == "esperar":
                segundos = self._tiempo(nodo.argumentos[0], nodo, "esperar")
                self.sim.esperar(segundos)
            elif nombre == "registrar_evento":
                texto = self._cadena(nodo.argumentos[0], nodo)
                self.sim.registrar_evento(texto)
            else:
                raise ErrorEjecucion(f"accion desconocida '{nombre}'", nodo)
        except RuntimeError as error:
            raise ErrorEjecucion(str(error), nodo) from error

    def _si(self, nodo: NodoSi) -> None:
        for rama in nodo.ramas:
            condicion = self.evaluar(rama.condicion)
            if self._booleano(condicion, rama.condicion):
                for sentencia in rama.cuerpo:
                    self.ejecutar_sentencia(sentencia)
                return

        if nodo.sino is not None:
            for sentencia in nodo.sino:
                self.ejecutar_sentencia(sentencia)

    def _mientras(self, nodo: NodoMientras) -> None:
        iteraciones = 0
        while True:
            condicion = self.evaluar(nodo.condicion)
            if not self._booleano(condicion, nodo.condicion):
                return
            iteraciones += 1
            if iteraciones > MAX_ITERACIONES:
                raise ErrorEjecucion("bucle sin fin (limite de iteraciones)", nodo)
            for sentencia in nodo.cuerpo:
                self.ejecutar_sentencia(sentencia)

    def _repetir(self, nodo: NodoRepetir) -> None:
        iteraciones = 0
        while True:
            for sentencia in nodo.cuerpo:
                self.ejecutar_sentencia(sentencia)
            iteraciones += 1
            if iteraciones > MAX_ITERACIONES:
                raise ErrorEjecucion("bucle sin fin (limite de iteraciones)", nodo)
            condicion = self.evaluar(nodo.condicion)
            if self._booleano(condicion, nodo.condicion):
                return

    # ------------------------------------------------------------------
    # Expresiones
    # ------------------------------------------------------------------
    def evaluar(self, nodo: Nodo) -> Valor:
        if isinstance(nodo, NodoNumero):
            return Valor("numero", nodo.valor, nodo.unidad)

        if isinstance(nodo, NodoCadena):
            return Valor("cadena", nodo.valor)

        if isinstance(nodo, NodoBooleano):
            return Valor("booleano", nodo.valor)

        if isinstance(nodo, NodoIdentificador):
            if nodo.nombre not in self.variables:
                raise ErrorEjecucion(f"variable no declarada '{nodo.nombre}'", nodo)
            return self.variables[nodo.nombre]

        if isinstance(nodo, NodoSensor):
            tipo, valor, unidad = self.sim.leer(nodo.nombre)
            return Valor(tipo, valor, unidad)

        if isinstance(nodo, NodoUnario):
            return self._unario(nodo)

        if isinstance(nodo, NodoBinario):
            return self._binario(nodo)

        raise ErrorEjecucion(f"expresion no soportada ({type(nodo).__name__})", nodo)

    def _unario(self, nodo: NodoUnario) -> Valor:
        operando = self.evaluar(nodo.operando)

        if nodo.operador == "-":
            self._exigir_numero(operando, nodo)
            return Valor("numero", -float(operando.valor), operando.unidad)

        if nodo.operador == "no":
            return Valor("booleano", not self._booleano(operando, nodo))

        raise ErrorEjecucion(f"operador unario desconocido '{nodo.operador}'", nodo)

    def _binario(self, nodo: NodoBinario) -> Valor:
        operador = nodo.operador

        if operador in ("y", "o"):
            izquierda = self._booleano(self.evaluar(nodo.izquierda), nodo)
            derecha = self._booleano(self.evaluar(nodo.derecha), nodo)
            resultado = (izquierda and derecha) if operador == "y" else (izquierda or derecha)
            return Valor("booleano", resultado)

        izquierda = self.evaluar(nodo.izquierda)
        derecha = self.evaluar(nodo.derecha)

        if operador in ("+", "-", "*", "/", "mod"):
            return self._aritmetica(operador, izquierda, derecha, nodo)

        if operador in ("==", "!=", "<", "<=", ">", ">="):
            return self._comparacion(operador, izquierda, derecha, nodo)

        raise ErrorEjecucion(f"operador desconocido '{operador}'", nodo)

    def _aritmetica(self, operador: str, a: Valor, b: Valor, nodo: Nodo) -> Valor:
        self._exigir_numero(a, nodo)
        self._exigir_numero(b, nodo)
        va, vb = float(a.valor), float(b.valor)

        if operador in ("+", "-"):
            if a.unidad != b.unidad:
                raise ErrorEjecucion(
                    f"no se puede operar '{a.unidad or 'sin unidad'}' con "
                    f"'{b.unidad or 'sin unidad'}'",
                    nodo,
                )
            return Valor("numero", va + vb if operador == "+" else va - vb, a.unidad)

        if operador == "*":
            if a.unidad and b.unidad:
                raise ErrorEjecucion("producto de dos magnitudes con unidad", nodo)
            return Valor("numero", va * vb, a.unidad or b.unidad)

        if operador == "/":
            if vb == 0.0:
                raise ErrorEjecucion("division por cero", nodo)
            if b.unidad is None:
                return Valor("numero", va / vb, a.unidad)
            if a.unidad == b.unidad:
                return Valor("numero", va / vb, None)
            raise ErrorEjecucion("division entre magnitudes incompatibles", nodo)

        # mod
        if vb == 0.0:
            raise ErrorEjecucion("modulo por cero", nodo)
        if a.unidad != b.unidad:
            raise ErrorEjecucion("modulo entre magnitudes incompatibles", nodo)
        return Valor("numero", va % vb, a.unidad)

    def _comparacion(self, operador: str, a: Valor, b: Valor, nodo: Nodo) -> Valor:
        if a.tipo != b.tipo:
            raise ErrorEjecucion(
                f"no se puede comparar {a.tipo} con {b.tipo}", nodo
            )

        if a.tipo == "numero":
            if a.unidad != b.unidad:
                raise ErrorEjecucion(
                    f"no se puede comparar '{a.unidad or 'sin unidad'}' con "
                    f"'{b.unidad or 'sin unidad'}'",
                    nodo,
                )
            va, vb = float(a.valor), float(b.valor)
        elif a.tipo == "cadena":
            if operador not in ("==", "!="):
                raise ErrorEjecucion("las cadenas solo admiten == y !=", nodo)
            va, vb = str(a.valor), str(b.valor)
        else:
            if operador not in ("==", "!="):
                raise ErrorEjecucion("los booleanos solo admiten == y !=", nodo)
            va, vb = bool(a.valor), bool(b.valor)

        resultado = {
            "==": va == vb,
            "!=": va != vb,
            "<": va < vb,
            "<=": va <= vb,
            ">": va > vb,
            ">=": va >= vb,
        }[operador]
        return Valor("booleano", resultado)

    # ------------------------------------------------------------------
    # Conversiones con validacion
    # ------------------------------------------------------------------
    @staticmethod
    def _exigir_numero(valor: Valor, nodo: Nodo) -> None:
        if valor.tipo != "numero":
            raise ErrorEjecucion(f"se esperaba un numero, no {valor.tipo}", nodo)

    def _longitud(self, nodo_exp: Nodo, nodo: Nodo, contexto: str) -> float:
        valor = self.evaluar(nodo_exp)
        self._exigir_numero(valor, nodo)
        if valor.unidad not in (None, "m"):
            raise ErrorEjecucion(
                f"{contexto} espera una longitud (m), no '{valor.unidad}'", nodo
            )
        return float(valor.valor)

    def _tiempo(self, nodo_exp: Nodo, nodo: Nodo, contexto: str) -> float:
        valor = self.evaluar(nodo_exp)
        self._exigir_numero(valor, nodo)
        if valor.unidad not in (None, "s"):
            raise ErrorEjecucion(
                f"{contexto} espera un tiempo (s), no '{valor.unidad}'", nodo
            )
        return float(valor.valor)

    def _numero_puro(self, nodo_exp: Nodo, nodo: Nodo, contexto: str) -> float:
        valor = self.evaluar(nodo_exp)
        self._exigir_numero(valor, nodo)
        if valor.unidad is not None:
            raise ErrorEjecucion(
                f"{contexto} espera una magnitud pura (grados), no '{valor.unidad}'", nodo
            )
        return float(valor.valor)

    def _cadena(self, nodo_exp: Nodo, nodo: Nodo) -> str:
        valor = self.evaluar(nodo_exp)
        if valor.tipo != "cadena":
            raise ErrorEjecucion(f"se esperaba una cadena, no {valor.tipo}", nodo)
        return str(valor.valor)

    @staticmethod
    def _booleano(valor: Valor, nodo: Nodo) -> bool:
        if valor.tipo != "booleano":
            raise ErrorEjecucion(
                f"se esperaba una condicion booleana, no {valor.tipo}", nodo
            )
        return bool(valor.valor)
