from elasticsearch import Elasticsearch

from app.config import (
    ELASTICSEARCH_URL,
    ELASTICSEARCH_INDEX
)


elastic = Elasticsearch(ELASTICSEARCH_URL)

INDICE = ELASTICSEARCH_INDEX