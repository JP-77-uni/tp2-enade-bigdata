import os


PROJECT_NAME = os.getenv(
    "PROJECT_NAME",
    "ENADE Distributed Search"
)

KAFKA_BOOTSTRAP_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "kafka:9092"
)

KAFKA_QUESTION_TOPIC = os.getenv(
    "KAFKA_QUESTION_TOPIC",
    "questoes-enade"
)

KAFKA_DLQ_TOPIC = os.getenv(
    "KAFKA_DLQ_TOPIC",
    "questoes-enade-dlq"
)

KAFKA_GROUP_ID = os.getenv(
    "KAFKA_GROUP_ID",
    "elasticsearch-indexer"
)

ELASTICSEARCH_URL = os.getenv(
    "ELASTICSEARCH_URL",
    "http://elasticsearch-gateway:8080"
)

ELASTICSEARCH_INDEX = os.getenv(
    "ELASTICSEARCH_INDEX",
    "questoes-enade"
)

REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://redis:6379/0"
)

CACHE_TTL = int(
    os.getenv("CACHE_TTL", "300")
)

JWT_SECRET = os.getenv("JWT_SECRET")

if (
    not JWT_SECRET
    or JWT_SECRET.startswith("CHANGE_ME")
    or len(JWT_SECRET) < 32
):
    raise RuntimeError(
        "JWT_SECRET deve estar definido e possuir pelo menos 32 caracteres aleatórios."
    )

LDAP_SERVER = os.getenv(
    "LDAP_SERVER",
    "ldap://openldap:389"
)

LDAP_BASE_DN = os.getenv(
    "LDAP_BASE_DN",
    "dc=enade,dc=local"
)

LDAP_ADMIN_DN = os.getenv(
    "LDAP_ADMIN_DN",
    "cn=admin,dc=enade,dc=local"
)

LDAP_ADMIN_PASSWORD = os.getenv(
    "LDAP_ADMIN_PASSWORD",
    ""
)

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5174,http://127.0.0.1:5174"
    ).split(",")
    if origin.strip()
]