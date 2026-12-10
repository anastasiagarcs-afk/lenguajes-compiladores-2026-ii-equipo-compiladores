# Actividad III — AERIX: diseño de un DSL para sistemas ciberfísicos de vuelo

> Capítulo listo para incorporar al informe como sección **2.3**. Las tablas
> (4 a 16) y las figuras (1 a 3) están numeradas de forma continua para que
> encajen después de las Actividades I y II.

---

## 2.3.1 Planteamiento del problema de interfaz hombre-máquina

El pilotaje de un vehículo aéreo no tripulado (UAV) multirrotor combina dos
problemas distintos que suelen confundirse en una misma interfaz. El primero es
**de actuación**: traducir una intención de vuelo en consignas de bajo nivel
—revoluciones por minuto de cuatro motores brushless, deflexión de superficies,
ganancia de lazos PID— que el *flight controller* ejecuta en escalas de
milisegundos. El segundo es **de supervisión**: decidir, con la telemetría
disponible, si la misión debe continuar, modificarse o abortarse.

La interfaz tradicional expone el primer problema al operador. Un piloto escribe
o dibuja waypoints y la estación de tierra traduce esas órdenes a comandos de
MAVLink; la seguridad depende de que el operador humano interprete en tiempo real
la batería, la temperatura del pack, la distancia a obstáculos y la calidad del
enlace. Este esquema falla en tres frentes documentados por la práctica
operativa: (i) la **latencia cognitiva** del operador frente a eventos que
ocurren en cientos de milisegundos; (ii) la **pérdida de enlace**, que deja al
vehículo sin supervisión y obliga a depender de un modo de fallo preprogramado; y
(iii) la **inconsistencia semántica** de las órdenes, porque una altitud en pies,
en metros o como porcentaje de batería se representan con el mismo tipo de dato
desnudo y el error solo se descubre en vuelo.

La Actividad III se aborda, por tanto, como un problema de **diseño de lenguaje**
y no de interfaz gráfica. AERIX (*Aerial Expressiveness for Robot Intelligence,
eXtended*) es un lenguaje de dominio específico cuyo programa es una **misión**:
una secuencia de sentencias declarativas de alto nivel que el *flight controller*
interpreta sobre los subsistemas del vehículo. El operador describe **qué debe
hacer la misión ante cada condición**, y el lenguaje garantiza que las condiciones
se evalúen en el vehículo, sin depender del enlace ni de la reacción humana.

Tres propiedades guían el diseño:

| Propiedad | Traducción en el lenguaje |
|---|---|
| **Seguridad operacional** | El cierre de misión (`aterrizar_seguro`, `desarmar_motores`) es explícito y el intérprete valida que no se desarme en vuelo |
| **Expresividad del dominio** | Las nueve primitivas exigidas son palabras reservadas, no bibliotecas externas |
| **Verificabilidad estática** | Las magnitudes llevan unidad en el literal, de modo que sumar metros con porcentajes es un error detectable antes de volar |

---

## 2.3.2 Del sistema físico al vocabulario del lenguaje

El lineamiento define cinco subsistemas integrados. La Tabla 4 muestra cómo
cada uno se convierte en primitivas del lenguaje; el vocabulario no es arbitrario,
sino que se deriva del hardware que el *driver* puede gobernar.

**Tabla 4.** *Correspondencia entre subsistemas del sistema ciberfísico y primitivas de AERIX.*

| Subsistema (lineamiento) | Primitivas de AERIX | Tipo |
|---|---|---|
| Propulsión y actuación de vuelo | `armar_motores()`, `desarmar_motores()`, `despegar(altitud)`, `mover_a(x, y, z)`, `girar_a(grados)`, `mantener_posicion()`, `aterrizar_seguro()` | Acción |
| IMU / GNSS / LiDAR | `leer_altitud()`, `leer_x()`, `leer_y()`, `leer_orientacion()`, `leer_velocidad()` | Sensor |
| Telemetría energética (LiPo) | `leer_bateria()`, `leer_temperatura()` | Sensor |
| Proximidad y obstáculos | `distancia_obstaculo()` | Sensor |
| Carga útil y actuadores de misión | `liberar_carga()`, `registrar_evento(texto)`, `activar_retorno_base()` | Acción |

La distinción **acción / sensor** es estructural y no accesoria: una acción no
devuelve valor y por tanto no puede aparecer dentro de una expresión; un sensor
devuelve una magnitud y por tanto no puede ocupar el lugar de una sentencia. El
análisis sintáctico rechaza ambas violaciones (véase §2.3.5), lo que elimina una
familia completa de errores de programación de vuelo.

---

## 2.3.3 Especificación del alfabeto y reglas léxicas

### Reglas generales

**Tabla 5.** *Decisiones léxicas de AERIX.*

| Aspecto | Decisión | Justificación |
|---|---|---|
| Codificación | UTF-8 | Permite `°C` y letras acentuadas en identificadores |
| Sensibilidad a mayúsculas | Sí | `Altitud` y `altitud` son identificadores distintos |
| Espacios y tabulaciones | Se descartan | No generan token |
| Indentación | **No significativa** | El cierre de bloque es explícito por palabra clave |
| Salto de línea | **Es un token** (`NL`) | Separa sentencias sin necesidad de `;` |
| Comentarios | `#` hasta fin de línea | Se descartan; el `NL` siguiente sí se emite |
| Sentencias por línea | Exactamente una | El `NL` es el terminador |

### Alfabeto

Letras latinas (`A-Z`, `a-z`), letras acentuadas y `ñ`, dígitos (`0-9`), guion
bajo (`_`), operadores y delimitadores (`= + - * / < > ! ( ) , : .`), símbolos
de unidad (`%`, `°`), comillas dobles y barra invertida para cadenas, y los
separadores habituales. Cualquier otro carácter —incluidos `{ } [ ] ; & |`— es
**error léxico**. La ausencia de llaves y de punto y coma es deliberada: el
lenguaje no ofrece dos formas de delimitar un bloque.

### Expresiones regulares de los tokens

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

El orden de desambiguación es: comentario, cadena, número (con la mayor longitud
posible), identificador o palabra reservada, operador de mayor longitud (`==`,
`!=`, `<=`, `>=` antes que `=`, `!`, `<`, `>`) y, por último, error. La regla del
identificador es la habitual de los lenguajes imperativos; la diferencia está en
que el lexema se contrasta después contra una tabla de 39 palabras reservadas.

### Unidades de medida

**Tabla 6.** *Unidades reconocidas y ejemplos válidos.*

| Unidad | Significado | Ejemplo |
|---|---|---|
| `m` | longitud | `3.5m`, `120m` |
| `s` | tiempo | `2s` |
| `%` | porcentaje de carga | `18%` |
| `V` | voltaje de celda | `12.4V` |
| `°C` | temperatura de pack | `35°C` |
| `m/s` | velocidad relativa | `1.2m/s` |
| (ninguna) | magnitud pura | `400`, `3.5` |

La unidad debe ir **pegada** al literal: `3.5 m` es un número seguido de un
identificador, y `18 %` es un error léxico porque `%` solo se reconoce como
sufijo numérico. Esta rigidez, que en un lenguaje de propósito general sería una
incomodidad, aquí es una ventaja: el lexema transporta la magnitud y el evaluador
puede comprobar compatibilidad dimensional sin análisis de flujo de datos.

De ahí la decisión de escribir el módulo como `mod` y no como `%`: el símbolo
queda liberado como unidad de carga. Es un ejemplo concreto de cómo una
restricción del dominio (todo porcentaje de batería es una magnitud física)
condiciona la morfología del lenguaje.

### Catálogo de tokens

**Tabla 7.** *Tokens de AERIX.*

| Token | Descripción | Ejemplo |
|---|---|---|
| `NUMERO` | Entero, decimal o con unidad; conserva `valor` y `unidad` | `400`, `3.5`, `18%`, `1.2m/s` |
| `CADENA` | Cadena entre comillas con escapes `\n \t \" \\` | `"obstaculo detectado"` |
| `IDENT` | Identificador de usuario | `bateria_critica`, `destino_x` |
| `(` `)` | Agrupación y lista de argumentos | `despegar(12m)` |
| `,` | Separación de argumentos | `mover_a(x, y, z)` |
| `:` | Cierre de la cabecera de misión | `mision patrulla:` |
| `NL` | Fin de sentencia | — |
| `=` | Asignación | `ciclos = ciclos + 1` |
| `==` `!=` `<` `<=` `>` `>=` | Operadores relacionales | `leer_bateria() < 18%` |
| `+` `-` `*` `/` | Aritméticos; `-` también unario | `leer_altitud() + 2m` |
| `mod` | Módulo (palabra reservada) | `ciclos mod 2` |
| `y` `o` `no` | Lógicos | `mision_activa y ciclos < 20` |

**Tabla 8.** *Las 39 palabras reservadas, por categoría.*

| Categoría | Palabras |
|---|---|
| Estructura del programa | `mision`, `fin_mision`, `variable`, `constante`, `verdadero`, `falso` |
| Control | `si`, `entonces`, `sino_si`, `sino`, `fin_si`, `mientras`, `hacer`, `fin_mientras`, `repetir`, `hasta` |
| Operadores | `y`, `o`, `no`, `mod` |
| Actuación de vuelo | `armar_motores`, `desarmar_motores`, `despegar`, `aterrizar_seguro`, `mover_a`, `girar_a`, `mantener_posicion`, `activar_retorno_base`, `liberar_carga`, `esperar` |
| Sensores y telemetría | `leer_altitud`, `leer_bateria`, `distancia_obstaculo`, `leer_orientacion`, `leer_velocidad`, `leer_temperatura`, `leer_x`, `leer_y` |
| Registro | `registrar_evento` |

La diferenciación entre identificador de usuario y lexema reservado es total:
ninguna palabra de la tabla puede usarse como nombre de variable, y ningún
identificador de usuario puede coincidir con una primitiva. Las nueve primitivas
exigidas por el lineamiento aparecen con su nombre exacto.

### Ejemplo de tokenización real

Salida del analizador sobre tres líneas de `escenario_A.dsl`:

**Tabla 9.** *Tokens producidos para las líneas 1, 10 y 29 de `escenario_A.dsl`.*

| Línea:col | Token | Valor |
|---|---|---|
| 1:1 | `mision` | — |
| 1:8 | `IDENT` | `patrulla_perimetral` |
| 1:27 | `:` | — |
| 1:28 | `NL` | — |
| 10:5 | `constante` | — |
| 10:15 | `IDENT` | `umbral_obstaculo` |
| 10:32 | `=` | — |
| 10:34 | `NUMERO` | `3.5` unidad `m` |
| 10:38 | `NL` | — |
| 29:5 | `mientras` | — |
| 29:14 | `IDENT` | `mision_activa` |
| 29:28 | `y` | — |
| 29:30 | `IDENT` | `ciclos` |
| 29:37 | `<` | — |
| 29:39 | `IDENT` | `limite_ciclos` |
| 29:53 | `hacer` | — |
| 29:58 | `NL` | — |

El programa completo produce **255 tokens** (`escenario_A.dsl`) y **361 tokens**
(`escenario_B.dsl`), incluido el centinela `EOF`.

---

## 2.3.4 Palabras clave obligatorias y estructuras de control

**Tabla 10.** *Correspondencia con las palabras clave exigidas por el lineamiento.*

| Requisito del lineamiento | Implementación en AERIX |
|---|---|
| `armar_motores` | `armar_motores()` |
| `despegar(altitud_m)` | `despegar(12m)` / `despegar(altitud_objetivo)` |
| `aterrizar_seguro` | `aterrizar_seguro()` |
| `mover_a(x, y, z)` | `mover_a(destino_x, destino_y, altitud_objetivo)` |
| `leer_altitud()` | `leer_altitud()` |
| `leer_bateria()` | `leer_bateria()` |
| `distancia_obstaculo()` | `distancia_obstaculo()` |
| `activar_retorno_base()` | `activar_retorno_base()` |
| `liberar_carga()` | `liberar_carga()` |
| Condicional `si … entonces … sino_si … sino … fin_si` | Implementado completo, con ramas múltiples |
| Iterativo `mientras … hacer … fin_mientras` | Implementado |
| Iterativo alternativo `repetir … hasta` | Implementado |

Se añadieron cinco primitivas no exigidas pero necesarias para que los
escenarios sean expresables sin trucos: `desarmar_motores()`, `girar_a()`,
`mantener_posicion()`, `esperar()` y los sensores `leer_x`, `leer_y`,
`leer_orientacion`, `leer_velocidad`, `leer_temperatura`. Sin `desarmar_motores`
no sería posible cumplir la exigencia de "no dejar motores armados
indebidamente"; sin `leer_x`/`leer_y` la patrulla no podría desplazarse.

---

## 2.3.5 Gramática y jerarquía sintáctica

La gramática se expresa en EBNF y es adecuada para análisis por **descenso
recursivo**: cada sentencia se distingue por su primera palabra reservada, y las
expresiones se resuelven por niveles de precedencia.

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

**Tabla 11.** *Precedencia y asociatividad.*

| Nivel | Operadores | Asociatividad |
|---|---|---|
| 1 | `( )`, sensor | — |
| 2 | `-` unario | derecha |
| 3 | `*`, `/`, `mod` | izquierda |
| 4 | `+`, `-` | izquierda |
| 5 | `==`, `!=`, `<`, `<=`, `>`, `>=` | **no asociativos** |
| 6 | `no` | derecha |
| 7 | `y` | izquierda |
| 8 | `o` | izquierda |

La no asociatividad de las comparaciones convierte `a < b < c` en un error
sintáctico en lugar de una expresión de resultado sorprendente, como ocurre en
lenguajes que la aceptan por herencia de C.

### Jerarquía sintáctica de una estructura de control

Derivación por la izquierda de la condición de batería de `escenario_A.dsl`:

```text
condicional
⇒ "si" expresion "entonces" separador { sentencia } "fin_si" NL
⇒ "si" expr_o "entonces" …
⇒ "si" expr_rel "entonces" …
⇒ "si" expr_arit "<" expr_arit "entonces" …
⇒ "si" sensor "<" IDENT "entonces" separador { sentencia } "fin_si" NL
⇒ si leer_bateria ( ) < bateria_critica entonces
      asignacion NL …
  fin_si NL
```

Su árbol sintáctico, generado por el analizador sobre el programa real:

```text
Si
├── Rama
│   ├── Binario(<)
│   │   ├── Sensor(leer_bateria)
│   │   └── Identificador(bateria_critica)
│   ├── Asignacion(mision_activa)
│   │   └── Booleano(falso)
│   ├── Accion(registrar_evento)
│   │   └── Cadena("bateria critica: se aborta la ruta")
│   └── Accion(activar_retorno_base)
├── Rama
│   ├── Binario(>)
│   │   ├── Sensor(leer_temperatura)
│   │   └── Identificador(temperatura_maxima)
│   └── …
└── Sino
    ├── Accion(mover_a)
    │   ├── Binario(+)
    │   │   ├── Sensor(leer_x)
    │   │   └── Identificador(paso_patrulla)
    │   ├── Sensor(leer_y)
    │   └── Sensor(leer_altitud)
    └── Mientras
        └── …
```

**Figura 1.** *Árbol sintáctico del bucle principal de `escenario_A.dsl`
(recorte). El árbol completo tiene 94 líneas y el de `escenario_B.dsl`, 143.*

El anidamiento del `Mientras` de evasión dentro del `Sino` del condicional de
batería se obtiene sin ambigüedad porque cada bloque termina con su propia
palabra clave: no hay "dangling else" ni dependencia de la sangría.

### Restricciones semánticas declaradas en la gramática

La gramática acepta construcciones que el análisis semántico debe rechazar; el
lenguaje las hace explícitas para que el intérprete las reporte con línea:

| Restricción | Regla |
|---|---|
| Misión | Exactamente una por archivo; nombre único |
| `constante` | No se reasigna |
| `variable` | Se declara antes de usarse; no se redeclara |
| Ámbitos | Los bloques **no** crean ámbito: las variables viven en la misión |
| Unidades | Solo se suman y comparan magnitudes homogéneas o puras entre sí |
| `despegar` | Exige longitud (`m` o pura) |
| `mover_a` | Exige tres longitudes |
| `girar_a` | Exige magnitud pura (grados) |
| `esperar` | Exige tiempo (`s` o puro) |
| `registrar_evento` | Exige cadena literal |
| Condiciones | `si` y `mientras` exigen expresión booleana |
| Acción como expresión | `variable x = despegar(2m)` es error |
| Sensor como sentencia | `leer_bateria()` sola es error |

---

## 2.3.6 Escenario operativo A: evasión dinámica y batería crítica

El programa completo se transcribe a continuación (73 líneas).

```text
mision patrulla_perimetral:

    # ---------------------------------------------------------------
    # Escenario Operativo A
    # Evasion dinamica de obstaculos y gestion critica de bateria
    # en ruta.
    # ---------------------------------------------------------------

    # Parametros de seguridad
    constante umbral_obstaculo = 3.5m
    constante bateria_critica = 18%
    constante temperatura_maxima = 60°C
    constante ascenso_evasion = 2m
    constante paso_patrulla = 5m
    constante altitud_objetivo = 12m
    constante limite_ciclos = 20

    # Estado de la mision
    variable mision_activa = verdadero
    variable ciclos = 0
    variable evasiones = 0

    # Secuencia de despegue
    armar_motores()
    despegar(altitud_objetivo)
    registrar_evento("mision iniciada")

    # Ciclo principal: se repite mientras la mision este activa
    mientras mision_activa y ciclos < limite_ciclos hacer

        # 1. Gestion critica de bateria
        si leer_bateria() < bateria_critica entonces
            mision_activa = falso
            registrar_evento("bateria critica: se aborta la ruta")
            activar_retorno_base()

        # 2. Proteccion termica del pack LiPo
        sino_si leer_temperatura() > temperatura_maxima entonces
            mision_activa = falso
            registrar_evento("pack sobrecalentado: aterrizaje inmediato")

        # 3. Ruta ordinaria de patrulla
        sino
            mover_a(leer_x() + paso_patrulla, leer_y(), leer_altitud())

            # Evasion: se suspende el avance y se asciende hasta
            # que el obstaculo salga del umbral de seguridad
            mientras distancia_obstaculo() < umbral_obstaculo hacer
                mantener_posicion()
                evasiones = evasiones + 1
                registrar_evento("obstaculo bajo el umbral: ascenso compensatorio")
                despegar(leer_altitud() + ascenso_evasion)
                esperar(1s)
            fin_mientras

            # Reevaluacion: si el obstaculo persiste, se regresa a base
            si distancia_obstaculo() < umbral_obstaculo entonces
                mision_activa = falso
                registrar_evento("obstaculo persistente: retorno a base")
                activar_retorno_base()
            fin_si
        fin_si

        ciclos = ciclos + 1
        esperar(1s)
    fin_mientras

    # Cierre seguro: siempre se aterriza y se desarman los motores
    registrar_evento("mision finalizada")
    aterrizar_seguro()
    desarmar_motores()

fin_mision
```

El programa cubre los cuatro requisitos del escenario:

1. **Bucle iterativo mientras la misión esté activa**, con condición compuesta y
   cota adicional (`ciclos < limite_ciclos`) que garantiza terminación incluso si
   la telemetría se estanca.
2. **Consulta de distancia y batería en cada ciclo**, con umbrales de 3.5 m y 18 %
   tal como propone el lineamiento.
3. **Suspensión del avance y ascenso compensatorio** ante obstáculo: se detiene
   con `mantener_posicion()` y se asciende 2 m por iteración hasta que el
   obstáculo supera el umbral.
4. **Aborto seguro con RTL** ante batería crítica, registrando el evento y
   saliendo del ciclo por la bandera `mision_activa`.

Un detalle de diseño relevante: la reevaluación posterior al ascenso vuelve a
preguntar por el obstáculo. Si la maniobra no lo despeja, la misión no insiste
—lo que podría agotar la batería— sino que activa el retorno a base. Esa
**política de fallo** queda escrita en el programa, es auditable y no depende de
la interpretación de un operador.

Resultado de la ejecución (evidencia en `TEMA2/evidencias/tema2_act3_escenario_A.txt`):

**Tabla 12.** *Resultado del escenario A.*

| Métrica | Valor |
|---|---|
| Sentencias de primer nivel | 17 |
| Eventos registrados | 28 |
| Puntos de trayectoria | 43 |
| Evasiones ejecutadas | 2 episodios, 4 ascensos (12→14→16 m y 16→18→20 m) |
| Ciclos del bucle principal | 13 |
| Causa de salida | Batería por debajo de 18 % → RTL |
| Posición final | (52.00, 0.00, 0.00) m |
| Batería final | 9.60 % |
| Temperatura final | 43.60 °C |
| Tiempo simulado | 17.00 s |
| Motores al finalizar | Desarmados |

**Figura 2.** *Trayectoria 3D del escenario A. El color indica el nivel de
batería; las marcas `X` son los obstáculos y el cuadrado rojo, el aterrizaje.
Archivo: `TEMA2/evidencias/tema2_act3_trayectoria_A.png`.*

---

## 2.3.7 Escenario operativo B: entrega en entorno variable

El programa completo se transcribe a continuación (104 líneas).

```text
mision entrega_en_destino:

    # ---------------------------------------------------------------
    # Escenario Operativo B
    # Mision de entrega / respuesta en entorno variable.
    # ---------------------------------------------------------------

    # Punto objetivo y punto de control posterior
    constante destino_x = 120m
    constante destino_y = 80m
    constante altitud_objetivo = 15m
    constante control_x = 40m
    constante control_y = 140m

    # Umbrales de seguridad
    constante bateria_minima_despegue = 60%
    constante despeje_minimo = 4m
    constante umbral_obstaculo = 3.5m
    constante margen_energetico = 22%
    constante intentos_maximos = 3

    # Estado de la mision
    variable listo_para_despegar = verdadero
    variable motores_armados = falso
    variable entrega_realizada = falso
    variable en_punto_espera = falso
    variable intentos = 0

    # ---------------------------------------------------------------
    # 1. Evaluacion de condiciones iniciales en tierra
    # ---------------------------------------------------------------
    si leer_bateria() < bateria_minima_despegue entonces
        listo_para_despegar = falso
        registrar_evento("bateria insuficiente para despegar")
    fin_si

    si distancia_obstaculo() < despeje_minimo entonces
        listo_para_despegar = falso
        registrar_evento("despeje insuficiente en zona de despegue")
    fin_si

    # ---------------------------------------------------------------
    # 2. Despegue y traslado al punto objetivo
    # ---------------------------------------------------------------
    si listo_para_despegar entonces
        armar_motores()
        motores_armados = verdadero
        despegar(altitud_objetivo)
        registrar_evento("despegue autorizado")

        girar_a(0)
        mover_a(destino_x, destino_y, altitud_objetivo)
        esperar(2s)

        # -----------------------------------------------------------
        # 3. Aproximacion: verificacion de proximidad y estabilidad
        # -----------------------------------------------------------
        mientras no entrega_realizada y intentos < intentos_maximos hacer
            intentos = intentos + 1

            si distancia_obstaculo() < umbral_obstaculo entonces
                en_punto_espera = verdadero
                registrar_evento("ruta bloqueada: regreso al punto de espera")
                activar_retorno_base()
                esperar(3s)

            sino_si leer_bateria() < margen_energetico entonces
                en_punto_espera = verdadero
                registrar_evento("margen energetico insuficiente")
                intentos = intentos_maximos

            sino
                si leer_altitud() >= altitud_objetivo y leer_velocidad() < 2m/s entonces
                    liberar_carga()
                    entrega_realizada = verdadero
                    registrar_evento("carga liberada en el destino")
                    mover_a(control_x, control_y, altitud_objetivo)
                    registrar_evento("avanzando al siguiente punto de control")
                fin_si
            fin_si
        fin_mientras

        si entrega_realizada entonces
            registrar_evento("entrega completada")
        sino
            registrar_evento("entrega abortada: plan alternativo")
        fin_si

        si en_punto_espera entonces
            registrar_evento("la mision finalizo en el punto de espera")
        fin_si
    fin_si

    # ---------------------------------------------------------------
    # 4. Cierre: nunca se dejan los motores armados
    # ---------------------------------------------------------------
    si motores_armados entonces
        registrar_evento("aterrizaje en zona segura")
        aterrizar_seguro()
        desarmar_motores()
        motores_armados = falso
    fin_si

fin_mision
```

Sobre los requisitos del escenario:

- **Evaluación de condiciones iniciales**: dos condicionales independientes
  (batería ≥ 60 % y despeje ≥ 4 m) que solo pueden desactivar el despegue. La
  batería se consulta **antes** de armar motores, lo que evita el consumo inútil
  del armado.
- **Aproximación y verificación de estabilidad**: la liberación exige
  simultáneamente altitud alcanzada y velocidad por debajo de 2 m/s. No basta con
  "llegar": el paquete se suelta solo cuando el vehículo está estabilizado.
- **Plan alternativo**: ante bloqueo de ruta o margen energético insuficiente se
  activa el punto de espera y se corta el bucle, sin reintentos indefinidos
  (`intentos_maximos = 3`).
- **Cierre sin motores armados**: el epílogo está condicionado por la bandera
  `motores_armados`, reflejo del estado real del vehículo. Si el despegue nunca
  ocurrió, no se ejecuta `aterrizar_seguro()`, que fallaría en el controlador.

**Tabla 13.** *Resultado del escenario B.*

| Métrica | Valor |
|---|---|
| Sentencias de primer nivel | 19 |
| Eventos registrados | 13 |
| Puntos de trayectoria | 10 |
| Entrega | Completada en el primer intento (`intentos = 1`) |
| Posición final | (40.00, 140.00, 0.00) m |
| Batería final | 37.67 % |
| Temperatura final | 31.60 °C |
| Tiempo simulado | 2.00 s |
| Carga útil | Liberada |
| Motores al finalizar | Desarmados |

**Figura 3.** *Trayectoria 3D del escenario B: despegue, traslado al destino
(120, 80), liberación de carga y desplazamiento al punto de control (40, 140).
Archivo: `TEMA2/evidencias/tema2_act3_trayectoria_B.png`.*

La comparación entre ambos programas muestra la expresividad del lenguaje en dos
regímenes distintos: el escenario A es **reactivo** (el programa principal es un
bucle que reacciona a la telemetría) y el B es **procedimental con guardas**
(secuencia de fases con condiciones de entrada y salida). El mismo conjunto de
primitivas y las mismas estructuras de control cubren ambos sin extensiones.

---

## 2.3.8 Arquitectura del intérprete

El lenguaje no se quedó en especificación: se implementó un intérprete completo
en Python 3.12 sin dependencias externas, que ejecuta los dos escenarios sobre un
simulador determinista del vehículo.

**Tabla 14.** *Componentes de la implementación (1 446 líneas en total).*

| Archivo | Líneas | Función |
|---|---|---|
| `interprete/lexer.py` | 243 | Análisis léxico; tokens con valor, unidad, línea y columna |
| `interprete/parser.py` | 295 | Descenso recursivo; construye el AST |
| `interprete/ast_nodos.py` | 158 | 17 tipos de nodo y su impresión jerárquica |
| `interprete/evaluador.py` | 329 | Validación semántica y ejecución |
| `interprete/simulador_dron.py` | 201 | Estado físico: posición, actitud, energía, obstáculos |
| `interprete/ejecutar.py` | 98 | Línea de comandos y reporte |
| `simulacion_3d/visualizar.py` | 122 | Vista 3D y animación (opcional) |

El flujo es el clásico de un intérprete por árbol:

```text
fuente .dsl → lexer → tokens → parser → AST → evaluador → simulador → reporte
```

Cada etapa reporta errores con línea y columna y detiene el proceso en el primer
fallo. El evaluador resuelve además las restricciones que la gramática no puede
expresar: compatibilidad de unidades, condición booleana, argumento correcto por
primitiva y protección contra bucles infinitos (límite de 100 000 iteraciones).

**Tabla 15.** *Errores detectados por etapa (muestra verificada).*

| Etapa | Entrada | Mensaje |
|---|---|---|
| Léxica | `variable x = 18 %` | línea 2, col. 18: `'%' solo es válido como sufijo de número` |
| Léxica | `variable x = 3.5kg` | línea 2, col. 15: `unidad no reconocida 'kg'` |
| Sintáctica | `si leer_x() < 2 < 3 entonces` | línea 2, col. 21: comparaciones no encadenables |
| Sintáctica | `variable x = despegar(2m)` | línea 2, col. 18: se esperaba una expresión |
| Semántica | `despegar(5%)` | línea 3: `despegar espera una longitud (m), no '%'` |
| Semántica | `3m < 4s` | línea 2: no se puede comparar `m` con `s` |
| Semántica | `desarmar_motores()` en vuelo | línea 4: no se puede desarmar en vuelo |

Esta tabla es la evidencia de que el análisis no es cosmético: las tres etapas
rechazan programas distintos, y la validación dimensional atrapa errores que en
un lenguaje sin unidades llegarían al vuelo.

---

## 2.3.9 Simulación 3D (reto opcional)

El módulo `simulacion_3d/visualizar.py` representa la trayectoria sobre los ejes
(x, y, altitud) con la batería codificada por color y marcas para inicio, fin y
obstáculos. Además de la imagen estática, `--animar` genera un GIF con la cámara
girando alrededor de la ruta —útil para la defensa— y `--salida` permite fijar el
destino. Es la única parte del proyecto que requiere `matplotlib`; el intérprete
funciona con la biblioteca estándar.

La utilidad no es decorativa: en el escenario A la vista 3D muestra de inmediato
que los dos ascensos coinciden con las columnas de obstáculos y que la caída
vertical final corresponde al RTL, algo que la tabla de trayectoria exige leer
fila por fila para descubrir.

---

## 2.3.10 Justificación crítica de las decisiones de diseño

**Unidades en el literal, no en el tipo.** La alternativa habitual —declarar
`variable altitud: metros`— obliga a un sistema de tipos con dimensiones y a
verificar el flujo entre variables. AERIX opta por la solución más barata: la
unidad viaja en el token y el evaluador la compara en cada operación. El costo es
que toda magnitud debe escribirse con su sufijo (`leer_altitud() + 2m`), lo que
resulta verboso; el beneficio es que la incompatibilidad se detecta sin
inferencia de tipos y con un mensaje que nombra las dos unidades en conflicto.

**Bloques cerrados por palabra clave.** Frente a la indentación significativa de
Python, AERIX cierra con `fin_si`, `fin_mientras` y `fin_mision`. En un DSL que se
edita desde estaciones de tierra, se pega en consolas y se versiona en Git, la
indentación es frágil: un tabulador perdido cambia el significado sin error
visible. La palabra clave de cierre es redundante, y esa redundancia es
exactamente la que permite al parser detectar bloques mal cerrados.

**Sin subprogramas de usuario.** Es la decisión más discutible del diseño. Un
lenguaje de misión podría beneficiarse de rutinas reutilizables (`rutina
inspeccionar_zona`). Se descartó por tres razones: el lineamiento no la exige; la
unidad de composición del dominio es la misión, no la función; y un lenguaje sin
llamadas tiene un intérprete de una sola pila, sin recursión ni problema de
halting más allá de los bucles. La contrapartida es la duplicación: los dos
escenarios repiten la secuencia de cierre. Si el lenguaje creciera, el siguiente
paso sería un mecanismo de misión parametrizada, no funciones de propósito
general.

**`mod` en lugar de `%`.** Decisión poco convencional y deliberada: el símbolo
`%` es la unidad de carga de la batería, la magnitud más consultada del dominio.
Un lenguaje que usara `%` para el módulo obligaría a escribir `18 %` con espacio
—y a distinguir por contexto— o a renunciar a la unidad. La palabra `mod` cuesta
cuatro letras y elimina la ambigüedad en el lexer.

**El salto de línea como token.** Sin `;` y sin llaves, el `NL` es el único
separador de sentencias. Esto impide escribir dos sentencias en una línea, lo que
en principio es una limitación; en la práctica impone un estilo de una orden por
línea que hace las misiones legibles en la bitácora y en el *diff* de Git. El
precio es que el lexer debe emitir `NL` incluso después de un comentario.

**Cierre seguro explícito, no implícito.** El intérprete no aterriza
automáticamente al terminar la misión. El programador debe escribir
`aterrizar_seguro()` y `desarmar_motores()`. Se evaluó la alternativa de un
epílogo automático y se rechazó: un aterrizaje implícito oculta una decisión de
seguridad y, además, impediría misiones que terminan deliberadamente en vuelo
(por ejemplo, relevo de batería en estación). El escenario B muestra el patrón
correcto: el epílogo se ejecuta condicionado a que los motores estén armados.

**Limitaciones reconocidas.** El simulador es determinista y no modela física
real: no hay viento, inercia ni latencia de sensores; el consumo energético es
lineal por metro y por segundo. La validación de unidades es estática por
expresión, no por flujo entre variables (una variable declara su unidad al
asignarse y la conserva). Y el lenguaje no tiene arreglos ni colecciones, por lo
que una ruta con muchos waypoints exige una variable por punto o una convención
de desplazamiento incremental, como la que usa el escenario A con `paso_patrulla`.

---

## 2.3.11 Correspondencia con el lineamiento

**Tabla 16.** *Cumplimiento de los componentes formales obligatorios de la Actividad III.*

| Requisito | Dónde se cumple |
|---|---|
| Listado exhaustivo de tokens válidos | §2.3.3, Tablas 7 y 8 |
| Delimitadores (paréntesis, comas, terminadores) | §2.3.3 y gramática |
| Operadores relacionales y lógicos | §2.3.3 y Tabla 11 |
| Literales enteros, decimales, con unidad y puros | §2.3.3, Tabla 6 |
| Literales de cadena y booleanos | §2.3.3 (`CADENA`, `verdadero`, `falso`) |
| Identificadores de usuario vs. lexemas reservados | §2.3.3 |
| Las nueve primitivas obligatorias | §2.3.4, Tabla 10 |
| Condicional `si … entonces … sino_si … sino … fin_si` | §2.3.5 y escenario A |
| Iterativo `mientras … hacer … fin_mientras` | §2.3.5 y escenarios A y B |
| Iterativo `repetir … hasta` | §2.3.5 |
| Dos programas completos | §2.3.6 y §2.3.7 |
| Jerarquía sintáctica en notación formal | §2.3.5 (EBNF, derivación y árbol) |
| Reto 3D | §2.3.9 |
