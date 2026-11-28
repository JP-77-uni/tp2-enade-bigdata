from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel

from app.security import exigir_professor
from app.services.export import (
    buscar_questoes,
    exportar_json,
    exportar_pdf
)


router = APIRouter(
    prefix="/exportacao",
    tags=["Exportação"]
)


class ExportacaoRequest(BaseModel):
    questoes: list[str]
    formato: str


@router.post("")
def exportar(
    dados: ExportacaoRequest,
    usuario=Depends(exigir_professor)
):
    if not dados.questoes:
        raise HTTPException(
            status_code=400,
            detail="Selecione ao menos uma questão"
        )

    if len(dados.questoes) > 100:
        raise HTTPException(
            status_code=400,
            detail="Limite de 100 questões por exportação"
        )

    questoes = buscar_questoes(dados.questoes)

    if not questoes:
        raise HTTPException(
            status_code=404,
            detail="Nenhuma questão encontrada"
        )

    if dados.formato == "json":
        conteudo = exportar_json(questoes)

        return Response(
            content=conteudo,
            media_type="application/json",
            headers={
                "Content-Disposition": "attachment; filename=simulado.json"
            }
        )

    if dados.formato == "pdf":
        conteudo = exportar_pdf(questoes)

        return Response(
            content=conteudo,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "attachment; filename=simulado.pdf"
            }
        )

    raise HTTPException(
        status_code=400,
        detail="Formato deve ser pdf ou json"
    )