from std.time import perf_counter_ns

def multiplicar_matrices(n: Int) -> Float64:
    var total = n * n
    var a = List[Float64](capacity=total)
    var b = List[Float64](capacity=total)
    var c = List[Float64](capacity=total)

    for i in range(n):
        for j in range(n):
            a.append(Float64((i + j) % 10))
            b.append(Float64((i * j) % 10))
            c.append(0.0)

    for i in range(n):
        for k in range(n):
            var val_a = a[i * n + k]
            if val_a != 0.0:
                for j in range(n):
                    c[i * n + j] += val_a * b[k * n + j]

    var suma: Float64 = 0.0
    for idx in range(total):
        suma += c[idx]
    return suma

def main():
    var n = 400
    var inicio = perf_counter_ns()
    var suma = multiplicar_matrices(n)
    var fin = perf_counter_ns()

    var tiempo_ms = Float64(fin - inicio) / 1_000_000.0
    print("Checksum:", suma)
    print("Tiempo (ms):", tiempo_ms)