"""Suite de pruebas automatizadas para PGN (20 casos)."""

from pathlib import Path
import pytest
from lark import UnexpectedInput

from src.pgn_parser import RavNode, parse_pgn, validar_pgn

FIXTURE_FISCHER = Path(__file__).parent / "fixtures" / "fischer.pgn"


def _encabezado_basico(result: str = "1-0") -> str:
    return (
        '[Event "UNEG Test"]\n'
        '[Site "Puerto Ordaz, VEN"]\n'
        '[Date "2026.11.24"]\n'
        '[Round "1"]\n'
        '[White "Jugador, A." ]\n'.replace(" ]", "]")
        + '[Black "Jugador, B."]\n'
        + f'[Result "{result}"]\n\n'
    )


# --- Grupo 4: PGN validos (7 pruebas) ---

def test_pgn_fischer_spassky():
    contenido = FIXTURE_FISCHER.read_text(encoding="utf-8")
    partidas = parse_pgn(contenido)
    assert len(partidas) == 1
    assert partidas[0].contar_jugadas_san() == 16
    assert partidas[0].terminacion == "1/2-1/2"
    assert len(partidas[0].etiquetas) == 7
    assert validar_pgn(partidas) == []


def test_pgn_variantes_anidadas():
    texto = _encabezado_basico("1-0") + "1. e4 (1. d4 d5 (1... Nf6)) e5 1-0"
    partidas = parse_pgn(texto)
    assert len(partidas) == 1
    ravs = [e for e in partidas[0].elementos if isinstance(e, RavNode)]
    assert len(ravs) == 1
    subravs = [e for e in ravs[0].elementos if isinstance(e, RavNode)]
    assert len(subravs) == 1
    assert validar_pgn(partidas) == []


def test_pgn_con_comentarios_y_nags():
    texto = (
        _encabezado_basico("*")
        + "1. e4 { apertura de rey } e5 $1 ; comentario de linea\n2. Nf3 Nc6 *"
    )
    partidas = parse_pgn(texto)
    assert validar_pgn(partidas) == []


def test_pgn_con_coronacion_y_jaque():
    texto = _encabezado_basico("1-0") + "1. e8=Q+ Kg7 2. exd8=Q# 1-0"
    partidas = parse_pgn(texto)
    assert partidas[0].contar_jugadas_san() == 3
    assert validar_pgn(partidas) == []


def test_pgn_con_enroque_largo():
    texto = _encabezado_basico("0-1") + "1. O-O-O O-O 0-1"
    partidas = parse_pgn(texto)
    assert validar_pgn(partidas) == []


def test_pgn_con_setup_y_fen_valido():
    texto = (
        _encabezado_basico("*").rstrip()
        + '\n[SetUp "1"]\n'
        + '[FEN "4k3/8/8/8/8/8/8/4K3 w - - 0 1"]\n\n1. Ke2 *'
    )
    partidas = parse_pgn(texto)
    assert validar_pgn(partidas) == []


def test_pgn_multiples_partidas():
    p1 = _encabezado_basico("1-0") + "1. e4 e5 1-0\n\n"
    p2 = _encabezado_basico("0-1") + "1. d4 d5 0-1\n"
    partidas = parse_pgn(p1 + p2)
    assert len(partidas) == 2
    assert validar_pgn(partidas) == []


# --- Grupo 5: PGN sintacticamente invalidos (6 pruebas) ---

@pytest.mark.parametrize(
    "texto",
    [
        "1. e4 (1. d4 d5 1-0",          # Variante sin cerrar
        "1. e4 1. d4) 1-0",            # Parentesis de cierre sobrante
        "1. e4 e5",                    # Movetext truncado sin marcador final
        '[Event "Sin cierre] 1. e4 *', # Etiqueta sin comilla de cierre
        "1. Nf9 e5 1-0",               # Jugada SAN invalida
        "1. e4=Q e5 1-0",              # Coronacion en fila distinta de 1 u 8
    ],
)
def test_pgn_sintacticamente_invalido(texto):
    with pytest.raises(UnexpectedInput):
        parse_pgn(texto)


# --- Grupo 6: PGN semanticamente invalidos (7 pruebas) ---

def test_pgn_result_incoherente():
    texto = _encabezado_basico("1-0") + "1. e4 e5 0-1"
    partidas = parse_pgn(texto)
    errores = validar_pgn(partidas)
    assert any("no coincide" in e for e in errores)


def test_pgn_etiqueta_duplicada():
    texto = '[Event "A"]\n' + _encabezado_basico("1-0") + "1. e4 e5 1-0"
    partidas = parse_pgn(texto)
    errores = validar_pgn(partidas)
    assert any("duplicada" in e for e in errores)


def test_pgn_falta_seven_tag_roster():
    texto = '[Event "Solo uno"]\n\n1. e4 e5 *'
    partidas = parse_pgn(texto)
    errores = validar_pgn(partidas)
    assert any("Seven Tag Roster" in e for e in errores)


def test_pgn_nag_fuera_de_rango():
    texto = _encabezado_basico("*") + "1. e4 $300 e5 *"
    partidas = parse_pgn(texto)
    errores = validar_pgn(partidas)
    assert any("NAG $300" in e for e in errores)


def test_pgn_nag_fuera_de_rango_en_variante():
    texto = _encabezado_basico("*") + "1. e4 (1. d4 $999) e5 *"
    partidas = parse_pgn(texto)
    errores = validar_pgn(partidas)
    assert any("NAG $999" in e for e in errores)


def test_pgn_numeros_de_jugada_desordenados():
    texto = _encabezado_basico("*") + "2. e4 e5 1. Nf3 *"
    partidas = parse_pgn(texto)
    errores = validar_pgn(partidas)
    assert any("fuera de orden" in e for e in errores)


def test_pgn_setup_sin_etiqueta_fen():
    texto = _encabezado_basico("*").rstrip() + '\n[SetUp "1"]\n\n1. e4 *'
    partidas = parse_pgn(texto)
    errores = validar_pgn(partidas)
    assert any("requiere la etiqueta FEN" in e for e in errores)
