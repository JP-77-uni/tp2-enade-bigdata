import json
import logging
import os
import time

import redis
from confluent_kafka import Consumer, Producer, KafkaError
from elastic_auth import criar_cliente_elasticsearch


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
    "http://elasticsearch-gateway:8080"
)

REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://redis:6379/0"
)

KERBEROS_PRINCIPAL = os.getenv(
    "KERBEROS_WORKER_PRINCIPAL",
    "worker/worker@ENADE.LOCAL"
)

KAFKA_SECURITY_CONFIG = {
    "security.protocol": "SASL_PLAINTEXT",
    "sasl.mechanism": "GSSAPI",
    "sasl.kerberos.service.name": "kafka",
    "sasl.kerberos.principal": KERBEROS_PRINCIPAL,
    "sasl.kerberos.keytab": "/etc/security/keytabs/worker.keytab"
}

MAX_TENTATIVAS = 5
INTERVALO_INICIAL = 2
INTERVALO_MAXIMO = 60

consumer = Consumer({
    "bootstrap.servers": KAFKA_SERVERS,
    **KAFKA_SECURITY_CONFIG,
    "group.id": os.getenv(
        "KAFKA_GROUP_ID",
        "elasticsearch-indexer"
    ),
    "auto.offset.reset": "earliest",
    "enable.auto.commit": False,
    "enable.auto.offset.store": False,
    "max.poll.interval.ms": 3600000
})

producer = Producer({
    "bootstrap.servers": KAFKA_SERVERS,
    **KAFKA_SECURITY_CONFIG,
    "enable.idempotence": True,
    "acks": "all",
    "retries": 10
})

elastic = criar_cliente_elasticsearch(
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
        "mensagem_original": mensagem.value().decode(
            "utf-8",
            errors="replace"
        ),
        "topico_origem": mensagem.topic(),
        "particao_origem": mensagem.partition(),
        "offset_origem": mensagem.offset(),
        "erro": str(erro),
        "timestamp": time.time()
    }

    entregue = []

    def confirmar(err, msg):
        entregue.append(
            str(err) if err is not None else None
        )

    chave = (
        f"{mensagem.topic()}-"
        f"{mensagem.partition()}-"
        f"{mensagem.offset()}"
    )

    producer.produce(
        topic=DLQ,
        key=chave.encode("utf-8"),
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
        detalhe = (
            entregue[0]
            if entregue
            else "Sem confirmação de entrega."
        )

        raise RuntimeError(
            f"Falha ao publicar mensagem na DLQ: {detalhe}"
        )

    logger.info(
        "Mensagem publicada na DLQ. Tópico: %s, partição: %s, offset: %s.",
        mensagem.topic(),
        mensagem.partition(),
        mensagem.offset()
    )


def validar_mensagem(mensagem):
    try:
        dados = json.loads(
            mensagem.value().decode("utf-8-sig")
        )

    except (UnicodeDecodeError, json.JSONDecodeError) as erro:
        raise ValueError(
            f"Mensagem não contém JSON válido: {erro}"
        ) from erro

    if not isinstance(dados, dict):
        raise ValueError(
            "O documento precisa ser um objeto JSON."
        )

    if not dados.get("id"):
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
    resultado = consumer.commit(
        message=mensagem,
        asynchronous=False
    )

    if resultado is None:
        raise RuntimeError(
            "Kafka não retornou confirmação do commit."
        )

    for particao in resultado:
        if particao.error is not None:
            raise RuntimeError(
                f"Falha ao confirmar offset: {particao.error}"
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


def aguardar_redis():
    while True:
        try:
            redis_client.ping()

            logger.info(
                "Conexão com Redis estabelecida."
            )

            return

        except redis.RedisError as erro:
            logger.warning(
                "Redis indisponível: %s",
                erro
            )

            time.sleep(5)


def processar_mensagem_invalida(mensagem, erro):
    enviar_dlq(mensagem, erro)
    confirmar_offset(mensagem)

    logger.warning(
        "Mensagem inválida encaminhada à DLQ e offset confirmado."
    )


def processar_com_retentativas(mensagem, dados):
    identificador = str(dados["id"])
    intervalo = INTERVALO_INICIAL
    ultimo_erro = None
    processado = False

    for tentativa in range(1, MAX_TENTATIVAS + 1):
        try:
            processar_documento(dados)

            processado = True

            break

        except Exception as erro:
            ultimo_erro = erro

            logger.exception(
                "Falha na tentativa %s/%s ao indexar documento %s: %s",
                tentativa,
                MAX_TENTATIVAS,
                identificador,
                erro
            )

            if tentativa < MAX_TENTATIVAS:
                consumer.poll(0)
                time.sleep(intervalo)

                intervalo = min(
                    intervalo * 2,
                    INTERVALO_MAXIMO
                )

    if processado:
        confirmar_offset(mensagem)

        logger.info(
            "Documento %s indexado e confirmado.",
            identificador
        )

        return

    logger.error(
        "Limite de tentativas atingido para o documento %s.",
        identificador
    )

    enviar_dlq(mensagem, ultimo_erro)
    confirmar_offset(mensagem)

    logger.warning(
        "Documento %s encaminhado à DLQ e offset confirmado.",
        identificador
    )


def iniciar():
    aguardar_elasticsearch()
    aguardar_redis()

    consumer.subscribe([TOPIC])

    logger.info(
        "Consumidor iniciado. Tópico: %s. DLQ: %s.",
        TOPIC,
        DLQ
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
                    "Mensagem inválida recebida: %s",
                    erro
                )

                try:
                    processar_mensagem_invalida(
                        mensagem,
                        erro
                    )

                except Exception:
                    logger.exception(
                        "Falha ao encaminhar mensagem inválida à DLQ. "
                        "O worker será encerrado para evitar perda da mensagem."
                    )

                    raise

                continue

            particoes_pausadas = consumer.assignment()

            if particoes_pausadas:
                consumer.pause(particoes_pausadas)

            try:
                processar_com_retentativas(
                    mensagem,
                    dados
                )

            except Exception:
                logger.exception(
                    "Falha definitiva no processamento. "
                    "O offset não será confirmado e o worker será reiniciado."
                )

                raise

            finally:
                if particoes_pausadas:
                    consumer.resume(particoes_pausadas)

    except KeyboardInterrupt:
        logger.info(
            "Encerramento solicitado."
        )

    finally:
        consumer.close()
        elastic.close()
        redis_client.close()


if __name__ == "__main__":
    iniciar()
