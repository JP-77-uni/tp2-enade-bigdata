import pytest

from fastapi import HTTPException

from app.security import exigir_professor


def test_professor_autorizado():
    usuario = {
        "usuario": "professor",
        "perfil": "professor"
    }

    resultado = exigir_professor(usuario)

    assert resultado == usuario


def test_estudante_bloqueado():
    usuario = {
        "usuario": "estudante",
        "perfil": "estudante"
    }

    with pytest.raises(HTTPException) as erro:
        exigir_professor(usuario)

    assert erro.value.status_code == 403


def test_perfil_invalido_bloqueado():
    usuario = {
        "usuario": "visitante",
        "perfil": "visitante"
    }

    with pytest.raises(HTTPException) as erro:
        exigir_professor(usuario)

    assert erro.value.status_code == 403