# Guía del informe — Tema 2

> Documento de trabajo interno. No forma parte del informe; sirve para ensamblar
> el PDF final a partir de las tres actividades.

---

## 1. Estructura obligatoria (lineamiento, §4)

| # | Sección | Extensión | Estado |
|---|---|---|---|
| 1 | Resumen académico | ≤ 300 palabras | Pendiente: necesita resultados de Actividad II |
| 2 | Introducción | Libre | Pendiente (equipo) |
| 3 | Desarrollo | — | Ver desglose |
| 3.1 | Actividad I — Matriz de paradigmas | — | Pendiente (equipo) |
| 3.2 | Actividad II — Morfología, sintaxis y benchmarking | — | Pendiente (equipo) |
| 3.3 | Actividad III — AERIX | — | **Lista**: `seccion_3_3_actividad_III.md` |
| 4 | Conclusiones | — | Pendiente (equipo) |
| 5 | Referencias (APA) | — | Pendiente (equipo) |

El lineamiento pide juicios críticos y fuentes interconectadas, no definiciones
enciclopédicas. Las secciones 1, 4 y 5 deben escribirse **después** de cerrar la
Actividad II, porque el resumen tiene que reportar los tiempos de ejecución.

---

## 2. Qué falta de las otras actividades

La lista detallada de requisitos del PDF para las Actividades I y II está en
`actividad/PENDIENTES_TEMA2_ACT_I_II.md`. Resumen de lo que hay que pedir a los
compañeros:

### Actividad I
- Matriz de los cinco paradigmas (imperativo, OO, funcional, lógico, concurrente/actores).
- Evidencia del fenómeno de convergencia multiparadigma en lenguajes actuales.
- Al menos un ejemplo de código por paradigma, no solo definiciones.

### Actividad II
- Código fuente del mismo algoritmo en los entornos seleccionados. **Ojo**: el
  PDF se contradice — §3.2 pide cuatro (R, Python, Rust, Mojo) y §4 menciona
  "Zig, rust, python y javascript". El repositorio cubre los seis, lo que satisface
  ambas lecturas; conviene decirlo explícitamente en el informe.
- Tabla de benchmarking con las cinco columnas del formato del PDF: lenguaje,
  paradigma dominante, mecanismo de ejecución/compilación, tiempo promedio (ms),
  memoria pico (MB). La tabla existente
  (`TEMA2/codigo/benchmarking/resultados/tabla_benchmarking.md`) todavía está vacía
  y tiene filas para los seis lenguajes.
- Especificación del hardware (CPU, RAM, sistema operativo) — ya existe
  `TEMA2/codigo/benchmarking/hardware_specs.md`.
- Análisis morfológico comparado: palabras reservadas, reglas de identificadores,
  tipos de literales y tratamiento de elementos irrelevantes (indentación
  significativa vs. delimitadores).
- Análisis sintáctico: jerarquía de bucles, condicionales y subprogramas en
  notación formal.
- Discusión técnica de los resultados: por qué un lenguaje compilado gana o
  pierde, y qué papel juega el GIL, la vectorización o el *ownership*.

> Nota: el repositorio tiene defectos conocidos en el código de benchmarking
> (Rust sin `src/main.rs`, Zig con API obsoleta, Mojo con nombre de archivo
> inconsistente, `run_benchmarks.ps1` apuntando a `main.*`). Están listados en
> el archivo de pendientes.

---

## 3. Inventario de material para el informe

### Tablas ya redactadas (sección 3.3)

| Tabla | Contenido |
|---|---|
| 3.3.1 | Subsistemas del PDF → primitivas de AERIX |
| 3.3.2 | Decisiones léxicas |
| 3.3.3 | Unidades y ejemplos |
| 3.3.4 | Catálogo de tokens |
| 3.3.5 | 39 palabras reservadas por categoría |
| 3.3.6 | Tokenización real de líneas de `escenario_A.dsl` |
| 3.3.7 | Correspondencia con las palabras clave obligatorias |
| 3.3.8 | Precedencia y asociatividad |
| 3.3.9 | Resultados del escenario A |
| 3.3.10 | Resultados del escenario B |
| 3.3.11 | Componentes del intérprete y líneas de código |
| 3.3.12 | Errores detectados por etapa |
| 3.3.13 | Correspondencia con el lineamiento |

### Figuras disponibles

| Figura | Archivo | Tipo |
|---|---|---|
| 3.3.1 | árbol de `escenario_A.dsl` (texto, en `TEMA2/evidencias/tema2_act3_arbol_A.txt`) | Diagrama |
| 3.3.2 | `TEMA2/evidencias/tema2_act3_trayectoria_A.png` | Imagen 3D |
| 3.3.3 | `TEMA2/evidencias/tema2_act3_trayectoria_B.png` | Imagen 3D |
| opcional | `TEMA2/evidencias/tema2_act3_trayectoria_A.gif` | Animación (defensa) |

Si se prefiere una figura vectorial del árbol, el `.txt` se puede convertir a
Mermaid o a Graphviz; el formato actual ya es jerárquico y legible.

### Código y evidencias de ejecución

| Material | Ruta |
|---|---|
| Especificación léxica | `TEMA2/codigo/dsl_drones/especificacion_lexica.md` |
| Especificación sintáctica (EBNF) | `TEMA2/codigo/dsl_drones/especificacion_sintactica.md` |
| Programas A y B | `TEMA2/codigo/dsl_drones/escenario_A.dsl`, `escenario_B.dsl` |
| Intérprete | `TEMA2/codigo/dsl_drones/interprete/` |
| Simulación 3D | `TEMA2/codigo/dsl_drones/simulacion_3d/visualizar.py` |
| Salida de A (28 eventos, 43 puntos) | `TEMA2/evidencias/tema2_act3_escenario_A.txt` |
| Salida de B (13 eventos, 10 puntos) | `TEMA2/evidencias/tema2_act3_escenario_B.txt` |
| Árbol de A | `TEMA2/evidencias/tema2_act3_arbol_A.txt` |

### Cifras verificadas para citar en el texto

- 39 palabras reservadas; 6 unidades; 20 tipos de token no reservados
  (`NUMERO`, `CADENA`, `IDENT`, 15 símbolos, `NL`, `EOF`).
- Tokens: 255 en `escenario_A.dsl`, 361 en `escenario_B.dsl`.
- Árbol: 94 líneas (A), 143 líneas (B).
- Intérprete: 1 446 líneas de Python, sin dependencias (salvo `matplotlib` para 3D).
- A: 13 ciclos, 4 ascensos de evasión, batería final 9.60 %, 17 s simulados.
- B: 1 intento, batería final 37.67 %, carga liberada.

---

## 4. Resumen académico (esqueleto, ≤ 300 palabras)

Completar los huecos con los resultados de Actividad II:

> El presente informe analiza los paradigmas de programación y su manifestación
> morfológica y sintáctica en seis entornos —R, Python, Rust, Mojo, Zig y
> JavaScript— mediante la implementación del mismo algoritmo de carga intensiva y
> la medición controlada de tiempo y memoria. Los resultados muestran que [___],
> lo que evidencia el peso del mecanismo de ejecución sobre la expresividad del
> lenguaje.
> Sobre esa base se diseña **AERIX**, un lenguaje de dominio específico para
> misiones de vuelo de drones, con [___] palabras reservadas, unidades de medida
> en el literal y bloques cerrados por palabra clave. La especificación se valida
> con dos programas operativos —evasión dinámica con gestión de batería y entrega
> en entorno variable— ejecutados por un intérprete propio de [___] líneas que
> simula los cinco subsistemas del vehículo y detecta errores léxicos, sintácticos
> y dimensionales antes del vuelo. Se concluye que [___].

Regla de estilo: el resumen no debe contener tablas, citas ni abreviaturas no
definidas, y debe caber en una página a doble espacio.

---

## 5. Referencias candidatas (APA 7)

Marcar solo las que realmente se consultaron; el lineamiento exige que todas las
entradas estén citadas en el texto y viceversa.

**Teoría de lenguajes y compiladores**
- Aho, A. V., Lam, M. S., Sethi, R., & Ullman, J. D. (2006). *Compilers: Principles, techniques, and tools* (2.ª ed.). Pearson.
- Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2006). *Introduction to automata theory, languages, and computation* (3.ª ed.). Pearson.
- Parr, T. (2013). *Language implementation patterns*. Pragmatic Bookshelf.
- Fowler, M. (2010). *Domain-specific languages*. Addison-Wesley.

**Lenguajes de la Actividad II**
- Python Software Foundation. (2026). *The Python language reference*. https://docs.python.org/3/reference/
- R Core Team. (2026). *An introduction to R*. https://cran.r-project.org/doc/manuals/r-release/R-intro.html
- Klabnik, S., & Nichols, C. (2023). *The Rust programming language*. No Starch Press. https://doc.rust-lang.org/book/
- Modular. (2026). *Mojo programming manual*. https://docs.modular.com/mojo/
- Zig Software Foundation. (2026). *Zig language reference*. https://ziglang.org/documentation/master/
- MDN Web Docs. (2026). *JavaScript reference*. https://developer.mozilla.org/docs/Web/JavaScript/Reference

**Dominio del DSL**
- Ardupilot Development Team. (2026). *ArduPilot documentation: Copter*. https://ardupilot.org/copter/
- MAVLink Development Team. (2026). *MAVLink developer guide*. https://mavlink.io/

> Verificar año, edición y URL al momento de la entrega; APA 7 exige la fecha de
> consulta solo para contenido que cambia (páginas web, documentación viva).

---

## 6. Checklist de entrega (lineamiento, §6)

**Fase I — informe y repositorio (5 pts)**
- [ ] PDF exportado con calidad tipográfica.
- [ ] Secciones 1 a 5 completas y en orden.
- [ ] Normas APA aplicadas en citas y referencias.
- [ ] Directorios independientes con el código funcional de cada entorno.
- [ ] Historial de commits que demuestre participación de cada integrante.
- [ ] `README` con instrucciones de compilación y reproducción del benchmark.
- [ ] Informe dentro del repositorio (no solo en Drive).

**Fase II — defensa individual (10 pts)**
- [ ] Video de máximo 10 minutos por integrante.
- [ ] Rostro visible durante toda la disertación.
- [ ] Audio nítido, sin ruido de fondo.
- [ ] Justificación conceptual de una actividad asignada.
- [ ] Explicación lógico-sintáctica del código.
- [ ] Respuesta a las implicaciones del compilador frente al lenguaje elegido.

**Sobre el uso de IA (lineamiento, §5)**: la responsabilidad final es del
programador. Cada integrante debe dominar todo el contenido, no solo su subtarea;
en la defensa se pregunta sobre cualquier parte del trabajo.

---

## 7. Orden sugerido de trabajo

1. Cerrar Actividad II (código + tabla + discusión). Sin eso no hay resumen ni
   conclusiones posibles.
2. Integrar la sección 3.3 tal cual; renumerar tablas y figuras.
3. Escribir introducción y conclusiones con las cifras ya verificadas.
4. Armar referencias y verificar que cada cita del texto exista en la lista.
5. Exportar a PDF y revisar numeración, saltos de página y ortografía.
6. Recién entonces, guion del video.
