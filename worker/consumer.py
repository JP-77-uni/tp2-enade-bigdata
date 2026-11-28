
import json
import os
import time

from confluent_kafka import Consumer, Producer
from elasticsearch import Elasticsearch


KAFKA_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "kafka:9092"
)

TOPIC = os.getenv(
    "KAFKA_QUESTION_TOPIC",
    "questoes-enade"
)

DLQ = os.getenv(
    "KAFKA_DLQ_TOPIC",
    "questoes-enade-dlq"
)

INDEX = os.getenv(
    "ELASTICSEARCH_INDEX",
    "questoes-enade"
)

ES_URL = os.getenv(
    "ELASTICSEARCH_URL",
    "http://elasticsearch:9200"
)

consumer = Consumer({
    "bootstrap.servers": KAFKA_SERVERS,
    "group.id": os.getenv(
        "KAFKA_GROUP_ID",
        "elasticsearch-indexer"
    ),
    "auto.offset.reset": "earliest",
    "enable.auto.commit": False,
    "max.poll.interval.ms": 300000
})

producer = Producer({
    "bootstrap.servers": KAFKA_SERVERS,
    "enable.idempotence": True,
    "acks": "all"
})

elastic = Elasticsearch(ES_URL)


def criar_indice():
    if elastic.indices.exists(index=INDEX):
        return

    elastic.indices.create(
        index=INDEX,
        settings={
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
                    "enade_pt": {
                        "type": "custom",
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
        mappings={
            "properties": {
                "id": {"type": "keyword"},
                "texto_base": {
                    "type": "text",
                    "analyzer": "brazilian"
                },
                "enunciado": {
                    "type": "text",
                    "analyzer": "enade_pt"
                },
                "texto_completo": {
                    "type": "text",
                    "analyzer": "enade_pt"
                },
                "alternativas": {
                    "type": "object",
                    "enabled": True
                },
                "gabarito": {"type": "keyword"},
                "tipo_questao": {"type": "keyword"},
                "anulada": {"type": "boolean"},
                "area": {"type": "keyword"},
                "curso": {"type": "keyword"},
                "ano": {"type": "integer"},
                "tipo_prova": {"type": "keyword"},
                "objetos_conhecimento": {"type": "keyword"},
                "competencias": {"type": "keyword"},
                "formulas_latex": {"type": "text"},
                "diagramas_mermaid": {"type": "text"},
                "tabelas_markdown": {"type": "text"},
                "pdf_origem": {"type": "keyword"},
                "pagina_origem": {"type": "integer"}
            }
        }
    )


def enviar_dlq(mensagem, erro):
    registro = {
        "mensagem_original": mensagem,
        "erro": str(erro),
        "timestamp": time.time()
    }

    producer.produce(
        DLQ,
        key=str(time.time()).encode(),
        value=json.dumps(
            registro,
            ensure_ascii=False
        ).encode()
    )

    producer.flush(30)


def processar(mensagem):
    dados = json.loads(mensagem.value().decode("utf-8"))

    if not isinstance(dados, dict):
        raise ValueError("Documento deve ser um objeto JSON")

    identificador = dados.get("id")

    if not identificador:
        raise ValueError("Documento sem identificador")

    elastic.index(
        index=INDEX,
        id=identificador,
        document=dados
    )


def iniciar():
    while True:
        try:
            criar_indice()
            break
        except Exception as erro:
            print(f"Elasticsearch indisponível: {erro}")
            time.sleep(5)

    consumer.subscribe([TOPIC])

    print("Consumidor Kafka iniciado.")

    try:
        while True:
            mensagem = consumer.poll(1.0)

            if mensagem is None:
                continue

            if mensagem.error():
                print(f"Erro Kafka: {mensagem.error()}")
                continue

            try:
                processar(mensagem)
                consumer.commit(
                    message=mensagem,
                    asynchronous=False
                )

                print(
                    f"Documento indexado: "
                    f"{mensagem.key().decode() if mensagem.key() else 'sem chave'}"
                )

            except Exception as erro:
                print(f"Falha no processamento: {erro}")

                try:
                    enviar_dlq(
                        mensagem.value().decode(
                            "utf-8",
                            errors="replace"
                        ),
                        erro
                    )

                    consumer.commit(
                        message=mensagem,
                        asynchronous=False
                    )

                except Exception as erro_dlq:
                    print(f"Falha na DLQ: {erro_dlq}")

    finally:
        consumer.close()


if __name__ == "__main__":
    iniciar()