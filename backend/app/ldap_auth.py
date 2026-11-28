from ldap3 import ALL, Connection, Server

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

    administrador = Connection(
        servidor,
        user=LDAP_ADMIN_DN,
        password=LDAP_ADMIN_PASSWORD,
        auto_bind=True
    )

    administrador.search(
        LDAP_BASE_DN,
        f"(uid={usuario})",
        attributes=["dn"]
    )

    if not administrador.entries:
        administrador.unbind()
        return None

    dn_usuario = administrador.entries[0].entry_dn

    administrador.unbind()

    conexao_usuario = Connection(
        servidor,
        user=dn_usuario,
        password=senha
    )

    if not conexao_usuario.bind():
        return None

    conexao_usuario.unbind()

    return obter_perfil(usuario)


def obter_perfil(usuario):
    servidor = Server(
        LDAP_SERVER,
        get_info=ALL
    )

    conexao = Connection(
        servidor,
        user=LDAP_ADMIN_DN,
        password=LDAP_ADMIN_PASSWORD,
        auto_bind=True
    )

    dn_usuario = (
        f"uid={usuario},ou=users,{LDAP_BASE_DN}"
    )

    conexao.search(
        f"ou=groups,{LDAP_BASE_DN}",
        f"(&(objectClass=groupOfNames)(member={dn_usuario}))",
        attributes=["cn"]
    )

    grupos = [
        entrada.cn.value
        for entrada in conexao.entries
    ]

    conexao.unbind()

    if "professores" in grupos:
        return "professor"

    if "estudantes" in grupos:
        return "estudante"

    return None