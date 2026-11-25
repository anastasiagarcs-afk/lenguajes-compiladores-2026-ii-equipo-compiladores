"""Suite de pruebas automatizadas para FEN (23 casos)."""

import pytest
from lark import UnexpectedInput

from src.fen_parser import parse_fen, validar_fen


# --- Grupo 1: FEN validos (8 pruebas) ---

def test_fen_posicion_inicial():
    reg = parse_fen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
    assert reg.turno == "w"
    assert reg.enroques == "KQkq"
    assert reg.al_paso == "-"
    assert reg.medias == 0
    assert reg.jugada == 1
    assert validar_fen(reg) == []


def test_fen_estandar_tras_1_e4():
    reg = parse_fen("rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1")
    assert reg.turno == "b"
    assert reg.al_paso == "e3"
    assert validar_fen(reg) == []


def test_fen_estandar_tras_1_c5():
    reg = parse_fen("rnbqkbnr/pp1ppppp/8/2p5/4P3/8/PPPP1PPP/RNBQKBNR w KQkq c6 0 2")
    assert reg.turno == "w"
    assert reg.al_paso == "c6"
    assert reg.jugada == 2
    assert validar_fen(reg) == []


def test_fen_estandar_tras_2_nf3():
    reg = parse_fen("rnbqkbnr/pp1ppppp/8/2p5/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2")
    assert reg.medias == 1
    assert validar_fen(reg) == []


def test_fen_posicion_minima_reyes():
    reg = parse_fen("4k3/8/8/8/8/8/8/4K3 w - - 0 1")
    assert validar_fen(reg) == []


@pytest.mark.parametrize(
    "enroque",
    ["Kk", "Kq", "Qq"],
)
def test_fen_enroques_sin_letras_intermedias(enroque):
    reg = parse_fen(f"r3k2r/8/8/8/8/8/8/R3K2R w {enroque} - 0 1")
    assert reg.enroques == enroque
    assert validar_fen(reg) == []


# --- Grupo 2: FEN sintacticamente invalidos (8 pruebas) ---

@pytest.mark.parametrize(
    "cadena",
    [
        "8/8/8 w - - 0 1",                                              # Filas faltantes
        "rnbqkbnr/pppppppp/44/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",    # Digitos adyacentes (44)
        "rnbqkbnr/pppppppp/7/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",     # Fila suma 7 (< 8)
        "rnbqkbnr/pppppppp/8P/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",    # Fila suma 9 (> 8)
        "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR x KQkq - 0 1",     # Turno fuera de alfabeto
        "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w QK - 0 1",       # Enroques desordenados
        "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq e4 0 1",    # Al paso en fila invalida
        "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 0",     # Numero de jugada 0
    ],
)
def test_fen_sintacticamente_invalido(cadena):
    with pytest.raises(UnexpectedInput):
        parse_fen(cadena)


# --- Grupo 3: FEN semanticamente invalidos (7 pruebas) ---

def test_fen_sin_rey_blanco():
    reg = parse_fen("4k3/8/8/8/8/8/8/8 w - - 0 1")
    errores = validar_fen(reg)
    assert any("rey blanco" in e for e in errores)


def test_fen_dos_reyes_negros():
    reg = parse_fen("3kk3/8/8/8/8/8/8/4K3 w - - 0 1")
    errores = validar_fen(reg)
    assert any("rey negro" in e for e in errores)


def test_fen_peon_en_fila_8():
    reg = parse_fen("P3k3/8/8/8/8/8/8/4K3 w - - 0 1")
    errores = validar_fen(reg)
    assert any("fila 8" in e for e in errores)


def test_fen_peon_en_fila_1():
    reg = parse_fen("4k3/8/8/8/8/8/8/p3K3 w - - 0 1")
    errores = validar_fen(reg)
    assert any("fila 1" in e for e in errores)


def test_fen_enroque_sin_torre():
    reg = parse_fen("4k3/8/8/8/8/8/8/4K3 w K - 0 1")
    errores = validar_fen(reg)
    assert any("Enroque corto blanco" in e for e in errores)


def test_fen_al_paso_incoherente_con_turno():
    reg = parse_fen("rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR w KQkq e3 0 1")
    errores = validar_fen(reg)
    assert any("fila 3" in e for e in errores)


def test_fen_al_paso_sin_peon_en_cuarta():
    reg = parse_fen("4k3/8/8/8/8/8/8/4K3 b - e3 0 1")
    errores = validar_fen(reg)
    assert any("e3" in e for e in errores)
