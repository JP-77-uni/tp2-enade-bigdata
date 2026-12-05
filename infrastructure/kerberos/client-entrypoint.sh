#!/bin/bash
set -euo pipefail

: "${KRB5_PRINCIPAL:?KRB5_PRINCIPAL não definido}"
: "${KRB5_KEYTAB:?KRB5_KEYTAB não definido}"
: "${KRB5CCNAME:?KRB5CCNAME não definido}"

export KRB5_CONFIG="${KRB5_CONFIG:-/etc/krb5.conf}"
RENEW_INTERVAL="${KRB5_RENEW_INTERVAL:-21600}"

obtain_ticket() {
    kinit -kt "$KRB5_KEYTAB" "$KRB5_PRINCIPAL"
    if ! klist -s; then
        echo "Não foi possível obter um ticket Kerberos válido." >&2
        return 1
    fi
}

obtain_ticket
echo "Ticket Kerberos obtido para $KRB5_PRINCIPAL."

if [ "${KRB5_AUTO_RENEW:-false}" = "true" ]; then
    (
        while true; do
            sleep "$RENEW_INTERVAL"
            if obtain_ticket; then
                echo "Ticket Kerberos renovado para $KRB5_PRINCIPAL."
            else
                echo "Falha ao renovar ticket Kerberos para $KRB5_PRINCIPAL." >&2
            fi
        done
    ) &
    RENEW_PID=$!
    trap 'kill "$RENEW_PID" 2>/dev/null || true' EXIT
fi

exec "$@"