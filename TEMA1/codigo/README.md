# Codigo fuente — Tema 1 (Planteamiento 13: GLC en BNF, EBNF y LBNF aplicadas a FEN y PGN)

## Instalacion de dependencias

```bash
pip install -r requirements.txt
```

## Ejecucion de pruebas (43 casos)

```bash
python -m pytest -q
```

## Corridas manuales por consola

```bash
python -m src.cli fen "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1"
python -m src.cli pgn tests/fixtures/fischer.pgn
```

## Generacion automatica de registros para evidencias/

```bash
python generar_evidencias.py
```
