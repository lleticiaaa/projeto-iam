import sqlite3
from datetime import date

import rbac

ARQUIVO = "iam.db"


def conectar():
    conexao = sqlite3.connect(ARQUIVO)
    conexao.execute(
        "CREATE TABLE IF NOT EXISTS usuarios "
        "(nome TEXT PRIMARY KEY, cargo TEXT, acessos TEXT)"
    )
    conexao.execute(
        "CREATE TABLE IF NOT EXISTS excecoes "
        "(usuario TEXT, permissao TEXT, motivo TEXT, validade TEXT)"
    )
    return conexao


def salvar():
    conexao = conectar()
    conexao.execute("DELETE FROM usuarios")
    conexao.execute("DELETE FROM excecoes")

    for nome, dados in rbac.usuarios.items():
        acessos = ",".join(sorted(dados["acessos"]))
        conexao.execute(
            "INSERT INTO usuarios VALUES (?, ?, ?)",
            (nome, dados["cargo"], acessos),
        )

    for e in rbac.excecoes:
        conexao.execute(
            "INSERT INTO excecoes VALUES (?, ?, ?, ?)",
            (e["usuario"], e["permissao"], e["motivo"], e["validade"].isoformat()),
        )

    conexao.commit()
    conexao.close()


def carregar():
    conexao = conectar()
    rbac.usuarios.clear()
    rbac.excecoes.clear()

    consulta = "SELECT nome, cargo, acessos FROM usuarios"
    for nome, cargo, acessos in conexao.execute(consulta).fetchall():
        rbac.usuarios[nome] = {
            "cargo": cargo,
            "acessos": set(acessos.split(",")) if acessos else set(),
        }

    consulta = "SELECT usuario, permissao, motivo, validade FROM excecoes"
    for usuario, permissao, motivo, validade in conexao.execute(consulta).fetchall():
        rbac.excecoes.append({
            "usuario": usuario,
            "permissao": permissao,
            "motivo": motivo,
            "validade": date.fromisoformat(validade),
        })

    conexao.close()


if __name__ == "__main__":
    rbac.cadastrar_usuario("bruno", "analista_rh")
    rbac.conceder_excecao("bruno", "ler_logs", "Plantão antigo", 3)
    salvar()

    # Apaga da memória para provar que veio do banco
    rbac.usuarios.clear()
    rbac.excecoes.clear()
    print("Memória vazia:", rbac.usuarios)

    carregar()
    print("Do banco:", rbac.usuarios)
    print("Exceções:", rbac.excecoes)
    