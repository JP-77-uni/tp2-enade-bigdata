import os
import time

from elasticsearch import Elasticsearch


url = os.getenv(
    "ELASTICSEARCH_URL",
    "http://localhost:9200"
)

nome_indice = os.getenv(
    "ELASTICSEARCH_INDEX",
    "questoes-enade"
)

cliente = Elasticsearch(url)

mapping = {
    "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 0,
        "analysis": {
            "filter": {
                "stemmer_pt": {
                    "type": "stemmer",
                    "language": "brazilian"
                },
                "synonyms_pt": {
                    "type": "synonym",
                    "synonyms": [
                        "ética, moral",
                        "meio ambiente, ambiente",
                        "sustentabilidade, desenvolvimento sustentável"
                    ]
                }
            },
            "analyzer": {
                "portuguese_enade": {
                    "tokenizer": "standard",
                    "filter": [
                        "lowercase",
                        "asciifolding",
                        "stemmer_pt",
                        "synonyms_pt"
                    ]
                }
            }
        }
    },
    "mappings": {
        "properties": {
            "id": {"type": "keyword"},
            "enunciado": {
                "type": "text",
                "analyzer": "portuguese_enade"
            },
            "texto_base": {
                "type": "text",
                "analyzer": "portuguese_enade"
            },
            "texto_completo": {
                "type": "text",
                "analyzer": "portuguese_enade"
            },
            "area": {"type": "keyword"},
            "curso": {"type": "keyword"},
            "ano": {"type": "integer"},
            "tipo_prova": {"type": "keyword"},
            "tipo_questao": {"type": "keyword"},
            "anulada": {"type": "boolean"},
            "gabarito": {"type": "keyword"},
            "competencias": {"type": "keyword"},
            "objetos_conhecimento": {"type": "keyword"},
            "alternativas": {"type": "object"},
            "formulas_latex": {"type": "text"},
            "diagramas_mermaid": {"type": "text"},
            "tabelas_markdown": {"type": "text"},
            "pdf_origem": {"type": "keyword"},
            "pagina_origem": {"type": "integer"}
        }
    }
}


for tentativa in range(20):
    try:
        if not cliente.indices.exists(index=nome_indice):
            cliente.indices.create(
                index=nome_indice,
                **mapping
            )

        print(f"Índice disponível: {nome_indice}")
        break

    except Exception as erro:
        print(f"Tentativa {tentativa + 1}: {erro}")
        time.sleep(3)
else:
    raise RuntimeError("Não foi possível inicializar o índice")