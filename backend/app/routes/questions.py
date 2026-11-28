
import os
import uuid

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile
)

from app.elastic import elastic, INDICE
from app.security import (
    obter_usuario,
    exigir_professor
)
from app.services.extractor import extrair_documentos
from app.services.producer import (
    finalizar_publicacao,
    publicar_questao
)
from app.services.search import pesquisar


router = APIRouter(tags=["Questões"])


@router.post("/ingestao/pdf")
async def enviar_pdf(
    arquivo: UploadFile = File(...),
    area: str = Form(...),
    curso: str = Form(...),
    ano: int = Form(...),
    tipo_prova: str = Form(...),
    usuario=Depends(exigir_professor)
):
    if not arquivo.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Somente arquivos PDF são permitidos"
        )

    if tipo_prova not in ["FG", "CE"]:
        raise HTTPException(
            status_code=400,
            detail="Tipo de prova inválido"
        )

    os.makedirs("/app/data/pdfs", exist_ok=True)

    nome = f"{uuid.uuid4()}_{os.path.basename(arquivo.filename)}"
    caminho = f"/app/data/pdfs/{nome}"

    conteudo = await arquivo.read()

    if not conteudo.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Arquivo PDF inválido"
        )

    with open(caminho, "wb") as destino:
        destino.write(conteudo)

    metadados = {
        "area": area,
        "curso": curso,
        "ano": ano,
        "tipo_prova": tipo_prova
    }

    try:
        documentos = extrair_documentos(
            caminho,
            metadados
        )

        for documento in documentos:
            documento["pdf_origem"] = nome
            publicar_questao(documento)

        finalizar_publicacao()

        return {
            "arquivo": nome,
            "questoes_extraidas": len(documentos),
            "publicadas": True
        }

    except Exception as erro:
        raise HTTPException(
            status_code=500,
            detail=f"Falha na ingestão: {erro}"
        )


@router.get("/questoes")
def listar_questoes(
    termo: str = "",
    area: str | None = None,
    curso: str | None = None,
    ano: int | None = None,
    tipo_questao: str | None = None,
    competencia: str | None = None,
    pagina: int = 1,
    tamanho: int = 10,
    usuario=Depends(obter_usuario)
):
    if pagina < 1 or tamanho < 1 or tamanho > 100:
        raise HTTPException(
            status_code=400,
            detail="Parâmetros de paginação inválidos"
        )

    return pesquisar(
        termo=termo,
        area=area,
        curso=curso,
        ano=ano,
        tipo_questao=tipo_questao,
        competencia=competencia,
        pagina=pagina,
        tamanho=tamanho,
        perfil=usuario["perfil"]
    )


@router.get("/questoes/{identificador}")
def obter_questao(
    identificador: str,
    usuario=Depends(obter_usuario)
):
    try:
        resultado = elastic.get(
            index=INDICE,
            id=identificador
        )

        questao = resultado["_source"].copy()

        if usuario["perfil"] != "professor":
            questao.pop("gabarito", None)

        return questao

    except Exception:
        raise HTTPException(
            status_code=404,
            detail="Questão não encontrada"
        )


@router.get("/questoes/{identificador}/gabarito")
def obter_gabarito(
    identificador: str,
    usuario=Depends(exigir_professor)
):
    try:
        resultado = elastic.get(
            index=INDICE,
            id=identificador
        )

        return {
            "id": identificador,
            "gabarito": resultado["_source"].get("gabarito")
        }

    except Exception:
        raise HTTPException(
            status_code=404,
            detail="Questão não encontrada"
        )