import json

import redis

from app.config import REDIS_URL, CACHE_TTL


redis_client = redis.Redis.from_url(
    REDIS_URL,
    decode_responses=True
)


def obter_cache(chave):
    valor = redis_client.get(chave)

    if valor is None:
        return None

    return json.loads(valor)


def salvar_cache(chave, dados):
    redis_client.setex(
        chave,
        CACHE_TTL,
        json.dumps(
            dados,
            ensure_ascii=False,
            default=str
        )
    )


def invalidar_cache():
    for chave in redis_client.scan_iter("busca:*"):
        redis_client.delete(chave)


def adicionar_ao_carrinho(usuario, questao_id):
    chave = f"carrinho:{usuario}"

    redis_client.sadd(chave, questao_id)
    redis_client.expire(chave, 3600)

    return listar_carrinho(usuario)


def listar_carrinho(usuario):
    chave = f"carrinho:{usuario}"
    return sorted(redis_client.smembers(chave))


def remover_do_carrinho(usuario, questao_id):
    chave = f"carrinho:{usuario}"
    redis_client.srem(chave, questao_id)

    return listar_carrinho(usuario)


def limpar_carrinho(usuario):
    redis_client.delete(f"carrinho:{usuario}")