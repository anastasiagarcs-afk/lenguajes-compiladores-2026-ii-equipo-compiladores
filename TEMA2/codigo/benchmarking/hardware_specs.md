# Especificaciones del Hardware del Entorno

> **Instrucciones:** completar manualmente los datos de la máquina donde se
> ejecuten las pruebas de benchmarking. No modificar las versiones de los
> toolchains, ya que fueron detectadas automáticamente.

## Equipo

| Componente | Detalle |
|---|---|
| CPU | <!-- Completar: fabricante, modelo, núcleos/hilos, frecuencia --> |
| RAM | <!-- Completar: capacidad y tipo (p. ej. 16 GB DDR4) --> |
| Sistema Operativo | <!-- Completar: p. ej. Windows 11 Pro 64-bit --> |
| Almacenamiento | <!-- Completar: tipo (SSD/HDD) y capacidad --> |
| GPU | <!-- Completar o indicar "No aplica" --> |

## Versiones de los toolchains (detectadas automáticamente)

| Lenguaje | Versión | Toolchain / gestor | Notas |
|---|---|---|---|
| Python | 3.14.5 | CPython + pip | Instalación previa |
| Node.js | v24.15.0 | npm 11.12.1 | Instalación previa (JavaScript) |
| Rust | 1.100.1 | rustup 1.29.3 (toolchain stable) | `%USERPROFILE%\.cargo` |
| R | 4.6.2 | R for Windows (Rscript) | vía winget (`RProject.R`) |
| Zig | 0.17.1 | Zig toolchain | `%LOCALAPPDATA%\Programs\zig` |
| Mojo | No instalado | Requiere WSL o Linux (ver `TEMA2/README.md`) | Pendiente |

## Notas metodológicas

- Registrar aquí condiciones relevantes: modo de energía, procesos en segundo
  plano, número de repeticiones de cada medición y tratamiento de valores atípicos.
- Si un lenguaje se ejecuta bajo WSL/Docker (p. ej. Mojo), indicarlo en la columna
  "Mecanismo de Ejecución y Compilación" de `resultados/tabla_benchmarking.md`.
