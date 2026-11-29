import json
import logging
import os
import time

import redis
from confluent_kafka import Consumer, Producer, KafkaError, TopicPartition
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import ConnectionError as ElasticsearchConnectionError

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger(__name__)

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

REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://redis:6379/0"
)

consumer = Consumer({
    "bootstrap.servers": KAFKA_SERVERS,
    "group.id": os.getenv(
        "KAFKA_GROUP_ID",
        "elasticsearch-indexer"
    ),
    "auto.offset.reset": "earliest",
    "enable.auto.commit": False,
    "enable.auto.offset.store": False,
    "max.poll.interval.ms": 3600000,
})

producer = Producer({
    "bootstrap.servers": KAFKA_SERVERS,
    "enable.idempotence": True,
    "acks": "all"
})

elastic = Elasticsearch(
    ES_URL,
    request_timeout=30,
    max_retries=3,
    retry_on_timeout=True
)

redis_client = redis.Redis.from_url(
    REDIS_URL,
    decode_responses=True,
    socket_connect_timeout=5,
    socket_timeout=5
)


def criar_indice():
    if elastic.indices.exists(index=INDEX):
        logger.info("Índice %s já existe.", INDEX)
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
                "id": {
                    "type": "keyword"
                },
                "texto_base": {
                    "type": "text",
                    "analyzer": "enade_pt"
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
                "gabarito": {
                    "type": "keyword"
                },
                "tipo_questao": {
                    "type": "keyword"
                },
                "anulada": {
                    "type": "boolean"
                },
                "area": {
                    "type": "keyword"
                },
                "curso": {
                    "type": "keyword"
                },
                "ano": {
                    "type": "integer"
                },
                "tipo_prova": {
                    "type": "keyword"
                },
                "objetos_conhecimento": {
                    "type": "keyword"
                },
                "competencias": {
                    "type": "keyword"
                },
                "formulas_latex": {
                    "type": "text"
                },
                "diagramas_mermaid": {
                    "type": "text"
                },
                "tabelas_markdown": {
                    "type": "text"
                },
                "pdf_origem": {
                    "type": "keyword"
                },
                "pagina_origem": {
                    "type": "integer"
                }
            }
        }
    )

    logger.info("Índice %s criado.", INDEX)


def invalidar_cache():
    try:
        chaves = list(
            redis_client.scan_iter(
                match="busca:*",
                count=100
            )
        )

        if chaves:
            redis_client.delete(*chaves)
            logger.info(
                "Cache invalidado: %s chave(s) removida(s).",
                len(chaves)
            )

    except redis.RedisError as erro:
        logger.exception(
            "Não foi possível invalidar o cache: %s",
            erro
        )


def enviar_dlq(mensagem, erro):
    registro = {
        "mensagem_original": mensagem,
        "erro": str(erro),
        "timestamp": time.time()
    }

    entregue = []

    def confirmar(err, msg):
        if err is not None:
            entregue.append(str(err))
        else:
            entregue.append(None)

    producer.produce(
        topic=DLQ,
        key=str(time.time()).encode("utf-8"),
        value=json.dumps(
            registro,
            ensure_ascii=False
        ).encode("utf-8"),
        callback=confirmar
    )

    restante = producer.flush(30)

    if restante > 0:
        raise RuntimeError(
            "Tempo esgotado ao publicar mensagem na DLQ."
        )

    if not entregue or entregue[0] is not None:
        detalhe = entregue[0] if entregue else "Sem confirmação de entrega."
        raise RuntimeError(
            f"Falha ao publicar mensagem na DLQ: {detalhe}"
        )


def validar_mensagem(mensagem):
    try:
        dados = json.loads(
            mensagem.value().decode("utf-8")
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as erro:
        raise ValueError(
            f"Mensagem não contém JSON válido: {erro}"
        ) from erro

    if not isinstance(dados, dict):
        raise ValueError(
            "O documento precisa ser um objeto JSON."
        )

    identificador = dados.get("id")

    if not identificador:
        raise ValueError(
            "Documento sem identificador."
        )

    return dados


def processar_documento(dados):
    identificador = str(dados["id"])

    elastic.index(
        index=INDEX,
        id=identificador,
        document=dados
    )

    invalidar_cache()

    return identificador


def confirmar_offset(mensagem):
    consumer.commit(
        message=mensagem,
        asynchronous=False
    )


def aguardar_elasticsearch():
    while True:
        try:
            if elastic.ping():
                logger.info(
                    "Conexão com Elasticsearch estabelecida."
                )
                return
        except Exception as erro:
            logger.warning(
                "Elasticsearch indisponível: %s",
                erro
            )

        time.sleep(5)


def iniciar():
    aguardar_elasticsearch()

    while True:
        try:
            criar_indice()
            break
        except Exception as erro:
            logger.exception(
                "Não foi possível criar/verificar o índice: %s",
                erro
            )
            time.sleep(5)

    while True:
        try:
            redis_client.ping()
            logger.info("Conexão com Redis estabelecida.")
            break
        except redis.RedisError as erro:
            logger.warning(
                "Redis indisponível: %s",
                erro
            )
            time.sleep(5)

    consumer.subscribe([TOPIC])

    logger.info(
        "Consumidor Kafka iniciado. Tópico: %s",
        TOPIC
    )

    try:
        while True:
            mensagem = consumer.poll(1.0)

            if mensagem is None:
                continue

            if mensagem.error():
                if mensagem.error().code() == KafkaError._PARTITION_EOF:
                    continue

                logger.error(
                    "Erro recebido do Kafka: %s",
                    mensagem.error()
                )
                continue

            try:
                dados = validar_mensagem(mensagem)

            except ValueError as erro:
                logger.error(
                    "Mensagem inválida: %s",
                    erro
                )

                try:
                    enviar_dlq(
                        mensagem.value().decode(
                            "utf-8",
                            errors="replace"
                        ),
                        erro
                    )

                    confirmar_offset(mensagem)

                    logger.info(
                        "Mensagem inválida encaminhada para DLQ."
                    )

                except Exception as erro_dlq:
                    logger.exception(
                        "Falha ao encaminhar mensagem para DLQ: %s",
                        erro_dlq
                    )

                continue

            identificador = str(dados["id"])
            particao = mensagem.partition()
            topico = mensagem.topic()

            particoes_pausadas = consumer.assignment()
            consumer.pause(particoes_pausadas)

            intervalo = 2

            try:
                while True:
                    try:
                        processar_documento(dados)
                        confirmar_offset(mensagem)

                        logger.info(
                            "Documento %s indexado e confirmado.",
                            identificador
                        )
                        break

                    except Exception as erro:
                        logger.exception(
                            "Falha ao indexar documento %s: %s",
                            identificador,
                            erro
                        )

                        consumer.poll(0)

                        time.sleep(intervalo)
                        intervalo = min(
                            intervalo * 2,
                            60
                        )

            finally:
                consumer.resume(particoes_pausadas)

    except KeyboardInterrupt:
        logger.info("Encerramento solicitado.")

    finally:
        consumer.close()
        elastic.close()
        redis_client.close()


if __name__ == "__main__":
    iniciar()