import os
import sys
import time

from elasticsearch import Elasticsearch


ES_URL = os.getenv(
    "ELASTICSEARCH_URL",
    "http://elasticsearch:9200"
)


def verificar_elasticsearch():
    elastic = Elasticsearch(
        ES_URL,
        request_timeout=10
    )

    for tentativa in range(30):
        try:
            if elastic.ping():
                print("Elasticsearch está disponível.")
                elastic.close()
                return
        except Exception as erro:
            print(
                f"Elasticsearch indisponível ({tentativa + 1}/30): {erro}"
            )

        time.sleep(5)

    elastic.close()

    raise RuntimeError(
        "Não foi possível conectar ao Elasticsearch."
    )


if __name__ == "__main__":
    try:
        verificar_elasticsearch()
    except Exception as erro:
        print(f"Erro: {erro}")
        sys.exit(1)