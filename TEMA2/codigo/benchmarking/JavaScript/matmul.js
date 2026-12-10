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