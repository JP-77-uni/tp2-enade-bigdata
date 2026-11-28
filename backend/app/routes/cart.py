from fastapi import APIRouter, Depends

from pydantic import BaseModel

from app.security import obter_usuario
from app.redis_client import (
    adicionar_ao_carrinho,
    listar_carrinho,
    remover_do_carrinho,
    limpar_carrinho
)


router = APIRouter(
    prefix="/carrinho",
    tags=["Carrinho"]
)


class QuestaoCarrinho(BaseModel):
    questao_id: str


@router.get("")
def consultar(usuario=Depends(obter_usuario)):
    return {
        "questoes": listar_carrinho(usuario["usuario"])
    }


@router.post("")
def adicionar(
    dados: QuestaoCarrinho,
    usuario=Depends(obter_usuario)
):
    return {
        "questoes": adicionar_ao_carrinho(
            usuario["usuario"],
            dados.questao_id
        )
    }


@router.delete("/{questao_id}")
def remover(
    questao_id: str,
    usuario=Depends(obter_usuario)
):
    return {
        "questoes": remover_do_carrinho(
            usuario["usuario"],
            questao_id
        )
    }


@router.delete("")
def limpar(usuario=Depends(obter_usuario)):
    limpar_carrinho(usuario["usuario"])

    return {
        "mensagem": "Carrinho limpo"
    }