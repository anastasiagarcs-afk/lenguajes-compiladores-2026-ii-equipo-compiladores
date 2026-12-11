| Lenguaje de Programación | Paradigma Dominante | Mecanismo de Ejecución y Compilación | Tiempo de Ejecución Promedio (ms) | Consumo de Memoria Pico (MB) |
|---|---|---|---|---|
| R | Funcional, Vectorizado, Imperativo | Interpretado / Bytecode VM (GNU R) | 8816.00 | 92.65 |
| Python | Multiparadigma (OO, Imperativo, Funcional) | Interpretado (CPython / VM) | 70164.20 | 76.14 |
| Rust | Multiparadigma (Imperativo, Funcional) | Compilación Nativa (LLVM) | 90.52 | 6.83 |
| Mojo | Multiparadigma (Imperativo, OO, Funcional) | Compilación Nativa (MLIR + LLVM) vía Docker | 272.72 | 156.08 |
| Zig | Imperativo, Estructural | Compilación Nativa (LLVM / Backend propio) | 42.34 | 6.09 |
| JavaScript | Multiparadigma (Imperativo, OO, Funcional) | Compilación JIT (Motor V8 / Node.js) | 159.03 | 42.42 |

*Nota.* Promedio de 5 ejecuciones por lenguaje sobre multiplicación de matrices densas de 400 x 400 en `f64` (N = 400, 64 millones de operaciones de multiplicación-acumulación). El tiempo corresponde al cronometrado interno del algoritmo (excluye arranque del proceso). La memoria pico es el *Peak Working Set* del proceso medido con `GetProcessMemoryInfo` de Windows; para Mojo se usa el *Maximum resident set size* de `/usr/bin/time -v` dentro del contenedor y se descarta la primera corrida en frío (compilación del módulo). Checksum de verificación idéntico en los seis lenguajes: 1 051 200 000.00.
