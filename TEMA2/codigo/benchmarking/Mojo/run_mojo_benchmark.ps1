# run_mojo_benchmark.ps1
# Ejecuta matmul.mojo dentro de un contenedor Docker y mide tiempo y memoria pico.
# Requiere Docker Desktop corriendo. No contiene logica de algoritmos.

$ErrorActionPreference = "Continue"
$ImageName = "tema2-mojo-benchmark"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# 1. Construir la imagen (usa el cache de capas de Docker)
Write-Output "== Construyendo imagen $ImageName =="
docker build -t $ImageName $ScriptDir 2>&1 | Out-Host

# 2. Ejecutar el benchmark dentro del contenedor
#    - /usr/bin/time -v reporta "Maximum resident set size" (memoria pico, en KB)
#    - Measure-Command mide el tiempo total en el host (incluye arranque del contenedor)
Write-Output "== Ejecutando matmul.mojo en el contenedor =="
$medicion = Measure-Command {
    docker run --rm $ImageName /usr/bin/time -v mojo matmul.mojo 2>&1 | Out-Host
}
Write-Output ("Tiempo total en el host (ms): {0:N2}" -f $medicion.TotalMilliseconds)

# TODO: capturar "Maximum resident set size" de la salida de /usr/bin/time -v y convertirlo a MB
# TODO: repetir la medicion N veces, descartar valores atipicos y promediar
# TODO: registrar los resultados en ..\resultados\tabla_benchmarking.md
