from fastapi import APIRouter, Depends

from app.elastic import elastic, INDICE
from app.security import exigir_professor


router = APIRouter(
    prefix="/analytics",
    tags=["Indicadores"]
)


@router.get("/cursos")
def distribuicao_cursos(
    usuario=Depends(exigir_professor)
):
    resultado = elastic.search(
        index=INDICE,
        size=0,
        aggs={
            "cursos": {
                "terms": {
                    "field": "curso",
                    "size": 50
                }
            }
        }
    )

    return resultado["aggregations"]["cursos"]["buckets"]


@router.get("/competencias")
def competencias_por_ano(
    usuario=Depends(exigir_professor)
):
    resultado = elastic.search(
        index=INDICE,
        size=0,
        aggs={
            "anos": {
                "terms": {
                    "field": "ano",
                    "size": 30,
                    "order": {
                        "_key": "asc"
                    }
                },
                "aggs": {
                    "competencias": {
                        "terms": {
                            "field": "competencias",
                            "size": 50
                        }
                    }
                }
            }
        }
    )

    return resultado["aggregations"]["anos"]["buckets"]


@router.get("/total")
def total_documentos(
    usuario=Depends(exigir_professor)
):
    resultado = elastic.count(index=INDICE)

    return {
        "total_questoes": resultado["count"]
    }