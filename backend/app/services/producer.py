import json
import os
import time

from confluent_kafka import Producer

from app.config import (
    KAFKA_BOOTSTRAP_SERVERS,
    KAFKA_QUESTION_TOPIC
)

erros_publicacao = []

producer = Producer({
    "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
    "security.protocol": "SASL_PLAINTEXT",
    "sasl.mechanism": "GSSAPI",
    "sasl.kerberos.service.name": "kafka",
    "sasl.kerberos.principal": os.getenv(
        "KERBEROS_BACKEND_PRINCIPAL",
        "backend/backend@ENADE.LOCAL"
    ),
    "sasl.kerberos.keytab": "/etc/security/keytabs/backend.keytab",
    "enable.idempotence": True,
    "acks": "all",
    "retries": 10,
    "max.in.flight.requests.per.connection": 5
})


def confirmar_entrega(erro, mensagem):
    if erro:
        erros_publicacao.append(str(erro))


def publicar_questao(questao):
    identificador = questao["id"]

    valor = json.dumps(
        questao,
        ensure_ascii=False
    ).encode("utf-8")

    inicio = time.monotonic()

    while True:
        try:
            producer.produce(
                KAFKA_QUESTION_TOPIC,
                key=identificador.encode("utf-8"),
                value=valor,
                on_delivery=confirmar_entrega
            )

            producer.poll(0)
            return

        except BufferError:
            producer.poll(0.5)

            if time.monotonic() - inicio > 30:
                raise TimeoutError(
                    "Tempo excedido ao publicar mensagem no Kafka"
                )


def finalizar_publicacao():
    pendentes = producer.flush(30)

    if pendentes:
        raise TimeoutError(
            f"{pendentes} mensagens não foram confirmadas pelo Kafka"
        )

    if erros_publicacao:
        erros = "; ".join(erros_publicacao)
        erros_publicacao.clear()

        raise RuntimeError(
            f"Falha na publicação Kafka: {erros}"
        )