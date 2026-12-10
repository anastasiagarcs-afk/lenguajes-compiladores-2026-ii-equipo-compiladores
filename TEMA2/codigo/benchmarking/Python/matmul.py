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