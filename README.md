# ENADE Distributed Search

Plataforma distribuída de busca e indexação do acervo histórico de provas do ENADE.

## 1. Objetivo

Desenvolver uma plataforma capaz de processar documentos PDF do ENADE, estruturar questões, publicar os registros no Apache Kafka, indexá-los no Elasticsearch e disponibilizar pesquisas por meio de uma API REST e de uma interface web.

## 2. Tecnologias

- Python
- FastAPI
- Apache Kafka
- Elasticsearch
- Redis
- React
- OpenLDAP
- Kerberos
- Docker Compose
- Tesseract OCR

## 3. Arquitetura

O projeto é organizado em cinco camadas:

1. Ingestão e extração de documentos.
2. Mensageria distribuída com Kafka.
3. Indexação e pesquisa com Elasticsearch.
4. API REST e cache com Redis.
5. Interface web com React.

LDAP é utilizado para autenticação dos usuários e gerenciamento de perfis. Kerberos é destinado à autenticação entre serviços.

## 4. Pré-requisitos

- Docker Desktop.
- Docker Compose.
- Git.
- Visual Studio Code.

## 5. Configuração

Clone o repositório:

```bash
git clone URL_DO_REPOSITORIO
cd tp2-enade-bigdata
```

Copie o arquivo de ambiente:

```bash
cp .env.example .env
```

No Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Configure as variáveis de ambiente antes de iniciar os serviços.

## 6. Inicialização

Execute:

```bash
docker compose config
docker compose up -d --build
```

Verifique os containers:

```bash
docker compose ps
```

## 7. Endereços

- Interface web: http://localhost:5173
- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- Elasticsearch: http://localhost:9200
- Redis: localhost:6379
- Kafka: localhost:9092
- LDAP: localhost:389

## 8. Usuários de laboratório

Estudante:
- Usuário: estudante
- Senha: estudante123

Professor:
- Usuário: professor
- Senha: professor123

Essas credenciais são exclusivamente para desenvolvimento local.

## 9. Pipeline

1. Envio do PDF.
2. Extração e estruturação das questões.
3. Publicação no Kafka.
4. Consumo das mensagens.
5. Indexação no Elasticsearch.
6. Consulta pela API.
7. Armazenamento de consultas frequentes no Redis.

## 10. Testes

Consulte a documentação da API em `/docs`.

Verifique a saúde:

```bash
docker compose ps
```

Execute os testes:

```bash
docker compose exec backend pytest -v
```

## 11. Segurança

O sistema contempla autenticação LDAP e controle de acesso por perfil.

A configuração Kerberos deverá ser habilitada e validada antes de considerar atendido o requisito de autenticação mútua entre os serviços.

Nunca publique o arquivo `.env`, senhas, keytabs ou chaves privadas.

## 12. Avaliação experimental

Registrar:

- Volume de PDFs processados;
- Quantidade de questões indexadas;
- Qualidade da extração em amostra de pelo menos 50 questões;
- Vazão de ingestão;
- Lag do consumidor Kafka;
- Latência p50, p95 e p99;
- Hit Rate do Redis;
- Recuperação após falha.

## 13. Autoria

Projeto desenvolvido individualmente para a disciplina de Big Data do curso de Sistemas de Informação do Centro Universitário Católica de Quixadá.

## 14. Licenciamento e fontes

Os documentos do ENADE devem ser obtidos de fontes oficiais do INEP, respeitando as condições de utilização e atribuição aplicáveis.

As tecnologias utilizadas são documentadas em suas respectivas páginas oficiais.