from app.services.extractor import (
    dividir_questoes,
    extrair_alternativas,
    classificar_tipo,
    detectar_anulacao,
    gerar_id
)


def test_dividir_questoes():
    paginas = [
        {
            "pagina": 1,
            "texto": """
QUESTÃO 1
Primeira questão com conteúdo suficiente para o teste de extração.

QUESTÃO 2
Segunda questão com conteúdo suficiente para o teste de extração.
"""
        }
    ]

    resultado = dividir_questoes(paginas)

    assert len(resultado) == 2
    assert resultado[0]["numero"] == 1
    assert resultado[1]["numero"] == 2
    assert resultado[0]["pagina"] == 1
    assert resultado[1]["pagina"] == 1


def test_extrair_alternativas_em_linhas_separadas():
    texto = """
A Alternativa um
B Alternativa dois
C Alternativa três
D Alternativa quatro
"""

    resultado = extrair_alternativas(texto)

    assert len(resultado) == 4
    assert resultado["A"] == "Alternativa um"
    assert resultado["B"] == "Alternativa dois"
    assert resultado["C"] == "Alternativa três"
    assert resultado["D"] == "Alternativa quatro"


def test_extrair_alternativas_inline():
    texto = (
        "Enunciado da questão com conteúdo suficiente. "
        "A) Primeira alternativa. "
        "B) Segunda alternativa. "
        "C) Terceira alternativa. "
        "D) Quarta alternativa."
    )

    resultado = extrair_alternativas(texto)

    assert len(resultado) == 4
    assert resultado["A"] == "Primeira alternativa."
    assert resultado["B"] == "Segunda alternativa."
    assert resultado["C"] == "Terceira alternativa."
    assert resultado["D"] == "Quarta alternativa."


def test_extrair_alternativas_inline_sem_pontuacao():
    texto = (
        "Enunciado da questão. "
        "A Exposição temporária de máscaras africanas. "
        "B Retorno ao Brasil do Manto Tupinambá. "
        "C Aquisição de artefatos maias em leilão. "
        "D Digitalização de cerâmicas em Lisboa."
    )

    resultado = extrair_alternativas(texto)

    assert len(resultado) == 4
    assert resultado["A"].startswith("Exposição temporária")
    assert resultado["B"].startswith("Retorno ao Brasil")
    assert resultado["C"].startswith("Aquisição")
    assert resultado["D"].startswith("Digitalização")

def test_classificar_objetiva():
    assert classificar_tipo({
        "A": "Um",
        "B": "Dois",
        "C": "Tres",
        "D": "Quatro"
    }) == "objetiva"


def test_classificar_discursiva():
    assert classificar_tipo({}) == "discursiva"


def test_classificar_com_alternativas_incompletas():
    assert classificar_tipo({
        "A": "Um",
        "B": "Dois"
    }) == "discursiva"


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
