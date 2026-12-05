#!/bin/bash
set -euo pipefail

REALM="${KERBEROS_REALM:-ENADE.LOCAL}"
MASTER_PASSWORD="${KRB5_MASTER_PASSWORD:?Defina KRB5_MASTER_PASSWORD}"
ADMIN_PASSWORD="${KRB5_ADMIN_PASSWORD:?Defina KRB5_ADMIN_PASSWORD}"

umask 077

mkdir -p /var/lib/krb5kdc
mkdir -p /etc/krb5kdc
mkdir -p /shared/keytabs

if [ ! -f /var/lib/krb5kdc/principal ]; then
    printf '%s\n%s\n' "$MASTER_PASSWORD" "$MASTER_PASSWORD" |
        kdb5_util create -s -r "$REALM"
fi

principal_exists() {
    kadmin.local -r "$REALM" -q "getprinc $1" 2>&1 |
        grep -q "^Principal:"
}

if ! principal_exists "kadmin/admin@$REALM"; then
    kadmin.local -r "$REALM" -q \
        "addprinc -pw $ADMIN_PASSWORD kadmin/admin@$REALM"
fi

if ! principal_exists "kadmin/changepw@$REALM"; then
    kadmin.local -r "$REALM" -q \
        "addprinc -pw $ADMIN_PASSWORD kadmin/changepw@$REALM"
fi

if [ ! -f /etc/krb5kdc/kadm5.keytab ]; then
    temporary_admin_keytab="/etc/krb5kdc/kadm5.keytab.tmp"

    kadmin.local -r "$REALM" -q \
        "ktadd -norandkey -k $temporary_admin_keytab kadmin/admin@$REALM"

    mv "$temporary_admin_keytab" /etc/krb5kdc/kadm5.keytab
    chmod 600 /etc/krb5kdc/kadm5.keytab
fi

create_principal() {
    local principal="$1"
    local keytab="$2"
    local temporary_keytab="${keytab}.tmp"

    if ! principal_exists "$principal"; then
        kadmin.local -r "$REALM" -q \
            "addprinc -randkey $principal"
    fi

    rm -f "$temporary_keytab"

    kadmin.local -r "$REALM" -q \
        "ktadd -norandkey -k $temporary_keytab $principal"

    mv "$temporary_keytab" "$keytab"
    chmod 640 "$keytab"
}

create_principal \
    "kafka/kafka@$REALM" \
    "/shared/keytabs/kafka.keytab"

create_principal \
    "backend/backend@$REALM" \
    "/shared/keytabs/backend.keytab"

create_principal \
    "worker/worker@$REALM" \
    "/shared/keytabs/worker.keytab"

create_principal \
    "kafka-init/kafka-init@$REALM" \
    "/shared/keytabs/kafka-init.keytab"

create_principal \
    "HTTP/elasticsearch-gateway@$REALM" \
    "/shared/keytabs/elasticsearch-gateway.keytab"

echo "Principals Kerberos preparados para $REALM."

krb5kdc -n &
KDC_PID=$!

kadmind -nofork &
ADMIN_PID=$!

trap 'kill "$KDC_PID" "$ADMIN_PID" 2>/dev/null || true' EXIT

wait -n "$KDC_PID" "$ADMIN_PID"