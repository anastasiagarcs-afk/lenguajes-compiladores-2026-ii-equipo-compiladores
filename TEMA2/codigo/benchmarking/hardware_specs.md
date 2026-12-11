# Especificaciones del Hardware del Entorno

> **Instrucciones:** completar manualmente los datos de la máquina donde se
> ejecuten las pruebas de benchmarking. No modificar las versiones de los
> toolchains, ya que fueron detectadas automáticamente.

## Equipo

| Componente | Detalle |
|---|---|
| CPU | Intel Core i5-7500T @ 2.70 GHz — 4 núcleos / 4 hilos |
| RAM | 12 GB (12 598 788 096 bytes) |
| Sistema Operativo | Microsoft Windows 10 Pro 64-bit (10.0.19045) |
| Almacenamiento | SSD NVMe M.2 256 GB (addlink PCIe G3x4) + HDD 500 GB (ST500LM021) |
| GPU | Intel HD Graphics 630 (integrada) |

## Versiones de los toolchains (detectadas automáticamente)

| Lenguaje | Versión | Toolchain / gestor | Notas |
|---|---|---|---|
| Python | 3.14.5 | CPython + pip | Instalación previa |
| Node.js | v24.15.0 | npm 11.12.1 | Instalación previa (JavaScript) |
| Rust | 1.100.1 | rustup 1.29.3 (toolchain stable, MSVC) | `%USERPROFILE%\.cargo`; linker de Visual Studio Build Tools 2022 |
| R | 4.6.2 | R for Windows (Rscript) | vía winget (`RProject.R`); `C:\Program Files\R\R-4.6.2\bin\Rscript.exe` |
| Zig | 0.17.1 | Zig toolchain | `%LOCALAPPDATA%\Programs\zig` |
| Mojo | 1.2.0 | Docker Desktop (imagen `python:3.12-slim-bookworm` + `pip install mojo==1.2.0`) | Solo Linux; se ejecuta vía contenedor |

## Notas metodológicas

- Registrar aquí condiciones relevantes: modo de energía, procesos en segundo
  plano, número de repeticiones de cada medición y tratamiento de valores atípicos.
- Si un lenguaje se ejecuta bajo WSL/Docker (p. ej. Mojo), indicarlo en la columna
  "Mecanismo de Ejecución y Compilación" de `resultados/tabla_benchmarking.md`.

Condiciones de la corrida registrada:

- 5 repeticiones por lenguaje; se reporta el promedio aritmético del tiempo cronometrado
  internamente por cada programa y el pico de memoria del proceso.
- Memoria pico: *Peak Working Set* vía `GetProcessMemoryInfo` (Windows) para R, Python,
  JavaScript, Rust y Zig; *Maximum resident set size* de `/usr/bin/time -v` para Mojo.
- En R el cálculo ocurre en el proceso hijo de `Rscript`; se siguió ese proceso para medir
  el pico. En Mojo se descartó la primera corrida en frío (compilación del módulo dentro
  del contenedor) y se promediaron las cuatro restantes.
- Zig se compiló una sola vez con `-O ReleaseFast` y se ejecutó el binario nativo;
  Rust se compiló en perfil `--release`.
- Todos los programas imprimen el mismo checksum (1 051 200 000.00), lo que confirma
  equivalencia numérica del algoritmo entre lenguajes.
