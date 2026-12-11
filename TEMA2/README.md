# TEMA2 - Tema 2

**Producto de trabajo del grupo:** Equipo de Compiladores 2026-II
(eslogan: "Comprender el código, construir soluciones.")

## Tema 2: Benchmarking Multi-Lenguaje y DSL de Drones

### Herramientas necesarias

| Lenguaje | Versión recomendada | Comando de instalación | Notas |
|---|---|---|---|
| Python | 3.12 o superior | `winget install Python.Python.3.12` · deps: `pip install -r requirements.txt` | Instalado: 3.14.5 |
| JavaScript | Node.js LTS | `winget install OpenJS.NodeJS.LTS` · deps: `npm install` (en `JavaScript/`) | npm 11.x incluido |
| Rust | toolchain `stable` | `winget install Rustlang.Rustup` · luego `rustup default stable` | `cargo` incluido |
| R | 4.6.x | `winget install RProject.R` | `Rscript` queda en PATH |
| Zig | 0.17.x | `winget install zig.zig` | |
| Mojo | 1.2.0 | **Vía Docker** (no corre nativo en Windows) | Ver "Mojo vía Docker" |

#### Mojo vía Docker

Mojo solo corre en Linux/macOS; en Windows se ejecuta dentro de un contenedor Docker:

- **Imagen:** se construye localmente con el
  [`Dockerfile`](codigo/benchmarking/Mojo/Dockerfile) de esta carpeta, sobre la imagen
  oficial `python:3.12-slim` + el paquete oficial de Modular
  [mojo v1.2.0 en PyPI](https://pypi.org/project/mojo/).
- **Requisito:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) corriendo.
- **Comandos:**

```powershell
# Construir la imagen (desde la raíz del repo)
docker build -t tema2-mojo-benchmark codigo\benchmarking\Mojo\

# Ejecutar main.mojo dentro del contenedor
docker run --rm tema2-mojo-benchmark

# Verificar la versión de Mojo
docker run --rm tema2-mojo-benchmark mojo --version
```

### Cómo ejecutar los benchmarks

| Lenguaje | Comando | Carpeta |
|---|---|---|
| Python | `python main.py` | `codigo/benchmarking/Python/` |
| JavaScript | `node main.js` | `codigo/benchmarking/JavaScript/` |
| R | `Rscript main.R` | `codigo/benchmarking/R/` |
| Rust | `cargo run --release` | `codigo/benchmarking/Rust/` |
| Zig | `zig run main.zig` | `codigo/benchmarking/Zig/` |
| Mojo | `.\run_mojo_benchmark.ps1` | `codigo/benchmarking/Mojo/` |

### Automatización

[`codigo/benchmarking/run_benchmarks.ps1`](codigo/benchmarking/run_benchmarks.ps1)
orquesta la ejecución de los seis lenguajes —incluido Mojo vía Docker con
[`Mojo/run_mojo_benchmark.ps1`](codigo/benchmarking/Mojo/run_mojo_benchmark.ps1)—
y servirá para registrar tiempo y memoria en
[`codigo/benchmarking/resultados/`](codigo/benchmarking/resultados/).

## Índice de la estructura

- `codigo/` — código fuente desarrollado para el producto.
  - `codigo/benchmarking/` — pruebas de rendimiento multi-lenguaje.
    - `codigo/benchmarking/R/` — `main.R`
    - `codigo/benchmarking/Python/` — `main.py`, `requirements.txt`
    - `codigo/benchmarking/Rust/` — `Cargo.toml`, `src/main.rs`
    - `codigo/benchmarking/Mojo/` — `main.mojo`, `Dockerfile`, `run_mojo_benchmark.ps1`
    - `codigo/benchmarking/Zig/` — `main.zig`
    - `codigo/benchmarking/JavaScript/` — `main.js`, `package.json`
    - `codigo/benchmarking/resultados/` — `tabla_benchmarking.md`
    - `codigo/benchmarking/hardware_specs.md` — especificaciones del hardware
    - `codigo/benchmarking/run_benchmarks.ps1` — orquestador de pruebas
  - `codigo/dsl_drones/` — DSL de escenarios de drones.
    - `codigo/dsl_drones/escenario_A.dsl`, `escenario_B.dsl`, `gramatica.md`
    - `codigo/dsl_drones/simulacion_3d/` — simulación tridimensional
- `evidencias/` — evidencias (capturas, salidas, registros), sin videos pesados.
- `informes/` — informe en normas APA
  (ver [`docs/plantilla_informe_APA.md`](../docs/plantilla_informe_APA.md)).
  - `informes/informe_tema2.pdf` — informe final en PDF (normas APA), se incorpora al cierre
  - `informes/assets/` — diagramas e imágenes del informe
- `defensa/` — material de defensa (los `.pptx`/`.docx` no se suben al repositorio).
- `enlace_drive.txt` — enlace al video de defensa del producto en Google Drive.
