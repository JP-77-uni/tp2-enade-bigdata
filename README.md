# ENADE Distributed Search

Plataforma distribuída para extração, indexação e pesquisa do acervo histórico de provas do ENADE.

## 1. Objetivo

Processar documentos PDF do ENADE, estruturar questões, publicar registros no Apache Kafka, indexá-los no Elasticsearch e disponibilizar pesquisas por meio de uma API REST e de uma interface web.

## 2. Tecnologias

- Python
- FastAPI
- Apache Kafka
- Elasticsearch 8.17
- Redis
- React
- Vite
- OpenLDAP
- Kerberos MIT
- Docker Compose
- Tesseract OCR

## 3. Arquitetura

O sistema contempla:

1. Ingestão e extração de documentos.
2. Mensageria distribuída com Kafka.
3. Indexação e pesquisa com Elasticsearch.
4. API REST e cache com Redis.
5. Interface web com React.
6. Autenticação de usuários com LDAP.
7. Autenticação entre serviços com Kerberos.

O Elasticsearch é acessado pela rede interna através do gateway Apache protegido por Kerberos. Sua porta 9200 não é publicada no host.

## 4. Pré-requisitos

- Docker Desktop ou Docker Engine.
- Docker Compose V2.
- Git.
- Python 3.11 ou superior para ferramentas locais.
- Visual Studio Code, opcional.

## 5. Configuração

Clone o repositório:

```bash
git clone URL_DO_REPOSITORIO
cd tp2-enade-bigdata
```

Crie o arquivo de ambiente.

Linux/macOS:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Gere um segredo JWT:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(48))"
```

No Windows:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Configure o resultado em JWT_SECRET no arquivo .env.

Substitua também todos os valores CHANGE_ME por senhas fortes e diferentes.

Não versione o arquivo .env.

## 6. Inicialização

Valide a configuração:

```bash
docker compose config --quiet
```

Construa e inicialize os serviços:

```bash
docker compose up -d --build
```

Consulte os serviços:

```bash
docker compose ps
```

Consulte os logs:

```bash
docker compose logs -f
```

## 7. Endereços

- Interface web: http://localhost:5174
- API: http://localhost:8001
- Swagger: http://localhost:8001/docs
- Métricas da API: http://localhost:8001/metrics
- Kafka: localhost:9092
- Redis: localhost:6379
- LDAP: localhost:389

O Elasticsearch não possui porta publicada no host. Seu acesso ocorre internamente pelo gateway Kerberos.

## 8. Autenticação

Os usuários de laboratório são provisionados automaticamente pelo serviço ldap-seed.

As senhas de estudante e professor são definidas por:

- LDAP_STUDENT_PASSWORD
- LDAP_TEACHER_PASSWORD

A senha administrativa do LDAP é definida por LDAP_ADMIN_PASSWORD.

As credenciais não devem ser armazenadas no repositório.

## 9. Kerberos

O serviço kerberos inicializa o banco de dados, cria os principals e gera os keytabs.

Os keytabs são mantidos em volumes Docker nomeados e distribuídos aos serviços correspondentes.

A configuração utiliza o realm ENADE.LOCAL.

## 10. Pipeline

1. Recepção dos documentos PDF.
2. Extração e estruturação das questões.
3. Publicação no Kafka.
4. Consumo das mensagens pelo worker.
5. Indexação no Elasticsearch.
6. Consulta pela API.
7. Cache das consultas frequentes no Redis.

## 11. Testes

Consulte a documentação da API em /docs.

Verifique os containers:

```bash
docker compose ps
```

Consulte os logs de um serviço:

```bash
docker compose logs --tail=100 backend
```

Execute os testes do backend:

```bash
docker compose exec backend pytest -v
```

## 12. Segurança

- Segredos são fornecidos por variáveis de ambiente.
- JWT_SECRET não possui fallback inseguro.
- Keytabs não são versionados.
- O Elasticsearch não publica a porta 9200.
- O gateway exige autenticação Kerberos.
- O LDAP é provisionado automaticamente.
- Os serviços internos utilizam a rede Docker.

## 13. Avaliação experimental

A avaliação deverá registrar:

- Quantidade de PDFs processados.
- Quantidade de questões indexadas.
- Qualidade da extração em amostra de pelo menos 50 questões.
- Vazão de ingestão.
- Lag do consumidor Kafka.
- Latências p50, p95 e p99.
- Hit Rate do Redis.
- Recuperação após falhas.
- Idempotência do processamento.

## 14. Autoria

Projeto desenvolvido para a disciplina de Big Data do curso de Sistemas de Informação do Centro Universitário Católica de Quixadá.

## 15. Fontes

Os documentos do ENADE devem ser obtidos de fontes oficiais do INEP, respeitando as condições de utilização e atribuição aplicáveis.