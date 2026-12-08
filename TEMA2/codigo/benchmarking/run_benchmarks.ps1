# run_benchmarks.ps1
# Orquestador de benchmarks del Tema 2: invoca cada implementacion y dejara
# registrado tiempo/memoria en resultados/. No contiene logica de algoritmos.

$ErrorActionPreference = "Continue"
$Base = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Output "== Benchmarking multi-lenguaje (Tema 2) =="

# --- Python ---
Write-Output "[Python]"
# TODO: medir tiempo y memoria
python "$Base\Python\main.py"

# --- JavaScript ---
Write-Output "[JavaScript]"
# TODO: medir tiempo y memoria
node "$Base\JavaScript\main.js"

# --- R ---
Write-Output "[R]"
# TODO: medir tiempo y memoria
Rscript "$Base\R\main.R"

# --- Rust ---
Write-Output "[Rust]"
# TODO: medir tiempo y memoria
Push-Location "$Base\Rust"
cargo run --release
Pop-Location

# --- Zig ---
Write-Output "[Zig]"
# TODO: medir tiempo y memoria
zig run "$Base\Zig\main.zig"

# --- Mojo (via Docker) ---
Write-Output "[Mojo]"
& "$Base\Mojo\run_mojo_benchmark.ps1"

Write-Output "== Fin =="
# TODO: consolidar mediciones en resultados\tabla_benchmarking.md
