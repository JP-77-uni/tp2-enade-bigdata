import json

from confluent_kafka import Producer

from app.config import (
    KAFKA_BOOTSTRAP_SERVERS,
    KAFKA_QUESTION_TOPIC
)


producer = Producer({
    "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
    "enable.idempotence": True,
    "acks": "all",
    "retries": 10,
    "max.in.flight.requests.per.connection": 5
})


def publicar_questao(questao):
    identificador = questao["id"]

    producer.produce(
        KAFKA_QUESTION_TOPIC,
        key=identificador.encode(),
        value=json.dumps(
            questao,
            ensure_ascii=False
        ).encode(),
        on_delivery=lambda erro, mensagem: (
            print(f"Falha na publicação: {erro}")
            if erro else None
        )
    )

    producer.poll(0)


def finalizar_publicacao():
    producer.flush(30)