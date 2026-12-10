multiplicar_matrices <- function(n) {
  a <- matrix(0.0, nrow = n, ncol = n)
  b <- matrix(0.0, nrow = n, ncol = n)
  c <- matrix(0.0, nrow = n, ncol = n)

  for (i in 1:n) {
    for (j in 1:n) {
      a[i, j] <- ((i - 1) + (j - 1)) %% 10
      b[i, j] <- ((i - 1) * (j - 1)) %% 10
    }
  }

  for (i in 1:n) {
    for (k in 1:n) {
      val_a <- a[i, k]
      if (val_a != 0.0) {
        for (j in 1:n) {
          c[i, j] <- c[i, j] + val_a * b[k, j]
        }
      }
    }
  }
  return(c)
}

n <- 400
inicio <- proc.time()
resultado <- multiplicar_matrices(n)
fin <- proc.time()

tiempo_ms <- (fin[["elapsed"]] - inicio[["elapsed"]]) * 1000
cat(sprintf("Checksum: %.2f\n", sum(resultado)))
cat(sprintf("Tiempo (ms): %.2f\n", tiempo_ms))