from app.config import (
    ELASTICSEARCH_URL,
    ELASTICSEARCH_INDEX
)
from elastic_auth import criar_cliente_elasticsearch


elastic = criar_cliente_elasticsearch(
    ELASTICSEARCH_URL
)

INDICE = ELASTICSEARCH_INDEX