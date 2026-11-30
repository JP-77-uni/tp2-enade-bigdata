from urllib.parse import urlsplit

from elastic_transport import NodeConfig
from elasticsearch import Elasticsearch
from requests_gssapi import HTTPSPNEGOAuth


def criar_cliente_elasticsearch(
    url,
    request_timeout=30,
    max_retries=3,
    retry_on_timeout=True
):
    destino = urlsplit(url)

    if not destino.scheme or not destino.hostname:
        raise ValueError("URL do Elasticsearch inválida.")

    autenticacao = HTTPSPNEGOAuth(
        opportunistic_auth=True
    )

    configuracao = NodeConfig(
        scheme=destino.scheme,
        host=destino.hostname,
        port=destino.port or (
            443 if destino.scheme == "https" else 80
        ),
        path_prefix=destino.path.rstrip("/"),
        _extras={
            "requests.session.auth": autenticacao
        }
    )

    return Elasticsearch(
        [configuracao],
        node_class="requests",
        request_timeout=request_timeout,
        max_retries=max_retries,
        retry_on_timeout=retry_on_timeout
    )