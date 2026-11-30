import os


PROJECT_NAME = os.getenv("PROJECT_NAME", "ENADE Distributed Search")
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
ELASTICSEARCH_URL = os.getenv(
    "ELASTICSEARCH_URL",
    "http://elasticsearch-gateway:8080"
)
ELASTICSEARCH_INDEX = os.getenv(
    "ELASTICSEARCH_INDEX",
    "questoes-enade"
)
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
CACHE_TTL = int(os.getenv("CACHE_TTL", "300"))
JWT_SECRET = os.getenv("JWT_SECRET", "development-secret-change-me")
LDAP_SERVER = os.getenv("LDAP_SERVER", "ldap://openldap:389")
LDAP_BASE_DN = os.getenv("LDAP_BASE_DN", "dc=enade,dc=local")
LDAP_ADMIN_DN = os.getenv(
    "LDAP_ADMIN_DN",
    "cn=admin,dc=enade,dc=local"
)
LDAP_ADMIN_PASSWORD = os.getenv("LDAP_ADMIN_PASSWORD", "")
