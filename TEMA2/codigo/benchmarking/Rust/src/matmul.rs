use std::time::Instant;

fn multiplicar_matrices(n: usize) -> Vec<Vec<f64>> {
    let mut a = vec![vec![0.0_f64; n]; n];
    let mut b = vec![vec![0.0_f64; n]; n];
    let mut c = vec![vec![0.0_f64; n]; n];

    for i in 0..n {
        for j in 0..n {
            a[i][j] = ((i + j) % 10) as f64;
            b[i][j] = ((i * j) % 10) as f64;
        }
    }

    for i in 0..n {
        for k in 0..n {
            let val_a = a[i][k];
            if val_a != 0.0 {
                for j in 0..n {
                    c[i][j] += val_a * b[k][j];
                }
            }
        }
    }
    c
}

fn main() {
    let n = 400;
    let inicio = Instant::now();
    let resultado = multiplicar_matrices(n);
    let duracion = inicio.elapsed();

    let mut suma = 0.0_f64;
    for fila in &resultado {
        for &val in fila {
            suma += val;
        }
    }

    println!("Checksum: {:.2}", suma);
    println!("Tiempo (ms): {:.2}", duracion.as_secs_f64() * 1000.0);
}