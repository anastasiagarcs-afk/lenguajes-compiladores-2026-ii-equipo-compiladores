# AERIX — Especificación sintáctica

**Producto:** Tema 2, Actividad III — DSL para sistemas ciberfísicos de vuelo
**Lenguaje:** AERIX (`*.dsl`)
**Depende de:** `especificacion_lexica.md` (tokens, unidades y palabras reservadas)

Este documento define la gramática formal de AERIX, la precedencia de operadores, las restricciones semánticas básicas y los árboles de ejemplo. Corresponde al requisito *"Análisis Sintáctico: gráficar o documentar mediante la notación formal disponible la jerarquía sintáctica de las estructuras de control esenciales"*.

---

## 1. Convenciones de la notación

| Símbolo | Significado |
|---|---|
| `::=` | Producción |
| `{ X }` | Cero o más repeticiones de `X` |
| `[ X ]` | `X` opcional |
| `X \| Y` | Alternativa |
| `"texto"` | Terminal (token o palabra reservada) |
| `MAYÚSCULAS` | Token del analizador léxico (`IDENT`, `NUMERO`, `CADENA`, `NL`, `EOF`) |
| `NL` | Token de salto de línea |

La gramática es adecuada para un analizador de **descenso recursivo**. Las expresiones se resuelven por niveles de precedencia (§3) y el resto de las producciones es prácticamente LL(1): cada sentencia se distingue por su primera palabra reservada.

---

## 2. Gramática completa

```ebnf
(* ---------- Programa ---------- *)
programa      ::= "mision" IDENT ":" separador
                  { sentencia }
                  "fin_mision" [ separador ] EOF

separador     ::= NL { NL }

(* ---------- Sentencias ---------- *)
sentencia     ::= sentencia_simple NL
                | condicional
                | bucle

sentencia_simple ::= declaracion
                   | asignacion
                   | accion

declaracion   ::= ( "variable" | "constante" ) IDENT "=" expresion

asignacion    ::= IDENT "=" expresion

(* ---------- Condicional ---------- *)
condicional   ::= "si" expresion "entonces" separador
                  { sentencia }
                  { "sino_si" expresion "entonces" separador { sentencia } }
                  [ "sino" separador { sentencia } ]
                  "fin_si" NL

(* ---------- Bucles ---------- *)
bucle         ::= "mientras" expresion "hacer" separador
                  { sentencia }
                  "fin_mientras" NL
                | "repetir" separador
                  { sentencia }
                  "hasta" expresion NL

(* ---------- Acciones de vuelo (no retornan valor) ---------- *)
accion        ::= accion_sin_args
                | "despegar"      "(" expresion ")"
                | "mover_a"       "(" expresion "," expresion "," expresion ")"
                | "girar_a"       "(" expresion ")"
                | "esperar"       "(" expresion ")"
                | "registrar_evento" "(" CADENA ")"

accion_sin_args ::= ( "armar_motores"
                    | "desarmar_motores"
                    | "aterrizar_seguro"
                    | "mantener_posicion"
                    | "activar_retorno_base"
                    | "liberar_carga" ) "(" ")"

(* ---------- Sensores (retornan valor) ---------- *)
sensor        ::= ( "leer_altitud"
                  | "leer_bateria"
                  | "distancia_obstaculo"
                  | "leer_orientacion"
                  | "leer_velocidad"
                  | "leer_temperatura"
                  | "leer_x"
                  | "leer_y" ) "(" ")"

(* ---------- Expresiones ---------- *)
expresion     ::= expr_o
expr_o        ::= expr_y { "o" expr_y }
expr_y        ::= expr_no { "y" expr_no }
expr_no       ::= "no" expr_no | expr_rel
expr_rel      ::= expr_arit [ ( "==" | "!=" | "<" | "<=" | ">" | ">=" ) expr_arit ]
expr_arit     ::= expr_termino { ( "+" | "-" ) expr_termino }
expr_termino  ::= expr_unario { ( "*" | "/" | "mod" ) expr_unario }
expr_unario   ::= [ "-" ] primario
primario      ::= NUMERO
                | CADENA
                | "verdadero"
                | "falso"
                | IDENT
                | sensor
                | "(" expresion ")"
```

---

## 3. Precedencia y asociatividad

De mayor a menor prioridad:

| Nivel | Operadores | Asociatividad |
|---|---|---|
| 1 | `( )`, `sensor` | — |
| 2 | `-` unario | derecha |
| 3 | `*`, `/`, `mod` | izquierda |
| 4 | `+`, `-` | izquierda |
| 5 | `==`, `!=`, `<`, `<=`, `>`, `>=` | **no asociativos** |
| 6 | `no` | derecha |
| 7 | `y` | izquierda |
| 8 | `o` | izquierda |

Consecuencias:

- `2 + 3 * 4` equivale a `2 + (3 * 4)`.
- `a < b < c` es **error sintáctico**: las comparaciones no se encadenan.
- `no a y b` equivale a `(no a) y b`.
- `-3 + 5` equivale a `(-3) + 5`.

---

## 4. Restricciones semánticas

La gramática acepta construcciones que el análisis semántico debe rechazar o interpretar:

| Restricción | Regla |
|---|---|
| `mision` | El nombre debe ser único en el archivo. Un archivo contiene exactamente una misión |
| `constante` | No puede reasignarse después de la declaración |
| `variable` | Debe declararse antes de usarse; no se permite redeclarar en el mismo bloque |
| Bloques | `si`, `sino_si`, `sino`, `mientras` y `repetir` **no** crean ámbitos propios: las variables viven en la misión |
| Unidades | Solo se comparan y suman magnitudes con la misma unidad, o magnitudes puras entre sí. `3.5m < 18%` es error de tipos |
| `despegar` | Recibe una magnitud de longitud (`m` o pura) |
| `mover_a` | Recibe tres longitudes |
| `girar_a` | Recibe un ángulo en grados (magnitud pura) |
| `esperar` | Recibe un tiempo (`s` o pura) |
| `registrar_evento` | Recibe una cadena literal |
| Condiciones | `si` y `mientras` exigen una expresión booleana |
| Acción como expresión | Usar una acción en una expresión es error (`variable x = despegar(2m)` no es válido) |
| Expresión como sentencia | Escribir `leer_bateria()` sola en una línea es error: una sentencia debe ser declaración, asignación o acción |

> Decisión de diseño: AERIX **no tiene subprogramas definidos por el usuario**. La unidad de composición es la misión y sus bloques de control; las operaciones disponibles son las primitivas del *flight controller*. Esto mantiene la gramática pequeña y verificable, y concentra la expresividad en el dominio de vuelo.

---

## 5. Ejemplo de programa

```text
mision patrulla_norte:

    variable umbral_obstaculo = 3.5m
    variable bateria_critica = 18%

    armar_motores()
    despegar(12m)

    mientras leer_bateria() > bateria_critica hacer
        si distancia_obstaculo() < umbral_obstaculo entonces
            mantener_posicion()
            despegar(leer_altitud() + 2m)
            registrar_evento("evasion por obstaculo")
        sino_si leer_temperatura() > 45°C entonces
            registrar_evento("pack caliente")
        sino
            mover_a(leer_x() + 5m, leer_y(), leer_altitud())
        fin_si
    fin_mientras

    aterrizar_seguro()
    desarmar_motores()

fin_mision
```

---

## 6. Derivación de una estructura condicional

Sentencia:

```text
si distancia_obstaculo() < umbral entonces
    mantener_posicion()
fin_si
```

Derivación por la izquierda (resumida):

```text
sentencia
⇒ condicional
⇒ "si" expresion "entonces" separador { sentencia } "fin_si" NL
⇒ "si" expr_o "entonces" ...
⇒ "si" expr_y "entonces" ...
⇒ "si" expr_no "entonces" ...
⇒ "si" expr_rel "entonces" ...
⇒ "si" expr_arit "<" expr_arit "entonces" ...
⇒ "si" sensor "<" IDENT "entonces" separador { sentencia } "fin_si" NL
⇒ "si" distancia_obstaculo "(" ")" "<" umbral "entonces" NL
   accion "(" ")" NL "fin_si" NL
⇒ si distancia_obstaculo ( ) < umbral entonces
      mantener_posicion ( )
  fin_si
```

Árbol sintáctico:

```text
Condicional
├── Condicion
│   └── Comparacion (<)
│       ├── Sensor(distancia_obstaculo)
│       └── Identificador(umbral)
├── Bloque
│   └── Accion(mantener_posicion)
├── RamaSinoSi: (ninguna)
└── RamaSino: (ninguna)
```

---

## 7. Nodos del árbol (contrato para el intérprete)

| Producción | Nodo |
|---|---|
| `programa` | `NodoMision(nombre, cuerpo)` |
| `declaracion` | `NodoDeclaracion(tipo, nombre, expresion)` |
| `asignacion` | `NodoAsignacion(nombre, expresion)` |
| `accion` | `NodoAccion(nombre, argumentos)` |
| `condicional` | `NodoSi(ramas, sino)` |
| `bucle` | `NodoMientras(condicion, cuerpo)` / `NodoRepetir(cuerpo, condicion)` |
| `expresion` binaria | `NodoBinario(operador, izquierda, derecha)` |
| `expr_unario` / `expr_no` | `NodoUnario(operador, operando)` |
| `primario` | `NodoNumero(valor, unidad)`, `NodoCadena`, `NodoBooleano`, `NodoIdentificador`, `NodoSensor(nombre)` |

---

## 8. Correspondencia con el lineamiento

| Requisito | Dónde se cumple |
|---|---|
| Notación formal de la jerarquía sintáctica | §2 (EBNF completa) |
| Estructura condicional con `si … entonces … sino_si … sino … fin_si` | §2, §5 y §6 |
| Estructura iterativa `mientras … hacer … fin_mientras` | §2 y §5 |
| Estructura iterativa alternativa `repetir … hasta` | §2 |
| Definición de subprogramas | §4: la misión es la unidad de composición; no hay funciones de usuario |
| Expresiones y operadores | §2 y §3 |
