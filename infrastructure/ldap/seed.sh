#!/bin/sh
set -eu

: "${LDAP_SERVER:?LDAP_SERVER não definido}"
: "${LDAP_ADMIN_DN:?LDAP_ADMIN_DN não definido}"
: "${LDAP_ADMIN_PASSWORD:?LDAP_ADMIN_PASSWORD não definido}"
: "${LDAP_STUDENT_PASSWORD:?LDAP_STUDENT_PASSWORD não definido}"
: "${LDAP_TEACHER_PASSWORD:?LDAP_TEACHER_PASSWORD não definido}"

LDIF_FILE="/scripts/users.ldif"
TEMP_DIR="$(mktemp -d)"

cleanup() {
    rm -rf "$TEMP_DIR"
}

trap cleanup EXIT

until ldapwhoami -x \
    -H "$LDAP_SERVER" \
    -D "$LDAP_ADMIN_DN" \
    -w "$LDAP_ADMIN_PASSWORD" >/dev/null 2>&1
do
    sleep 3
done

awk -v dir="$TEMP_DIR" '
    BEGIN {
        RS = ""
        ORS = ""
    }
    {
        print > (dir "/entry-" NR ".ldif")
    }
' "$LDIF_FILE"

for ENTRY in "$TEMP_DIR"/entry-*.ldif
do
    [ -f "$ENTRY" ] || continue

    DN="$(sed -n 's/^dn: //p' "$ENTRY" | head -n 1)"

    if [ -z "$DN" ]; then
        continue
    fi

    if ! ldapsearch -LLL -x \
        -H "$LDAP_SERVER" \
        -D "$LDAP_ADMIN_DN" \
        -w "$LDAP_ADMIN_PASSWORD" \
        -b "$DN" \
        -s base dn 2>/dev/null |
        grep -q '^dn:'
    then
        ldapadd -x \
            -H "$LDAP_SERVER" \
            -D "$LDAP_ADMIN_DN" \
            -w "$LDAP_ADMIN_PASSWORD" \
            -f "$ENTRY"
    fi
done

STUDENT_PASSWORD_ENCODED="$(
    printf '%s' "$LDAP_STUDENT_PASSWORD" |
    base64 |
    tr -d '\n'
)"

TEACHER_PASSWORD_ENCODED="$(
    printf '%s' "$LDAP_TEACHER_PASSWORD" |
    base64 |
    tr -d '\n'
)"

ldapmodify -x \
    -H "$LDAP_SERVER" \
    -D "$LDAP_ADMIN_DN" \
    -w "$LDAP_ADMIN_PASSWORD" <<EOF
dn: uid=estudante,ou=users,dc=enade,dc=local
changetype: modify
replace: userPassword
userPassword:: $STUDENT_PASSWORD_ENCODED

dn: uid=professor,ou=users,dc=enade,dc=local
changetype: modify
replace: userPassword
userPassword:: $TEACHER_PASSWORD_ENCODED
EOF

echo "Seed LDAP concluído."