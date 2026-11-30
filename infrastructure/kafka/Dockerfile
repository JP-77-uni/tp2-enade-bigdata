FROM python:3.11-slim

WORKDIR /app

ENV DEBIAN_FRONTEND=noninteractive
ENV PKG_CONFIG_PATH=/usr/local/lib/pkgconfig

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    make \
    curl \
    pkg-config \
    python3-dev \
    libsasl2-dev \
    libsasl2-modules-gssapi-mit \
    libkrb5-dev \
    krb5-user \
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

RUN pip install --no-cache-dir --no-binary=confluent-kafka confluent-kafka==2.8.2

COPY init-topics.py /app/init-topics.py

CMD ["python", "-u", "init-topics.py"]