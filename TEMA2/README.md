# TEMA2 - Tema 2

**Producto de trabajo del grupo:** Equipo de Compiladores 2026-II
(eslogan: "Comprender el código, construir soluciones.")

## Índice de la estructura

- `codigo/` — código fuente desarrollado para el producto.
  - `codigo/benchmarking/` — pruebas de rendimiento multi-lenguaje.
    - `codigo/benchmarking/R/` — `main.R`
    - `codigo/benchmarking/Python/` — `main.py`, `requirements.txt`
    - `codigo/benchmarking/Rust/` — `Cargo.toml`, `src/main.rs`
    - `codigo/benchmarking/Mojo/` — `main.mojo`
    - `codigo/benchmarking/Zig/` — `main.zig`
    - `codigo/benchmarking/JavaScript/` — `main.js`, `package.json`
    - `codigo/benchmarking/resultados/` — `tabla_benchmarking.md`
    - `codigo/benchmarking/hardware_specs.md` — especificaciones del hardware
    - `codigo/benchmarking/run_benchmarks.ps1` — automatización de pruebas (pendiente)
  - `codigo/dsl_drones/` — DSL de escenarios de drones.
    - `codigo/dsl_drones/escenario_A.dsl`, `escenario_B.dsl`, `gramatica.md`
    - `codigo/dsl_drones/simulacion_3d/` — simulación tridimensional
- `evidencias/` — evidencias (capturas, salidas, registros), sin videos pesados.
- `informes/` — informe en normas APA
  (ver [`docs/plantilla_informe_APA.md`](../docs/plantilla_informe_APA.md)).
  - `informes/informe_tema2.md` — informe principal (redacción pendiente)
  - `informes/assets/` — diagramas e imágenes del informe
- `defensa/` — material de defensa (los `.pptx`/`.docx` no se suben al repositorio).
- `enlace_drive.txt` — enlace al video de defensa del producto en Google Drive.

## Instalación de Mojo (pendiente)

Mojo 1.2.0 no corre de forma nativa en Windows; solo Linux/macOS o Windows con WSL.
Cuando se necesite ejecutar `main.mojo`, instalar así:

- **WSL (Ubuntu 22.04 o superior):**
  1. `wsl --install -d Ubuntu`
  2. Dentro de WSL: `curl -LsSf https://astral.sh/uv/install.sh | sh`
  3. `uv pip install mojo` (o `uv init` + `uv add mojo`)
  4. Verificar: `mojo --version`
- **Alternativa con pixi:**
  `pixi init -c https://conda.modular.com/max/ -c conda-forge` + `pixi add mojo`
- **Alternativa con Docker:** contenedor Linux con Python + `uv pip install mojo`.
