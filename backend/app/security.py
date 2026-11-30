from datetime import datetime, timedelta, timezone
from uuid import uuid4
import json

import redis
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.config import JWT_SECRET
from app.redis_client import redis_client

ALGORITHM = "HS256"
EXPIRACAO_HORAS = 2
bearer = HTTPBearer()


def criar_token(usuario, perfil):
    agora = datetime.now(timezone.utc)
    identificador = str(uuid4())

    payload = {
        "sub": usuario,
        "perfil": perfil,
        "jti": identificador,
        "iat": agora,
        "exp": agora + timedelta(hours=EXPIRACAO_HORAS)
    }

    try:
        redis_client.setex(
            f"sessao:{identificador}",
            EXPIRACAO_HORAS * 3600,
            json.dumps({
                "usuario": usuario,
                "perfil": perfil
            })
        )
    except redis.exceptions.RedisError:
        raise HTTPException(
            status_code=503,
            detail="Serviço de sessões indisponível"
        )

    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)


def obter_usuario(
    credenciais: HTTPAuthorizationCredentials = Depends(bearer)
):
    try:
        payload = jwt.decode(
            credenciais.credentials,
            JWT_SECRET,
            algorithms=[ALGORITHM]
        )

        usuario = payload.get("sub")
        perfil = payload.get("perfil")
        identificador = payload.get("jti")

        if not usuario or perfil not in ["estudante", "professor"] or not identificador:
            raise HTTPException(
                status_code=401,
                detail="Token inválido"
            )

        try:
            sessao = redis_client.get(f"sessao:{identificador}")
        except redis.exceptions.RedisError:
            raise HTTPException(
                status_code=503,
                detail="Serviço de sessões indisponível"
            )

        if not sessao:
            raise HTTPException(
                status_code=401,
                detail="Sessão inválida ou encerrada"
            )

        dados_sessao = json.loads(sessao)

        if (
            dados_sessao.get("usuario") != usuario
            or dados_sessao.get("perfil") != perfil
        ):
            raise HTTPException(
                status_code=401,
                detail="Sessão inválida"
            )

        return {
            "usuario": usuario,
            "perfil": perfil,
            "jti": identificador
        }

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Token inválido ou expirado"
        )


def encerrar_sessao(identificador):
    try:
        redis_client.delete(f"sessao:{identificador}")
    except redis.exceptions.RedisError:
        raise HTTPException(
            status_code=503,
            detail="Não foi possível encerrar a sessão"
        )


def exigir_professor(usuario=Depends(obter_usuario)):
    if usuario["perfil"] != "professor":
        raise HTTPException(
            status_code=403,
            detail="Acesso permitido somente a professores"
        )

    return usuario