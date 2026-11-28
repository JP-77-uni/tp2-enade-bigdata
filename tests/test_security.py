from unittest.mock import patch

from fastapi import HTTPException

from app.security import exigir_professor


def test_professor_autorizado():
    usuario = {
        "usuario": "professor",
        "perfil": "professor"
    }

    assert exigir_professor(usuario) == usuario


def test_estudante_bloqueado():
    usuario = {
        "usuario": "estudante",
        "perfil": "estudante"
    }

    try:
        exigir_professor(usuario)
        assert False
    except HTTPException as erro:
        assert erro.status_code == 403