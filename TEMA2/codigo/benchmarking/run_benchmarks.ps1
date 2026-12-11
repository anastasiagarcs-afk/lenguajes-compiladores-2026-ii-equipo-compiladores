# run_benchmarks.ps1
# Orquestador de benchmarks del Tema 2: invoca cada implementacion y deja
# registrado tiempo/memoria en resultados/. No contiene logica de algoritmos.

$ErrorActionPreference = "Continue"
$Base = Split-Path -Parent $MyInvocation.MyCommand.Path
$Rscript = "C:\Program Files\R\R-4.6.2\bin\Rscript.exe"

Write-Output "== Benchmarking multi-lenguaje (Tema 2) =="

# --- Python ---
Write-Output "[Python]"
python "$Base\Python\matmul.py"

# --- JavaScript ---
Write-Output "[JavaScript]"
node "$Base\JavaScript\matmul.js"

# --- R ---
Write-Output "[R]"
if (Test-Path $Rscript) {
    & $Rscript "$Base\R\matmul.R"
} else {
    Rscript "$Base\R\matmul.R"
}

# --- Rust ---
Write-Output "[Rust]"
Push-Location "$Base\Rust"
cargo run --release
Pop-Location

# --- Zig ---
Write-Output "[Zig]"
zig run -O ReleaseFast "$Base\Zig\matmul.zig"

# --- Mojo (via Docker) ---
Write-Output "[Mojo]"
& "$Base\Mojo\run_mojo_benchmark.ps1"

Write-Output "== Fin =="
# TODO: consolidar mediciones en resultados\tabla_benchmarking.md
