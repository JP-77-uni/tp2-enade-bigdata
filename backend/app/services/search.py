import hashlib
import json
import time

from prometheus_client import Counter, Histogram

from app.elastic import elastic, INDICE
from app.redis_client import obter_cache, salvar_cache


CACHE_HITS = Counter(
    "enade_cache_hits_total",
    "Consultas atendidas pelo Redis"
)

CACHE_MISSES = Counter(
    "enade_cache_misses_total",
    "Consultas que precisaram do Elasticsearch"
)

SEARCH_LATENCY = Histogram(
    "enade_search_latency_seconds",
    "Tempo de execução das pesquisas"
)


def construir_consulta(
    termo="",
    area=None,
    curso=None,
    ano=None,
    tipo_questao=None,
    competencia=None,
    pagina=1,
    tamanho=10
):
    filtros = []

    for campo, valor in [
        ("area", area),
        ("curso", curso),
        ("ano", ano),
        ("tipo_questao", tipo_questao),
        ("competencias", competencia)
    ]:
        if valor is not None and valor != "":
            filtros.append({
                "term": {
                    campo: valor
                }
            })

    consulta = {
        "bool": {
            "filter": filtros,
            "must": [
                {
                    "multi_match": {
                        "query": termo,
                        "fields": [
                            "texto_base^2",
                            "enunciado^3",
                            "texto_completo",
                            "alternativas.*"
                        ]
                    }
                }
            ] if termo else [
                {
                    "match_all": {}
                }
            ]
        }
    }

    return {
        "from": (pagina - 1) * tamanho,
        "size": tamanho,
        "query": consulta,
        "highlight": {
            "pre_tags": ["<mark>"],
            "post_tags": ["</mark>"],
            "fields": {
                "enunciado": {},
                "texto_completo": {},
                "texto_base": {}
            }
        }
    }


def pesquisar(
    termo="",
    area=None,
    curso=None,
    ano=None,
    tipo_questao=None,
    competencia=None,
    pagina=1,
    tamanho=10,
    perfil="estudante"
):
    parametros = {
        "termo": termo,
        "area": area or None,
        "curso": curso or None,
        "ano": ano,
        "tipo_questao": tipo_questao or None,
        "competencia": competencia or None,
        "pagina": pagina,
        "tamanho": tamanho
    }

    chave = "busca:" + hashlib.sha256(
        json.dumps(
            {
                "parametros": parametros,
                "perfil": perfil
            },
            sort_keys=True,
            ensure_ascii=False
        ).encode("utf-8")
    ).hexdigest()

    inicio = time.perf_counter()

    try:
        resposta = obter_cache(chave)

        if resposta is None:
            CACHE_MISSES.inc()

            consulta = construir_consulta(
                **parametros
            )

            resultado = elastic.search(
                index=INDICE,
                **consulta
            )

            questoes = []

            for item in resultado["hits"]["hits"]:
                questao = item["_source"].copy()

                questao["id"] = item["_id"]

                questao["destaques"] = item.get(
                    "highlight",
                    {}
                )

                questoes.append(questao)

            resposta = {
                "total": resultado["hits"]["total"]["value"],
                "pagina": pagina,
                "tamanho": tamanho,
                "questoes": questoes
            }

            salvar_cache(
                chave,
                resposta
            )

            origem = "elasticsearch"

        else:
            CACHE_HITS.inc()
            origem = "redis"

        questoes_visiveis = []

        for questao in resposta["questoes"]:
            copia = questao.copy()

            if perfil != "professor":
                copia.pop("gabarito", None)

            questoes_visiveis.append(copia)

        return {
            **resposta,
            "questoes": questoes_visiveis,
            "origem": origem
        }

    finally:
        SEARCH_LATENCY.observe(
            time.perf_counter() - inicio
        )