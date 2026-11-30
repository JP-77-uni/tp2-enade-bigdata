#!/bin/bash
set -euo pipefail

: "${KRB5_PRINCIPAL:?KRB5_PRINCIPAL não definido}"
: "${KRB5_KEYTAB:?KRB5_KEYTAB não definido}"
: "${KRB5CCNAME:?KRB5CCNAME não definido}"

export KRB5_CONFIG="${KRB5_CONFIG:-/etc/krb5.conf}"

kinit -kt "$KRB5_KEYTAB" "$KRB5_PRINCIPAL"

if ! klist -s; then
    echo "Não foi possível obter um ticket Kerberos válido."
    exit 1
fi

echo "Ticket Kerberos obtido para $KRB5_PRINCIPAL."

exec "$@"