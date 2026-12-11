const std = @import("std");

fn multiplicarMatrices(allocator: std.mem.Allocator, n: usize) ![]f64 {
    const total = n * n;
    const a = try allocator.alloc(f64, total);
    defer allocator.free(a);
    const b = try allocator.alloc(f64, total);
    defer allocator.free(b);
    const c = try allocator.alloc(f64, total);
    @memset(c, 0.0);

    for (0..n) |i| {
        for (0..n) |j| {
            a[i * n + j] = @floatFromInt((i + j) % 10);
            b[i * n + j] = @floatFromInt((i * j) % 10);
        }
    }

    for (0..n) |i| {
        for (0..n) |k| {
            const val_a = a[i * n + k];
            if (val_a != 0.0) {
                for (0..n) |j| {
                    c[i * n + j] += val_a * b[k * n + j];
                }
            }
        }
    }
    return c;
}

pub fn main() !void {
    const allocator = std.heap.page_allocator;
    const n: usize = 400;

    var threaded: std.Io.Threaded = .init(allocator, .{});
    defer threaded.deinit();
    const io = threaded.io();

    const inicio = std.Io.Clock.now(.awake, io);
    const resultado = try multiplicarMatrices(allocator, n);
    defer allocator.free(resultado);
    const fin = std.Io.Clock.now(.awake, io);

    var suma: f64 = 0.0;
    for (resultado) |val| {
        suma += val;
    }

    const tiempo_ms = @as(f64, @floatFromInt(fin.nanoseconds - inicio.nanoseconds)) / 1_000_000.0;
    var stdout_buf: [256]u8 = undefined;
    var stdout = std.Io.File.stdout().writer(io, &stdout_buf);
    try stdout.interface.print("Checksum: {d:.2}\n", .{suma});
    try stdout.interface.print("Tiempo (ms): {d:.2}\n", .{tiempo_ms});
    try stdout.interface.flush();
}