from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.config import JWT_SECRET


ALGORITHM = "HS256"
EXPIRACAO_HORAS = 2

bearer = HTTPBearer()


def criar_token(usuario, perfil):
    agora = datetime.now(timezone.utc)

    payload = {
        "sub": usuario,
        "perfil": perfil,
        "iat": agora,
        "exp": agora + timedelta(hours=EXPIRACAO_HORAS)
    }

    return jwt.encode(
        payload,
        JWT_SECRET,
        algorithm=ALGORITHM
    )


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

        if not usuario or perfil not in [
            "estudante",
            "professor"
        ]:
            raise HTTPException(
                status_code=401,
                detail="Token inválido"
            )

        return {
            "usuario": usuario,
            "perfil": perfil
        }

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Token inválido ou expirado"
        )


def exigir_professor(
    usuario=Depends(obter_usuario)
):
    if usuario["perfil"] != "professor":
        raise HTTPException(
            status_code=403,
            detail="Acesso permitido somente a professores"
        )

    return usuario