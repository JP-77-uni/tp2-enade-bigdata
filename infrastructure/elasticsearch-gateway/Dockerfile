FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    apache2 \
    libapache2-mod-auth-gssapi \
    krb5-user \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

RUN a2enmod proxy proxy_http headers auth_gssapi

RUN printf '\nServerName elasticsearch-gateway\n' >> /etc/apache2/apache2.conf

COPY config/krb5.conf /etc/krb5.conf
COPY config/elasticsearch-gateway.conf /etc/apache2/sites-available/elasticsearch-gateway.conf

RUN a2dissite 000-default \
    && a2ensite elasticsearch-gateway

EXPOSE 8080

CMD ["apachectl", "-D", "FOREGROUND"]