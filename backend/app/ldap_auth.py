from ldap3 import ALL, Connection, Server
from ldap3.utils.conv import escape_filter_chars

from app.config import (
    LDAP_SERVER,
    LDAP_BASE_DN,
    LDAP_ADMIN_DN,
    LDAP_ADMIN_PASSWORD
)


def autenticar_ldap(usuario, senha):
    servidor = Server(
        LDAP_SERVER,
        get_info=ALL
    )

    administrador = None
    conexao_usuario = None

    try:
        administrador = Connection(
            servidor,
            user=LDAP_ADMIN_DN,
            password=LDAP_ADMIN_PASSWORD,
            auto_bind=True
        )

        filtro = (
            f"(&(objectClass=inetOrgPerson)"
            f"(uid={escape_filter_chars(usuario)}))"
        )

        administrador.search(
            f"ou=users,{LDAP_BASE_DN}",
            filtro,
            attributes=["uid"]
        )

        if len(administrador.entries) != 1:
            return None

        dn_usuario = administrador.entries[0].entry_dn

        conexao_usuario = Connection(
            servidor,
            user=dn_usuario,
            password=senha
        )

        if not conexao_usuario.bind():
            return None

        return obter_perfil(
            administrador,
            dn_usuario
        )

    except Exception:
        return None

    finally:
        if conexao_usuario:
            conexao_usuario.unbind()

        if administrador:
            administrador.unbind()


def obter_perfil(conexao, dn_usuario):
    filtro = (
        "(&(objectClass=groupOfNames)"
        f"(member={escape_filter_chars(dn_usuario)}))"
    )

    conexao.search(
        f"ou=groups,{LDAP_BASE_DN}",
        filtro,
        attributes=["cn"]
    )

    grupos = {
        entrada.cn.value
        for entrada in conexao.entries
    }

    if "professores" in grupos:
        return "professor"

    if "estudantes" in grupos:
        return "estudante"

    return None