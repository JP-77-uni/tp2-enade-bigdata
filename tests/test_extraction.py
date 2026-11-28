
from app.services.extractor import (
    dividir_questoes,
    extrair_alternativas,
    classificar_tipo,
    detectar_anulacao
)


def test_dividir_questoes():
    texto = """
    1. Primeira questão com conteúdo suficiente.
    2. Segunda questão com conteúdo suficiente.
    """

    resultado = dividir_questoes(texto)

    assert len(resultado) == 2


def test_extrair_alternativas():
    texto = """
    A) Alternativa um
    B) Alternativa dois
    C) Alternativa três
    """

    resultado = extrair_alternativas(texto)

    assert len(resultado) == 3
    assert "A" in resultado


def test_classificar_objetiva():
    assert classificar_tipo({
        "A": "Um",
        "B": "Dois"
    }) == "objetiva"


def test_classificar_discursiva():
    assert classificar_tipo({}) == "discursiva"


def test_detectar_anulada():
    assert detectar_anulacao("Questão anulada")