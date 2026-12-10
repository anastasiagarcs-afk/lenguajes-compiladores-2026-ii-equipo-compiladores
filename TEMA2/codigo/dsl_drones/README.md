# AERIX — Lenguaje de dominio específico para control de drones

DSL de misión y supervisión de vuelo diseñado para la Actividad III del Tema 2
(Lenguajes y Compiladores 2026-II, UNEG).

AERIX describe misiones sobre un *flight controller* simulado: despegue,
navegación por waypoints, evasión de obstáculos, gestión de batería y carga
útil. La especificación completa está en:

- [`especificacion_lexica.md`](especificacion_lexica.md) — alfabeto, tokens, unidades.
- [`especificacion_sintactica.md`](especificacion_sintactica.md) — gramática EBNF y semántica.

## Contenido de la carpeta

```text
dsl_drones/
├── README.md                    # este archivo
├── gramatica.md                 # índice de la especificación
├── especificacion_lexica.md     # tokens y reglas léxicas
├── especificacion_sintactica.md # gramática y árboles
├── escenario_A.dsl              # evasión de obstáculos y batería crítica
├── escenario_B.dsl              # entrega y entorno variable
├── interprete/                  # lexer, parser, evaluador y simulador
└── simulacion_3d/               # visualización opcional
```

## Sintaxis en un minuto

```text
mision ejemplo:

    constante umbral = 3.5m
    variable bateria_baja = falso

    armar_motores()
    despegar(10m)

    si leer_bateria() < 18% entonces
        bateria_baja = verdadero
        registrar_evento("bateria critica")
    sino
        mover_a(leer_x() + 5m, leer_y(), leer_altitud())
    fin_si

    aterrizar_seguro()
    desarmar_motores()

fin_mision
```

Reglas rápidas:

| Elemento | Forma |
|---|---|
| Programa | `mision <nombre>:` … `fin_mision` |
| Declaración | `variable x = 10m` / `constante x = 10m` |
| Asignación | `x = x + 1` |
| Condicional | `si … entonces` … `sino_si … entonces` … `sino` … `fin_si` |
| Bucle | `mientras … hacer` … `fin_mientras` |
| Bucle alternativo | `repetir` … `hasta <condición>` |
| Comentario | `# hasta el final de la línea` |
| Sentencias | Una por línea, sin `;` |
| Unidades | Pegadas al número: `3.5m`, `18%`, `12.4V`, `35°C`, `1.2m/s` |

## Primitivas del dominio

Ninguna retorna valor excepto los sensores.

| Acción | Argumentos | Efecto |
|---|---|---|
| `armar_motores()` | — | Habilita propulsión |
| `desarmar_motores()` | — | Deshabilita propulsión |
| `despegar(altitud)` | longitud | Asciende a la altitud indicada |
| `aterrizar_seguro()` | — | Descenso controlado y desarme |
| `mover_a(x, y, z)` | tres longitudes | Desplazamiento vectorial |
| `girar_a(grados)` | número | Cambia el yaw |
| `mantener_posicion()` | — | Suspende el avance y sostiene el punto |
| `activar_retorno_base()` | — | Inicia RTL |
| `liberar_carga()` | — | Libera la carga útil |
| `esperar(tiempo)` | tiempo | Pausa la misión |
| `registrar_evento(texto)` | cadena | Anota un evento en la bitácora |

| Sensor | Retorna |
|---|---|
| `leer_altitud()` | altura en `m` |
| `leer_bateria()` | carga en `%` |
| `distancia_obstaculo()` | distancia al obstáculo más cercano en `m` |
| `leer_orientacion()` | yaw en grados (magnitud pura) |
| `leer_velocidad()` | velocidad relativa en `m/s` |
| `leer_temperatura()` | temperatura del pack en `°C` |
| `leer_x()`, `leer_y()` | coordenadas relativas en `m` |

## Escenarios

| Archivo | Escenario | Qué demuestra |
|---|---|---|
| `escenario_A.dsl` | Evasión dinámica y batería crítica | Bucle con telemetría, ascenso compensatorio, RTL y cierre seguro |
| `escenario_B.dsl` | Entrega en entorno variable | Chequeo previo, aproximación, liberación de carga y plan alternativo |

## Ejecución

Requiere Python 3.12 o superior y ninguna dependencia externa.

```powershell
# Desde esta carpeta
python interprete\ejecutar.py escenario_A.dsl
python interprete\ejecutar.py escenario_B.dsl

# Opciones
python interprete\ejecutar.py escenario_A.dsl --arbol
python interprete\ejecutar.py escenario_A.dsl --sin-trayectoria --salida resultado.txt
```

El intérprete imprime la misión, la bitácora de eventos, el estado final, las
verificaciones de cierre y la trayectoria. Si el análisis léxico, sintáctico o
semántico falla, reporta línea y columna.

Componentes:

| Archivo | Función |
|---|---|
| `interprete/lexer.py` | Análisis léxico y tabla de tokens |
| `interprete/parser.py` | Análisis sintáctico (descenso recursivo) |
| `interprete/ast_nodos.py` | Nodos del árbol y su impresión |
| `interprete/evaluador.py` | Validación semántica y ejecución |
| `interprete/simulador_dron.py` | Estado físico simulado del dron |
| `interprete/ejecutar.py` | Línea de comandos |

> Estado: especificaciones, escenarios e intérprete completos. Las salidas de
> referencia de ambos escenarios están en `TEMA2/evidencias/`.

## Visualización 3D (opcional)

Complemento para el informe: dibuja la trayectoria del dron con la batería como
color y marca inicio, fin y obstáculos. Requiere `matplotlib` (única dependencia
externa del proyecto y solo para este módulo); el intérprete no la necesita.

```powershell
python -m pip install matplotlib

# Desde dsl_drones/
python simulacion_3d\visualizar.py escenario_A.dsl --salida trayectoria_A.png
python simulacion_3d\visualizar.py escenario_A.dsl --animar trayectoria_A.gif
python simulacion_3d\visualizar.py escenario_B.dsl --salida trayectoria_B.png
```

`--animar` genera un GIF con la cámara girando alrededor de la trayectoria.

## Decisiones de diseño

- **Sin subprogramas de usuario**: la unidad de composición es la misión y sus
  bloques de control. Las operaciones son las primitivas del controlador.
- **Bloques por palabra clave** (`fin_si`, `fin_mientras`): no dependen de la
  indentación y evitan errores de sangría.
- **Unidades en el literal**: las magnitudes llevan su unidad en el token, lo
  que permite validar comparaciones y sumas.
- **`mod` en lugar de `%`**: el signo `%` queda reservado como unidad de carga.
- **Una sentencia por línea**: el salto de línea es un token separador.
