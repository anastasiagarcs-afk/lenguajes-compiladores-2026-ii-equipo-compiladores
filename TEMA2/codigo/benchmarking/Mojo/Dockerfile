FROM python:3.12-slim-bookworm

# Mojo 1.2.0: paquete oficial de Modular en PyPI (solo Linux; por eso Docker en Windows).
# El paquete 'time' de Debian permite medir memoria pico (Maximum resident set size).
RUN pip install --no-cache-dir mojo==1.2.0 \
    && apt-get update \
    && apt-get install -y --no-install-recommends time \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY matmul.mojo .

CMD ["mojo", "matmul.mojo"]
