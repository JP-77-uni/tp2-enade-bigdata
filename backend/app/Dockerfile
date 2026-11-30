FROM python:3.11-slim

WORKDIR /app

ENV DEBIAN_FRONTEND=noninteractive
ENV PKG_CONFIG_PATH=/usr/local/lib/pkgconfig

RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    tesseract-ocr-por \
    libldap2-dev \
    libsasl2-dev \
    libsasl2-modules-gssapi-mit \
    libkrb5-dev \
    krb5-user \
    gcc \
    g++ \
    make \
    curl \
    pkg-config \
    python3-dev \
    libssl-dev \
    zlib1g-dev \
    libzstd-dev \
    libcurl4-openssl-dev \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://github.com/confluentinc/librdkafka/archive/refs/tags/v2.8.0.tar.gz \
    -o /tmp/librdkafka.tar.gz \
    && mkdir -p /tmp/librdkafka \
    && tar -xzf /tmp/librdkafka.tar.gz -C /tmp/librdkafka --strip-components=1 \
    && cd /tmp/librdkafka \
    && ./configure --prefix=/usr/local \
    && make -j2 \
    && make install \
    && ldconfig \
    && rm -rf /tmp/librdkafka /tmp/librdkafka.tar.gz

COPY app/requirements.txt requirements.txt

RUN pip install --no-cache-dir --no-binary=confluent-kafka -r requirements.txt

COPY app ./app

RUN mkdir -p /app/data/pdfs /app/data/processed

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]