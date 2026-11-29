from app.services.extractor import (
    dividir_questoes,
    extrair_alternativas,
    classificar_tipo,
    detectar_anulacao,
    gerar_id
)


def test_dividir_questoes():
    texto = """
1. Primeira questão com conteúdo suficiente para o teste.
2. Segunda questão com conteúdo suficiente para o teste.
"""

    resultado = dividir_questoes(texto)

    assert len(resultado) == 2
    assert resultado[0]["numero"] == 1
    assert resultado[1]["numero"] == 2


def test_extrair_alternativas():
    texto = """
A) Alternativa um
B) Alternativa dois
C) Alternativa três
"""

    resultado = extrair_alternativas(texto)

    assert len(resultado) == 3
    assert "A" in resultado
    assert "B" in resultado
    assert "C" in resultado


def test_classificar_objetiva():
    assert classificar_tipo({
        "A": "Um",
        "B": "Dois"
    }) == "objetiva"


def test_classificar_discursiva():
    assert classificar_tipo({}) == "discursiva"


def test_detectar_anulada():
    assert detectar_anulacao("Questão anulada")


def test_nao_detectar_anulada():
    assert not detectar_anulacao(
        "Questão sobre sustentabilidade"
    )


def test_gerar_id_deterministico():
    primeiro = gerar_id(
        "hash-teste",
        1,
        10
    )

    segundo = gerar_id(
        "hash-teste",
        1,
        10
    )

    terceiro = gerar_id(
        "hash-teste",
        2,
        10
    )

    assert primeiro == segundo
    assert primeiro != terceiro