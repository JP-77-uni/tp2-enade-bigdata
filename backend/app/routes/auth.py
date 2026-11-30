from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.ldap_auth import autenticar_ldap
from app.security import criar_token, encerrar_sessao, obter_usuario

router = APIRouter(prefix="/auth", tags=["Autenticação"])


class LoginRequest(BaseModel):
    usuario: str
    senha: str


@router.post("/login")
def login(dados: LoginRequest):
    if not dados.usuario or not dados.senha:
        raise HTTPException(
            status_code=400,
            detail="Usuário e senha são obrigatórios"
        )

    perfil = autenticar_ldap(dados.usuario, dados.senha)

    if not perfil:
        raise HTTPException(
            status_code=401,
            detail="Credenciais inválidas"
        )

    token = criar_token(dados.usuario, perfil)

    return {
        "access_token": token,
        "token_type": "bearer",
        "usuario": dados.usuario,
        "perfil": perfil
    }


@router.post("/logout")
def logout(usuario=Depends(obter_usuario)):
    encerrar_sessao(usuario["jti"])

    return {
        "mensagem": "Sessão encerrada com sucesso"
    }