import os
import time

from confluent_kafka.admin import (
    AdminClient,
    NewTopic
)


servidores = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9092"
)

admin = AdminClient({
    "bootstrap.servers": servidores
})

topicos = [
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

for tentativa in range(20):
    try:
        resultados = admin.create_topics(topicos)

        for nome, futuro in resultados.items():
            try:
                futuro.result()
                print(f"Tópico criado: {nome}")
            except Exception as erro:
                print(f"{nome}: {erro}")

        break

    except Exception as erro:
        print(f"Tentativa {tentativa + 1}: {erro}")
        time.sleep(3)