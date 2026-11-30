import os
import sys
import time

from confluent_kafka import KafkaException
from confluent_kafka.admin import AdminClient, NewTopic


BOOTSTRAP_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "kafka:9092"
)

KERBEROS_PRINCIPAL = os.getenv(
    "KERBEROS_KAFKA_INIT_PRINCIPAL",
    "kafka-init/kafka-init@ENADE.LOCAL"
)

KAFKA_CONFIG = {
    "bootstrap.servers": BOOTSTRAP_SERVERS,
    "security.protocol": "SASL_PLAINTEXT",
    "sasl.mechanism": "GSSAPI",
    "sasl.kerberos.service.name": "kafka",
    "sasl.kerberos.principal": KERBEROS_PRINCIPAL,
    "sasl.kerberos.keytab": "/etc/security/keytabs/kafka-init.keytab"
}

TOPICS = [
    NewTopic(
        "questoes-enade",
        num_partitions=3,
        replication_factor=1
    ),
    NewTopic(
        "questoes-enade-dlq",
        num_partitions=1,
        replication_factor=1
    )
]


def criar_topicos():
    admin = AdminClient(KAFKA_CONFIG)

    for tentativa in range(30):
        try:
            existentes = set(
                admin.list_topics(timeout=10).topics.keys()
            )
            break
        except KafkaException as erro:
            print(
                f"Kafka ainda indisponível ({tentativa + 1}/30): {erro}"
            )
            time.sleep(5)
    else:
        raise RuntimeError(
            "Não foi possível conectar ao Kafka."
        )

    novos = [
        topico
        for topico in TOPICS
        if topico.topic not in existentes
    ]

    if not novos:
        print("Todos os tópicos já existem.")
        return

    resultados = admin.create_topics(
        novos,
        request_timeout=30
    )

    falhas = []

    for nome, futuro in resultados.items():
        try:
            futuro.result()
            print(f"Tópico criado: {nome}")
        except Exception as erro:
            if "Topic already exists" in str(erro):
                print(f"Tópico já existente: {nome}")
            else:
                falhas.append(f"{nome}: {erro}")

    if falhas:
        raise RuntimeError(
            "Falha ao criar tópicos: " + "; ".join(falhas)
        )


if __name__ == "__main__":
    try:
        criar_topicos()
    except Exception as erro:
        print(f"Erro na inicialização dos tópicos: {erro}")
        sys.exit(1)