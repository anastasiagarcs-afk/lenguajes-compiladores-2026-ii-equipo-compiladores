# AERIX — Especificación léxica

**Producto:** Tema 2, Actividad III — DSL para sistemas ciberfísicos de vuelo
**Lenguaje:** AERIX (`*.dsl`)
**Equipo:** Equipo de Compiladores 2026-II — UNEG — Período 2026-II

Este documento define el alfabeto, los tokens y las reglas de formación del analizador léxico de AERIX. Corresponde al requisito *"Especificación del Alfabeto y Reglas Léxicas"* del lineamiento de la Actividad III.

---

## 1. Alcance

El analizador léxico de AERIX transforma el flujo de caracteres de un archivo `.dsl` en una secuencia de tokens. Su salida es la entrada del analizador sintáctico descrito en `especificacion_sintactica.md`.

Reglas generales:

| Aspecto | Decisión |
|---|---|
| Codificación | UTF-8 |
| Sensibilidad a mayúsculas | Sí. `Altitud` y `altitud` son identificadores distintos |
| Espacios y tabulaciones | Se descartan, no generan token |
| Indentación | Estética. **No** es significativa y no produce tokens |
| Salto de línea | **Sí** es un token (`NL`) y separa sentencias |
| Comentarios | `#` hasta el final de la línea, se descartan |
| Sentencias por línea | Exactamente una. No existe `;` como terminador |

> Decisión de diseño: a diferencia de Python, AERIX no emite tokens de indentación. El cierre de bloques es explícito mediante palabras clave (`fin_si`, `fin_mientras`, `fin_mision`), lo que hace el lenguaje robusto frente a errores de sangría y simplifica el análisis.

---

## 2. Alfabeto

Los caracteres admitidos son:

| Categoría | Conjunto |
|---|---|
| Letras latinas | `A-Z`, `a-z` |
| Letras acentuadas y ñ | `ÁÉÍÓÚÜÑ áéíóúüñ` |
| Dígitos | `0-9` |
| Signos de identificador | `_` |
| Operadores y delimitadores | `= + - * / < > ! ( ) , : .` |
| Símbolos de unidad | `% °` |
| Literales de cadena | `"` y `\` |
| Separadores | espacio, tabulador, retorno de carro, salto de línea |
| Comentario | `#` |

Cualquier otro carácter (incluidos `{ } [ ] ; & |` y símbolos no listados) es un **error léxico**.

---

## 3. Reglas de formación (expresiones regulares)

```text
NL          ::= "\n"
ESPACIO     ::= [ \t\r]+                        (descartado)
COMENTARIO  ::= "#" [^\n]*                      (descartado; el NL siguiente sí se emite)
NUMERO      ::= DIGITOS ( "." DIGITOS )? UNIDAD?
UNIDAD      ::= "m/s" | "m" | "s" | "%" | "V" | "°C"
CADENA      ::= '"' ( [^"\\\n] | "\\" [n t " \\] )* '"'
IDENT       ::= LETRA ( LETRA | DIGITO | "_" )*
LETRA       ::= [A-Za-zÁÉÍÓÚÜÑáéíóúüñ_]
DIGITO      ::= [0-9]
```

Reglas de desambiguación, en este orden:

1. **Comentario** antes que cualquier otra regla.
2. **Cadena** antes que operadores: su contenido no se tokeniza.
3. **Número** con la mayor longitud posible (`400` se lee completo; `1.25` incluye la parte decimal).
4. **Identificador o palabra reservada**: se lee como `IDENT` y luego se consulta la tabla de palabras reservadas. Si coincide exactamente, se emite el token reservado; si no, se emite `IDENT`.
5. **Operador o delimitador** de mayor longitud: `==`, `!=`, `<=`, `>=` antes que `=`, `!`, `<`, `>`.
6. **Desconocido**: error léxico.

---

## 4. Unidades de medida

Los literales numéricos pueden llevar una unidad **inmediatamente adyacente**, sin espacio intermedio. Esta restricción elimina la ambigüedad entre `3.5 m` (número seguido de identificador) y una magnitud.

| Unidad | Significado | Ejemplo válido |
|---|---|---|
| `m` | longitud en metros | `3.5m`, `120m` |
| `s` | tiempo en segundos | `2s` |
| `%` | porcentaje de carga | `18%` |
| `V` | voltaje | `12.4V` |
| `°C` | temperatura | `35°C` |
| `m/s` | velocidad | `1.2m/s` |

Sin sufijo, el número es una **magnitud pura** (`400`, `3.5`), válida para contadores y comparaciones adimensionales.

Consecuencias:

- `18 %` es **error léxico**: el signo `%` solo se reconoce pegado a un número.
- `3.5kg` es **error léxico**: `kg` no pertenece al conjunto de unidades.
- El operador de módulo se escribe `mod` y no `%`, precisamente para liberar el símbolo `%` como unidad.

El token `NUMERO` conserva dos atributos: `valor` (numérico) y `unidad` (texto o nulo).

---

## 5. Catálogo de tokens

### 5.1 Literales e identificadores

| Token | Descripción | Ejemplo |
|---|---|---|
| `NUMERO` | Entero, decimal o con unidad | `400`, `3.5`, `18%`, `1.2m/s` |
| `CADENA` | Cadena entre comillas dobles con escapes | `"obstaculo detectado"` |
| `IDENT` | Identificador de usuario | `bateria_critica`, `destino_x`, `umbral` |

### 5.2 Palabras reservadas (39)

Son lexemas reservados: no pueden usarse como identificadores de usuario.

| Categoría | Tokens |
|---|---|
| Estructura del programa | `mision`, `fin_mision`, `variable`, `constante`, `verdadero`, `falso` |
| Control | `si`, `entonces`, `sino_si`, `sino`, `fin_si`, `mientras`, `hacer`, `fin_mientras`, `repetir`, `hasta` |
| Operadores lógicos y aritméticos | `y`, `o`, `no`, `mod` |
| Actuación de vuelo | `armar_motores`, `desarmar_motores`, `despegar`, `aterrizar_seguro`, `mover_a`, `girar_a`, `mantener_posicion`, `activar_retorno_base`, `liberar_carga`, `esperar` |
| Sensores y telemetría | `leer_altitud`, `leer_bateria`, `distancia_obstaculo`, `leer_orientacion`, `leer_velocidad`, `leer_temperatura`, `leer_x`, `leer_y` |
| Registro de eventos | `registrar_evento` |

Las nueve primitivas exigidas por el lineamiento (`armar_motores`, `despegar`, `aterrizar_seguro`, `mover_a`, `leer_altitud`, `leer_bateria`, `distancia_obstaculo`, `activar_retorno_base`, `liberar_carga`) están presentes con su nombre exacto.

### 5.3 Operadores

| Token | Uso | Aridad |
|---|---|---|
| `=` | Asignación | binario |
| `==`, `!=` | Igualdad y desigualdad | binario |
| `<`, `<=`, `>`, `>=` | Orden | binario |
| `+`, `-` | Suma, resta y signo negativo | binario / unario |
| `*`, `/` | Producto y cociente | binario |
| `mod` | Módulo (palabra reservada) | binario |
| `y`, `o` | Conjunción y disyunción | binario |
| `no` | Negación | unario |

### 5.4 Delimitadores

| Token | Uso |
|---|---|
| `(` `)` | Agrupación de expresiones y lista de argumentos |
| `,` | Separación de argumentos |
| `:` | Cierre de la cabecera `mision <nombre>:` |
| `NL` | Fin de sentencia |

---

## 6. Errores léxicos

Todo error debe reportarse con línea y columna, y el análisis se detiene en el primer error.

| Caso | Ejemplo | Mensaje |
|---|---|---|
| Carácter no reconocido | `a = b ;` | `carácter no válido ';'` |
| Cadena sin cerrar | `registrar_evento("fin)` | `cadena sin cerrar` |
| Número mal formado | `1.2.3` | `número mal formado` |
| Unidad desconocida | `3.5kg` | `unidad no reconocida 'kg'` |
| Porcentaje separado | `18 %` | `'%' solo es válido como sufijo de número` |

---

## 7. Ejemplo de tokenización

Entrada:

```text
mision inspeccion:
    variable umbral = 3.5m        # distancia mínima
    si distancia_obstaculo() < umbral entonces
        mantener_posicion()
    fin_si
fin_mision
```

Salida (resumida):

| Línea | Tokens |
|---|---|
| 1 | `mision` `IDENT(inspeccion)` `:` `NL` |
| 2 | `variable` `IDENT(umbral)` `=` `NUMERO(3.5, m)` `NL` |
| 3 | `si` `distancia_obstaculo` `(` `)` `<` `IDENT(umbral)` `entonces` `NL` |
| 4 | `mantener_posicion` `(` `)` `NL` |
| 5 | `fin_si` `NL` |
| 6 | `fin_mision` `NL` |

El comentario de la línea 2 no produce token; el `NL` de esa línea sí se emite.

---

## 8. Correspondencia con el lineamiento

| Requisito del lineamiento | Dónde se cumple |
|---|---|
| Listado exhaustivo de tokens válidos | §5 |
| Delimitadores (paréntesis, comas, bloques o terminadores) | §5.4 y §1 |
| Operadores relacionales y lógicos | §5.3 |
| Literales numéricos enteros, decimales, con unidad o magnitud pura | §4 y §5.1 |
| Literales de cadena y booleanos | §5.1 y `verdadero`/`falso` en §5.2 |
| Identificadores de usuario vs. lexemas reservados | §3, regla 4, y §5.2 |
| Tratamiento de elementos irrelevantes | §1 (espacios, comentarios e indentación) |
