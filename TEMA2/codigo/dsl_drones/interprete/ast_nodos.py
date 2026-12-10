"""Nodos del arbol sintactico de AERIX.

Cada nodo sabe como etiquetarse y como listar sus hijos, de modo que el
arbol puede imprimirse sin un recorrido especializado.
"""

from __future__ import annotations

from dataclasses import dataclass, field


class Nodo:
    """Nodo base del AST."""

    def etiqueta(self) -> str:
        return type(self).__name__

    def hijos(self) -> list["Nodo"]:
        return []


# ----------------------------------------------------------------------
# Estructura del programa
# ----------------------------------------------------------------------
@dataclass
class NodoMision(Nodo):
    nombre: str
    cuerpo: list[Nodo] = field(default_factory=list)

    def etiqueta(self) -> str:
        return f"Mision({self.nombre})"

    def hijos(self) -> list[Nodo]:
        return list(self.cuerpo)


# ----------------------------------------------------------------------
# Sentencias
# ----------------------------------------------------------------------
@dataclass
class NodoDeclaracion(Nodo):
    tipo: str
    nombre: str
    expresion: Nodo

    def etiqueta(self) -> str:
        return f"Declaracion({self.tipo} {self.nombre})"

    def hijos(self) -> list[Nodo]:
        return [self.expresion]


@dataclass
class NodoAsignacion(Nodo):
    nombre: str
    expresion: Nodo

    def etiqueta(self) -> str:
        return f"Asignacion({self.nombre})"

    def hijos(self) -> list[Nodo]:
        return [self.expresion]


@dataclass
class NodoAccion(Nodo):
    nombre: str
    argumentos: list[Nodo] = field(default_factory=list)

    def etiqueta(self) -> str:
        return f"Accion({self.nombre})"

    def hijos(self) -> list[Nodo]:
        return list(self.argumentos)


@dataclass
class NodoSi(Nodo):
    ramas: list["NodoRama"] = field(default_factory=list)
    sino: list[Nodo] | None = None

    def etiqueta(self) -> str:
        return "Si"

    def hijos(self) -> list[Nodo]:
        hijos: list[Nodo] = list(self.ramas)
        if self.sino is not None:
            hijos.append(NodoSino(self.sino))
        return hijos


@dataclass
class NodoRama(Nodo):
    condicion: Nodo
    cuerpo: list[Nodo] = field(default_factory=list)

    def etiqueta(self) -> str:
        return "Rama"

    def hijos(self) -> list[Nodo]:
        return [self.condicion, *self.cuerpo]


@dataclass
class NodoSino(Nodo):
    cuerpo: list[Nodo] = field(default_factory=list)

    def etiqueta(self) -> str:
        return "Sino"

    def hijos(self) -> list[Nodo]:
        return list(self.cuerpo)


@dataclass
class NodoMientras(Nodo):
    condicion: Nodo
    cuerpo: list[Nodo] = field(default_factory=list)

    def etiqueta(self) -> str:
        return "Mientras"

    def hijos(self) -> list[Nodo]:
        return [self.condicion, *self.cuerpo]


@dataclass
class NodoRepetir(Nodo):
    cuerpo: list[Nodo] = field(default_factory=list)
    condicion: Nodo | None = None

    def etiqueta(self) -> str:
        return "Repetir"

    def hijos(self) -> list[Nodo]:
        hijos: list[Nodo] = list(self.cuerpo)
        if self.condicion is not None:
            hijos.append(self.condicion)
        return hijos


# ----------------------------------------------------------------------
# Expresiones
# ----------------------------------------------------------------------
@dataclass
class NodoBinario(Nodo):
    operador: str
    izquierda: Nodo
    derecha: Nodo

    def etiqueta(self) -> str:
        return f"Binario({self.operador})"

    def hijos(self) -> list[Nodo]:
        return [self.izquierda, self.derecha]


@dataclass
class NodoUnario(Nodo):
    operador: str
    operando: Nodo

    def etiqueta(self) -> str:
        return f"Unario({self.operador})"

    def hijos(self) -> list[Nodo]:
        return [self.operando]


@dataclass
class NodoNumero(Nodo):
    valor: float | int
    unidad: str | None = None

    def etiqueta(self) -> str:
        return f"Numero({self.valor}{' ' + self.unidad if self.unidad else ''})"


@dataclass
class NodoCadena(Nodo):
    valor: str

    def etiqueta(self) -> str:
        return f'Cadena("{self.valor}")'


@dataclass
class NodoBooleano(Nodo):
    valor: bool

    def etiqueta(self) -> str:
        return f"Booleano({'verdadero' if self.valor else 'falso'})"


@dataclass
class NodoIdentificador(Nodo):
    nombre: str

    def etiqueta(self) -> str:
        return f"Identificador({self.nombre})"


@dataclass
class NodoSensor(Nodo):
    nombre: str

    def etiqueta(self) -> str:
        return f"Sensor({self.nombre})"


# ----------------------------------------------------------------------
# Impresion del arbol
# ----------------------------------------------------------------------
def dibujar_arbol(nodo: Nodo) -> str:
    """Devuelve una representacion ASCII del arbol sintactico."""
    lineas = [nodo.etiqueta()]
    _dibujar_hijos(nodo, "", lineas)
    return "\n".join(lineas)


def _dibujar_hijos(nodo: Nodo, prefijo: str, lineas: list[str]) -> None:
    hijos = nodo.hijos()
    for indice, hijo in enumerate(hijos):
        ultimo = indice == len(hijos) - 1
        conector = "└── " if ultimo else "├── "
        lineas.append(prefijo + conector + hijo.etiqueta())
        extension = "    " if ultimo else "│   "
        _dibujar_hijos(hijo, prefijo + extension, lineas)
