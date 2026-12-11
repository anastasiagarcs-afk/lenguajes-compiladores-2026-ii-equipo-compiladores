# **UNIVERSIDAD NACIONAL EXPERIMENTAL DE GUAYANA**

## **Vicerrectorado Académico**

## **Coordinación de Ingeniería en Informática**

## **Asignatura: Lenguajes y Compiladores**

## **Período: 2026-II — Sección 01**

## **Profesor: Msc. Félix Márquez**

# **LOS LENGUAJES DE PROGRAMACIÓN: ANÁLISIS DE PARADIGMAS, ESTRUCTURAS MORFOLÓGICAS, SINTÁCTICAS Y BENCHMARKING EN PROCESAMIENTO INTENSIVO**

**Participantes:**  
Fabiola García — C.I. V-28.694.007  
César Velásquez — C.I. V-26.592.592  
Ana Orellana — C.I. V-27.902.332  
Elianny Ávila — C.I. V-31.963.299

Grupo: Equipo de Compiladores 2026-II  
Fecha de entrega: 11 de diciembre de 2026

# **Resumen**

Este informe examina los lenguajes de programación como productos de software con arquitecturas léxicas, morfológicas y sintácticas orientadas a fines computacionales concretos. El estudio cubre dos ejes de investigación en esta fase de avance. El primero establece un marco comparativo entre cinco paradigmas de programación (imperativo, orientado a objetos, funcional, lógico y concurrente basado en actores) y analiza la convergencia multiparadigma en entornos actuales. El segundo evalúa seis lenguajes con mecanismos de ejecución diferenciados (R, Python, JavaScript, Rust, Zig y Mojo) mediante el análisis de sus reglas léxicas, su jerarquía sintáctica en notación EBNF y la implementación de un algoritmo de multiplicación de matrices densas cuadradas de tamaño 400 x 400 en punto flotante de 64 bits sin librerías externas. La estructura de pruebas diseñada permite contrastar el tiempo de ejecución promedio y el consumo pico de memoria entre intérpretes, compilación en tiempo de ejecución y compilación nativa. Los resultados muestran una jerarquía clara: Zig (42 ms) y Rust (91 ms) lideran en tiempo y memoria (6-7 MB); JavaScript (159 ms) se aproxima gracias a la compilación JIT; Python (70 s) queda último por el costo de su intérprete. Con esa base se diseñó AERIX, un DSL de misiones de vuelo con 39 palabras reservadas, unidades de medida en los literales y dos escenarios operativos ya implementados y verificados.

# **1\. Introducción**

El estudio de los lenguajes de programación desde la ingeniería de compiladores exige superar la visión del programador aplicativo para examinar cada lenguaje como un sistema formal. Las decisiones de diseño en el nivel léxico (definición de tokens, palabras reservadas y delimitadores) y en el nivel sintáctico (reglas gramaticales de estructuras de control y subprogramas) condicionan la complejidad del analizador, la seguridad de memoria y el rendimiento del código ejecutable (Aho et al., 2006; Scott, 2015).

Este informe corresponde a la Asignación II del curso Lenguajes y Compiladores (Tema 2: Los lenguajes de programación) de la Universidad Nacional Experimental de Guayana. Su propósito consiste en contrastar los paradigmas de programación clásicos y emergentes, comparar la estructura morfológica y sintáctica de seis entornos de desarrollo mediante pruebas empíricas de procesamiento intensivo y sentar las bases para el diseño de un lenguaje de dominio específico.

A continuación se presenta el desarrollo de la Actividad I (matriz descriptiva y análisis crítico de paradigmas) y la Actividad II (estudio morfológico, análisis sintáctico formal, códigos fuente y protocolo de benchmarking en R, Python, JavaScript, Rust, Zig y Mojo). La sección 2.3 presenta la especificación del lenguaje de dominio específico de la Actividad III.

# **2\. Desarrollo**

## **2.1 Actividad I: Matriz Descriptiva y Análisis de Paradigmas**

Un paradigma de programación define el modelo conceptual bajo el cual se estructuran los datos, el estado y el flujo de cómputo en un lenguaje (Sebesta, 2016). La Tabla 1 resume las propiedades estructurales y las consecuencias para el compilador o entorno de ejecución de los cinco paradigmas fundamentales analizados.

Tabla 1  
*Matriz comparativa de paradigmas de programación clásicos y emergentes*

| Paradigma | Modelo de cómputo | Gestión del estado y memoria | Ejes técnicos centrales | Implicación para el compilador o entorno |
| :---- | :---- | :---- | :---- | :---- |
| Imperativo / Estructural | Máquina de Turing y arquitectura de Von Neumann | Mutabilidad directa en memoria y gestión explícita del estado global o local | Secuenciación de instrucciones, control explícito mediante saltos estructurados y presencia de efectos secundarios | Traducción directa a código máquina; la optimización de alias y dependencias de memoria exige análisis de flujo de datos estricto |
| Orientado a Objetos (POO) | Colección de entidades con estado y comportamiento propios | Estado encapsulado dentro de instancias; uso intensivo de memoria dinámica (heap) | Encapsulamiento, polimorfismo, dicotomía entre herencia y composición, y abstracción de datos combinados con métodos | Requiere tablas de despacho dinámico (vtables) para resolver el polimorfismo en tiempo de ejecución y gestión del ciclo de vida de objetos |
| Funcional | Cálculo Lambda | Inmutabilidad de datos y ausencia de estado compartido mutable | Funciones como ciudadanos de primer orden, evaluación perezosa, transparencia referencial y eliminación de efectos colaterales | Facilita optimizaciones como la eliminación de recursión de cola y la paralelización segura, pero exige recolección de basura eficiente o análisis de propiedad |
| Lógico / Declarativo | Lógica de predicados de primer orden | Sin gestión manual de memoria; el estado se representa como hechos y reglas en una base de conocimiento | Programación basada en relaciones, algoritmo de unificación, resolución de cláusulas de Horn y abstracción total del flujo de control | El motor de inferencia asume el costo del backtracking y la búsqueda en árboles de resolución, lo que vuelve impredecible el tiempo de ejecución sin poda |
| Concurrente / Actores | Cálculo de procesos y modelo de actores | Aislamiento estricto del estado; cada actor posee memoria privada inaccesible para otros | Paso de mensajes asíncrono, buzones de entrada y mitigación de condiciones de carrera desde el diseño del lenguaje | El entorno de ejecución integra planificadores ligeros en espacio de usuario que multiplexan miles de procesos sobre pocos hilos del sistema operativo |

*Nota.* Elaboración propia con base en Sebesta (2016) y Scott (2015).

### ***Análisis técnico por paradigma***

El paradigma imperativo y estructural refleja el funcionamiento físico del procesador. El programador dicta paso a paso cómo alterar las celdas de memoria mediante asignaciones y estructuras de control como bucles o condicionales (Sebesta, 2016). Esta cercanía al hardware entrega control fino sobre el rendimiento, pero la mutabilidad constante genera efectos secundarios que dificultan el razonamiento sobre el programa cuando crece la concurrencia.

La programación orientada a objetos agrupa los datos y las operaciones que los manipulan dentro de una misma unidad lógica. El encapsulamiento oculta la representación interna para reducir el acoplamiento, mientras el polimorfismo permite tratar tipos distintos bajo una interfaz común. En la práctica de ingeniería de software, la herencia profunda suele crear jerarquías rígidas y frágiles; por esa razón, el diseño moderno prefiere la composición de objetos para reutilizar comportamiento sin arrastrar dependencias innecesarias de clases base (Scott, 2015).

El paradigma funcional trata la computación como la evaluación de funciones matemáticas puras. Al prohibir la mutación de datos y mantener la transparencia referencial, una misma entrada produce siempre la misma salida sin alterar el entorno externo. Las funciones actúan como ciudadanos de primer orden que pueden pasarse como argumentos o devolverse como resultados. Mecanismos como la evaluación perezosa retrasan el cálculo de expresiones hasta que su valor resulta indispensable, lo que permite trabajar con estructuras de datos infinitas a cambio de un mayor consumo de memoria en forma de clausuras pendientes (thunks).

El paradigma lógico y declarativo separa por completo la especificación del problema de los pasos necesarios para resolverlo. El programador declara hechos y reglas expresadas como cláusulas de Horn, y delega el flujo de control al motor del lenguaje (Sebesta, 2016). Ante una consulta, el sistema aplica unificación de variables y búsqueda sistemática para deducir respuestas válidas. Su fortaleza radica en problemas de restricciones y bases de conocimiento, pero pierde eficiencia frente a algoritmos numéricos donde el orden exacto de las operaciones define el rendimiento.

El paradigma concurrente basado en actores aborda la ejecución paralela evitando la memoria compartida y los bloqueos tradicionales como los mutex. Cada actor es una unidad aislada que encapsula su propio estado y se comunica con otros únicamente mediante el envío de mensajes asíncronos. Al eliminar el acceso simultáneo a una misma dirección de memoria, las condiciones de carrera desaparecen por construcción del lenguaje. Lenguajes como Erlang o Elixir utilizan este modelo para construir sistemas distribuidos tolerantes a fallos donde el colapso de un actor no corrompe el estado del resto del sistema.

### ***Convergencia multiparadigma y criterio de selección***

Los lenguajes de propósito general actuales rara vez se adhieren a un paradigma puro. La industria demanda software que combine rendimiento predecible, mantenimiento sencillo y ejecución concurrente. Lenguajes como Python y Rust ilustran esta convergencia: Python permite estructurar sistemas grandes con clases orientadas a objetos mientras procesa colecciones de datos mediante funciones de orden superior y comprensiones de estilo funcional (Python Software Foundation, 2026). Rust fusiona la gestión de memoria de bajo nivel del mundo imperativo con tipos algebraicos, coincidencia de patrones e inmutabilidad por defecto heredados del enfoque funcional (The Rust Project Developers, 2026). Debido a esa seguridad de memoria sin recolector de basura, Rust ha pasado a adoptarse como referencia para el desarrollo de componentes del núcleo de Linux.

Esta integración responde a una realidad práctica: ningún paradigma resuelve con igual eficacia todos los subproblemas de un sistema complejo. Aunque es habitual que un desarrollador prefiera un enfoque específico por costumbre, dominar los demás paradigmas resulta indispensable para elegir la abstracción adecuada según las circunstancias del proyecto (Scott, 2015). Usar programación orientada a objetos para un flujo simple de transformación de datos introduce código repetitivo innecesario, del mismo modo que forzar un estilo puramente funcional en un controlador de hardware de tiempo real complica el control exacto de la memoria.

No obstante, la convergencia multiparadigma presenta una desventaja arquitectónica relevante. Cuando un lenguaje acumula características de demasiados paradigmas, su gramática crece en complejidad, el compilador exige reglas de inferencia más costosas y el equipo corre el riesgo de mezclar estilos incompatibles dentro del mismo código base. Sin convenciones estrictas de diseño, un lenguaje multiparadigma facilita escribir software incoherente y difícil de depurar.

## **2.2 Actividad II: Estudio Morfológico, Sintáctico y Benchmarking en Procesamiento Intensivo**

Para contrastar filosofías de diseño, sistemas de tipos y arquitecturas de compilación o interpretación, se seleccionaron seis entornos: R, Python, JavaScript, Rust, Zig y Mojo. Esta selección cubre tanto los cuatro lenguajes definidos en la descripción de la Actividad II como los dos lenguajes adicionales contemplados para el estudio comparativo.

### ***Algoritmo de procesamiento intensivo seleccionado***

Se implementó la multiplicación de matrices densas cuadradas de tamaño N x N en punto flotante de 64 bits con complejidad temporal O(N^3) y complejidad espacial O(N^2). El algoritmo utiliza tres bucles anidados puros (orden i-k-j para mejorar la localidad espacial de caché) y prescinde de librerías externas compiladas en C (como NumPy o BLAS) para medir el rendimiento real del compilador o intérprete de cada lenguaje. Con N \= 400 se ejecutan 64 millones de operaciones de multiplicación y acumulación. Todos los programas calculan una suma de verificación (checksum) sobre la matriz resultante para confirmar equivalencia numérica exacta.

### ***Análisis morfológico (léxico)***

En el diseño de compiladores, la fase de análisis léxico descompone el flujo de caracteres del código fuente en tokens deterministas definidos por expresiones regulares, tales como palabras reservadas, identificadores, operadores y literales (Aho et al., 2006). Este mecanismo formal difiere de la tokenización empleada en los modelos de lenguaje grande (LLM) del procesamiento de lenguaje natural, donde las cadenas de texto se segmentan en subpalabras estadísticas según su frecuencia de aparición en un corpus de entrenamiento. La Tabla 2 compara las reglas morfológicas de los seis lenguajes evaluados.

Tabla 2  
*Comparación morfológica y léxica de los lenguajes evaluados*

| Lenguaje | Palabras reservadas clave | Reglas de identificadores | Literales soportados | Delimitadores y espacios |
| :---- | :---- | :---- | :---- | :---- |
| R | function, for, in, if, return | Letras, dígitos, punto y guion bajo; permite iniciar con punto si no sigue un número | Numéricos (double, 10L), cadenas, lógicos (TRUE, FALSE), NA | Bloques con llaves {} y saltos de línea o punto y coma (;) como terminadores |
| Python | def, for, in, if, return, import | Letras Unicode y guion bajo (\_) al inicio, seguidos de dígitos o letras; sensible a mayúsculas | Enteros de precisión arbitraria, flotantes IEEE 754, cadenas, booleanos | Indentación significativa genera tokens INDENT y DEDENT; fin de línea cierra sentencias |
| JavaScript | function, const, let, for, if, return | Letras, guion bajo (\_) o signo de dólar (\$) al inicio; sensible a mayúsculas | Number (IEEE 754), BigInt, cadenas, plantillas, booleanos | Bloques con llaves {} y punto y coma opcional por inserción automática (ASI) |
| Rust | fn, let, mut, for, in, if, use | Letras o guion bajo (\_) al inicio; soporta identificadores crudos con prefijo r\# | Enteros y flotantes con sufijo de tipo (0.0\_f64), cadenas, booleanos | Bloques con llaves {} y punto y coma (;) obligatorio para separar sentencias de expresiones |
| Zig | fn, const, var, for, if, try, defer | Letras o guion bajo (\_) al inicio; funciones integradas del compilador llevan prefijo @ | Enteros de ancho arbitrario (comptime\_int), flotantes, cadenas, booleanos | Bloques con llaves {} y punto y coma (;) obligatorio; espacios irrelevantes |
| Mojo | def, var, for, in, if, return, from | Mismas reglas léxicas que Python para mantener compatibilidad sintáctica | Enteros, flotantes tipados, cadenas, booleanos | Indentación significativa heredada de Python con dos puntos (:) para abrir bloques |

*Nota.* Elaboración propia a partir de la documentación oficial de cada lenguaje (Ecma International, 2026; Modular Inc., 2026; Python Software Foundation, 2026; R Core Team, 2026; The Rust Project Developers, 2026; Zig Software Foundation, 2026).

### ***Análisis sintáctico formal***

Las estructuras de control empleadas en las seis implementaciones (definición de subprogramas, bucles iterativos y sentencias condicionales) obedecen a gramáticas libres de contexto (Aho et al., 2006). A continuación se documenta su jerarquía sintáctica mediante notación EBNF agrupada según la estrategia de delimitación de bloques:

```
(* Lenguajes con delimitadores de bloque explícitos: R, JavaScript, Rust, Zig *)
Subprograma ::= ("fn" | "function") Identificador "(" [Parametros] ")" [TipoRetorno] Bloque
Bloque      ::= "{" { Sentencia } "}"
BucleFor    ::= "for" "("? Variable ("in" | "=" Expresion ";") Rango ")"? Bloque
Condicional ::= "if" "("? ExpresionBool ")"? Bloque [ "else" Bloque ]

(* Lenguajes con indentación significativa: Python, Mojo *)
Subprograma ::= "def" Identificador "(" [Parametros] ")" [ "->" Tipo ] ":" NL INDENT { Sentencia } DEDENT
BucleFor    ::= "for" Identificador "in" Expresion ":" NL INDENT { Sentencia } DEDENT
Condicional ::= "if" ExpresionBool ":" NL INDENT { Sentencia } DEDENT
```

### ***Implementación del código fuente***

Los códigos fuente completos y funcionales se encuentran alojados en el directorio TEMA2/codigo/benchmarking/ del repositorio del equipo. A continuación se incluyen las seis implementaciones evaluadas:

### ***1\. Python (TEMA2/codigo/benchmarking/Python/matmul.py)***

```py
import time
import tracemalloc

def multiplicar_matrices(n):
    a = [[float((i + j) % 10) for j in range(n)] for i in range(n)]
    b = [[float((i * j) % 10) for j in range(n)] for i in range(n)]
    c = [[0.0 for _ in range(n)] for _ in range(n)]

    for i in range(n):
        for k in range(n):
            val_a = a[i][k]
            if val_a != 0.0:
                for j in range(n):
                    c[i][j] += val_a * b[k][j]
    return c

if __name__ == "__main__":
    n = 400
    tracemalloc.start()
    inicio = time.perf_counter()
    resultado = multiplicar_matrices(n)
    fin = time.perf_counter()
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    suma = sum(sum(fila) for fila in resultado)
    print(f"Checksum: {suma:.2f}")
    print(f"Tiempo (ms): {(fin - inicio) * 1000:.2f}")
    print(f"Memoria pico (MB): {pico / (1024 * 1024):.2f}")
```

### ***2\. R (TEMA2/codigo/benchmarking/R/matmul.R)***

```
multiplicar_matrices <- function(n) {
  a <- matrix(0.0, nrow = n, ncol = n)
  b <- matrix(0.0, nrow = n, ncol = n)
  c <- matrix(0.0, nrow = n, ncol = n)

  for (i in 1:n) {
    for (j in 1:n) {
      a[i, j] <- ((i - 1) + (j - 1)) %% 10
      b[i, j] <- ((i - 1) * (j - 1)) %% 10
    }
  }

  for (i in 1:n) {
    for (k in 1:n) {
      val_a <- a[i, k]
      if (val_a != 0.0) {
        for (j in 1:n) {
          c[i, j] <- c[i, j] + val_a * b[k, j]
        }
      }
    }
  }
  return(c)
}

n <- 400
inicio <- proc.time()
resultado <- multiplicar_matrices(n)
fin <- proc.time()

tiempo_ms <- (fin[["elapsed"]] - inicio[["elapsed"]]) * 1000
cat(sprintf("Checksum: %.2f\n", sum(resultado)))
cat(sprintf("Tiempo (ms): %.2f\n", tiempo_ms))
```

### ***3\. JavaScript (TEMA2/codigo/benchmarking/JavaScript/matmul.js)***

```js
function multiplicarMatrices(n) {
  const a = Array.from({ length: n }, (_, i) =>
    Float64Array.from({ length: n }, (_, j) => (i + j) % 10)
  );
  const b = Array.from({ length: n }, (_, i) =>
    Float64Array.from({ length: n }, (_, j) => (i * j) % 10)
  );
  const c = Array.from({ length: n }, () => new Float64Array(n));

  for (let i = 0; i < n; i++) {
    for (let k = 0; k < n; k++) {
      const valA = a[i][k];
      if (valA !== 0.0) {
        for (let j = 0; j < n; j++) {
          c[i][j] += valA * b[k][j];
        }
      }
    }
  }
  return c;
}

const n = 400;
const inicio = performance.now();
const resultado = multiplicarMatrices(n);
const fin = performance.now();

let suma = 0.0;
for (let i = 0; i < n; i++) {
  for (let j = 0; j < n; j++) {
    suma += resultado[i][j];
  }
}

const memMB = process.memoryUsage().rss / (1024 * 1024);
console.log(`Checksum: ${suma.toFixed(2)}`);
console.log(`Tiempo (ms): ${(fin - inicio).toFixed(2)}`);
console.log(`Memoria RSS (MB): ${memMB.toFixed(2)}`);
```

### ***4\. Rust (TEMA2/codigo/benchmarking/Rust/src/matmul.rs)***

```
use std::time::Instant;

fn multiplicar_matrices(n: usize) -> Vec<Vec<f64>> {
    let mut a = vec![vec![0.0_f64; n]; n];
    let mut b = vec![vec![0.0_f64; n]; n];
    let mut c = vec![vec![0.0_f64; n]; n];

    for i in 0..n {
        for j in 0..n {
            a[i][j] = ((i + j) % 10) as f64;
            b[i][j] = ((i * j) % 10) as f64;
        }
    }

    for i in 0..n {
        for k in 0..n {
            let val_a = a[i][k];
            if val_a != 0.0 {
                for j in 0..n {
                    c[i][j] += val_a * b[k][j];
                }
            }
        }
    }
    c
}

fn main() {
    let n = 400;
    let inicio = Instant::now();
    let resultado = multiplicar_matrices(n);
    let duracion = inicio.elapsed();

    let mut suma = 0.0_f64;
    for fila in &resultado {
        for &val in fila {
            suma += val;
        }
    }

    println!("Checksum: {:.2}", suma);
    println!("Tiempo (ms): {:.2}", duracion.as_secs_f64() * 1000.0);
}
```

### ***5\. Zig (TEMA2/codigo/benchmarking/Zig/matmul.zig)***

```
const std = @import("std");

fn multiplicarMatrices(allocator: std.mem.Allocator, n: usize) ![]f64 {
    const total = n * n;
    const a = try allocator.alloc(f64, total);
    defer allocator.free(a);
    const b = try allocator.alloc(f64, total);
    defer allocator.free(b);
    const c = try allocator.alloc(f64, total);
    @memset(c, 0.0);

    for (0..n) |i| {
        for (0..n) |j| {
            a[i * n + j] = @floatFromInt((i + j) % 10);
            b[i * n + j] = @floatFromInt((i * j) % 10);
        }
    }

    for (0..n) |i| {
        for (0..n) |k| {
            const val_a = a[i * n + k];
            if (val_a != 0.0) {
                for (0..n) |j| {
                    c[i * n + j] += val_a * b[k * n + j];
                }
            }
        }
    }
    return c;
}

pub fn main() !void {
    const allocator = std.heap.page_allocator;
    const n: usize = 400;

    var threaded: std.Io.Threaded = .init(allocator, .{});
    defer threaded.deinit();
    const io = threaded.io();

    const inicio = std.Io.Clock.now(.awake, io);
    const resultado = try multiplicarMatrices(allocator, n);
    defer allocator.free(resultado);
    const fin = std.Io.Clock.now(.awake, io);

    var suma: f64 = 0.0;
    for (resultado) |val| {
        suma += val;
    }

    const tiempo_ms = @as(f64, @floatFromInt(fin.nanoseconds - inicio.nanoseconds)) / 1_000_000.0;
    var stdout_buf: [256]u8 = undefined;
    var stdout = std.Io.File.stdout().writer(io, &stdout_buf);
    try stdout.interface.print("Checksum: {d:.2}\n", .{suma});
    try stdout.interface.print("Tiempo (ms): {d:.2}\n", .{tiempo_ms});
    try stdout.interface.flush();
}
```

### ***6\. Mojo (TEMA2/codigo/benchmarking/Mojo/matmul.mojo)***

```
from std.time import perf_counter_ns

def multiplicar_matrices(n: Int) -> Float64:
    var total = n * n
    var a = List[Float64](capacity=total)
    var b = List[Float64](capacity=total)
    var c = List[Float64](capacity=total)

    for i in range(n):
        for j in range(n):
            a.append(Float64((i + j) % 10))
            b.append(Float64((i * j) % 10))
            c.append(0.0)

    for i in range(n):
        for k in range(n):
            var val_a = a[i * n + k]
            if val_a != 0.0:
                for j in range(n):
                    c[i * n + j] += val_a * b[k * n + j]

    var suma: Float64 = 0.0
    for idx in range(total):
        suma += c[idx]
    return suma

def main():
    var n = 400
    var inicio = perf_counter_ns()
    var suma = multiplicar_matrices(n)
    var fin = perf_counter_ns()

    var tiempo_ms = Float64(fin - inicio) / 1_000_000.0
    print("Checksum:", suma)
    print("Tiempo (ms):", tiempo_ms)
```

### ***Benchmarking y tabla comparativa de rendimiento***

El benchmarking constituye una herramienta empírica fundamental en ingeniería de software de alto nivel para validar el impacto real de las decisiones del compilador sobre el hardware físico. Las pruebas deben ejecutarse bajo condiciones idénticas en la misma máquina, promediando cinco ejecuciones por lenguaje y registrando la memoria residente máxima (RSS).

Especificaciones del entorno de prueba:

* Procesador (CPU): Intel Core i5-7500T @ 2.70 GHz (4 núcleos / 4 hilos)  
* Memoria RAM: 12 GB  
* Sistema Operativo: Microsoft Windows 10 Pro 64-bit (10.0.19045)

Tabla 3  
*Resultados de benchmarking para multiplicación de matrices cuadradas (N \= 400\)*

| Lenguaje de Programación | Paradigma Dominante | Mecanismo de Ejecución y Compilación | Tiempo de Ejecución Promedio (ms) | Consumo de Memoria Pico (MB) |
| :---- | :---- | :---- | :---- | :---- |
| R | Funcional, Vectorizado, Imperativo | Interpretado / Bytecode VM (GNU R) | 8 816.00 | 92.65 |
| Python | Multiparadigma (OO, Imperativo, Funcional) | Interpretado (CPython / VM) | 70 164.20 | 76.14 |
| JavaScript | Multiparadigma (Imperativo, OO, Funcional) | Compilación JIT (Motor V8 / Node.js) | 159.03 | 42.42 |
| Rust | Multiparadigma (Imperativo, Funcional) | Compilación Nativa (LLVM) | 90.52 | 6.83 |
| Zig | Imperativo, Estructural | Compilación Nativa (LLVM / Backend propio) | 42.34 | 6.09 |
| Mojo | Multiparadigma (Imperativo, OO, Funcional) | Compilación Nativa (MLIR \+ LLVM) vía Docker | 272.72 | 156.08 |

*Nota.* Resultados obtenidos tras ejecutar el algoritmo con N \= 400 en cinco iteraciones controladas sobre una Intel Core i5-7500T con 12 GB de RAM y Windows 10 Pro. La jerarquía de tiempos confirma el peso del mecanismo de ejecución por encima de la expresividad del lenguaje: Zig y Rust, con compilación nativa y estructuras contiguas de memoria, alcanzan los menores tiempos (42 ms y 91 ms) y un consumo cercano a los 6 MB, mientras Python paga el costo de su intérprete con estructuras de objetos dinámicas y tarda cerca de 70 segundos, dos órdenes de magnitud más. JavaScript sorprende al acercarse a los compilados (159 ms) gracias a la compilación JIT de V8 que optimiza los bucles calientes, aunque con un consumo de memoria intermedio (42 MB) atribuible al propio motor de ejecución. R queda en una posición intermedia (8.8 s) por su modelo de bytecode y aritmética vectorizada. Mojo, ejecutado bajo Docker, registra 273 ms y 156 MB: el tiempo refleja la compilación MLIR/LLVM de la corrida y la memoria incluye el arranque del runtime del contenedor, por lo que no es directamente comparable con los binarios nativos puros. El checksum idéntico en los seis lenguajes (1 051 200 000.00) garantiza que las diferencias provienen del entorno de ejecución y no de la lógica del algoritmo.

## **2.3 Actividad III: Diseño de un DSL para Sistemas Ciberfísicos de Vuelo y Control de Drones**

Para cerrar la Actividad III se diseñó **AERIX** (*Aerial Expressiveness for Robot Intelligence, eXtended*), un lenguaje de dominio específico cuyos programas describen misiones de vuelo de un UAV multirrotor. La especificación completa se encuentra en la carpeta [`dsl_drones/`](../codigo/dsl_drones/): el alfabeto, las reglas léxicas, las 39 palabras reservadas y el catálogo de tokens están en `especificacion_lexica.md`, mientras que la gramática EBNF, la precedencia de operadores y las restricciones semánticas están en `especificacion_sintactica.md` (resumidas en `gramatica.md`).

El lenguaje incorpora las nueve primitivas exigidas como palabras reservadas —armado y desarmado de motores, despegue, desplazamiento a coordenadas, giro, mantenimiento de posición, aterrizaje seguro, liberación de carga y registro de eventos— junto con lecturas de sensores (batería, temperatura, altitud, orientación, velocidad y distancia a obstáculos). Las magnitudes llevan unidad en el literal (`m`, `%`, `°C`, `s`), de modo que el intérprete detecta errores dimensionales antes del vuelo. La estructura de control usa bloques cerrados por palabra clave (`fin_si`, `fin_mientras`, `fin_mision`), lo que evita la ambigüedad del *dangling else*.

Los dos programas operativos ya están implementados y verificados. El **Escenario A** (`escenario_A.dsl`) modela una patrulla perimetral con evasión dinámica de obstáculos y gestión crítica de batería; el **Escenario B** (`escenario_B.dsl`) modela una misión de entrega en entorno variable con evaluación de condiciones de despegue y liberación de carga. Ambos se ejecutan con el intérprete propio de la carpeta `interprete/` (sin dependencias externas), que simula los cinco subsistemas del vehículo, registra la bitácora de eventos y valida al finalizar que los motores queden desarmados, la altitud sea cero y la batería permanezca en rango. Las evidencias de ejecución (árbol sintáctico, trayectorias 3D y salidas de texto) están en `TEMA2/evidencias/`.

# **3\. Conclusiones**

El análisis comparativo de los paradigmas demuestra que la elección de un modelo de cómputo afecta tanto la expresividad del código como la arquitectura interna del compilador, desde el uso de tablas de despacho dinámico en lenguajes orientados a objetos hasta el aislamiento de memoria en sistemas basados en actores. Aunque los lenguajes modernos convergen hacia diseños multiparadigma, su uso eficaz depende del criterio técnico del ingeniero para evitar la mezcla incoherente de estilos.

Desde la perspectiva morfológica y sintáctica, los seis entornos implementados evidencian dos filosofías marcadas: la delimitación explícita mediante llaves y puntos y comas (R, JavaScript, Rust y Zig) frente a la indentación significativa basada en tokens INDENT y DEDENT (Python y Mojo).

Los resultados empíricos del benchmarking confirman que el mecanismo de ejecución es el factor dominante del rendimiento en cómputo intensivo: la compilación nativa de Zig y Rust superó en más de dos órdenes de magnitud al intérprete de Python, mientras que la compilación JIT de JavaScript logró acercarse a los lenguajes compilados al optimizar los bucles calientes. La memoria pico mostró la misma tendencia, con los binarios nativos cerca de 6 MB frente a los 76-93 MB de los entornos interpretados y los 156 MB de Mojo bajo contenedor. Esto evidencia que la expresividad del lenguaje no basta para predecir el desempeño y que la elección del paradigma debe equilibrarse con la arquitectura de ejecución del problema.

En el plano del diseño de lenguajes, la Actividad III demostró que un DSL puede capturar el vocabulario del dominio y a la vez imponer garantías de seguridad verificables antes de la ejecución. AERIX tradujo los cinco subsistemas del dron en primitivas explícitas, incorporó unidades de medida en los literales para detectar errores dimensionales en tiempo de análisis y validó su gramática con dos programas operativos ejecutados por un intérprete propio. La experiencia confirma que acotar el dominio reduce la ambigüedad y permite que las verificaciones semánticas —batería en rango, motores desarmados, altitud final cero— se realicen de forma automática, algo imposible de garantizar con un lenguaje de propósito general sin instrumentación adicional.

# **4\. Distribución de contribuciones**

| Integrante | Contribuciones |
| --- | --- |
| Fabiola García | Setup inicial (README, Docker y scripts de automatización), Act I (marco teórico), Act II (código Python, R y JavaScript), revisión editorial del informe. |
| Ana Orellana | Act II (código Rust, Zig y Mojo, ejecución de benchmarks, tabla de resultados y especificaciones del hardware), redacción e integración del informe. |
| Elianny Ávila | Act III (especificaciones léxica y sintáctica, gramática, escenarios A y B, analizador léxico). |
| César Velásquez | Act III (AST, parser, evaluador, simulador, CLI, visualización 3D, capítulo 2.3 y evidencias). |

# **Referencias**

Aho, A. V., Lam, M. S., Sethi, R., & Ullman, J. D. (2006). *Compilers: Principles, techniques, and tools* (2.ª ed.). Pearson Addison-Wesley.

Ecma International. (2026). *ECMAScript 2026 language specification* (ECMA-262, 17.ª ed.). https\://tc39.es/ecma262/

Modular Inc. (2026). *Mojo manual: Language reference*. https\://docs.modular.com/mojo/manual/

Python Software Foundation. (2026). *The Python language reference*. https\://docs.python.org/3/reference/

R Core Team. (2026). *The R language definition*. R Foundation for Statistical Computing. https\://cran.r-project.org/doc/manuals/r-release/R-lang.html

Scott, M. L. (2015). *Programming language pragmatics* (4.ª ed.). Morgan Kaufmann.

Sebesta, R. W. (2016). *Concepts of programming languages* (11.ª ed.). Pearson.

The Rust Project Developers. (2026). *The Rust reference*. https\://doc.rust-lang.org/reference/

Zig Software Foundation. (2026). *Zig language reference*. https\://ziglang.org/documentation/master/