from datetime import date, timedelta

# Cargos e o que cada um pode fazer (RBAC)
CARGOS = {
    "analista_seguranca": {"ler_logs", "ver_alertas"},
    "analista_rh": {"ver_funcionarios"},
}

# Cadastro de usuários e caderno de exceções começam vazios
usuarios = {}
excecoes = []


def cadastrar_usuario(nome, cargo):
    # Cargo inexistente não libera nada (negar por padrão)
    if cargo not in CARGOS:
        raise ValueError("Cargo desconhecido")

    # Libera automaticamente os acessos do cargo
    usuarios[nome] = {
        "cargo": cargo,
        "acessos": CARGOS[cargo].copy(),
    }


def mudar_cargo(nome, novo_cargo):
    if novo_cargo not in CARGOS:
        raise ValueError("Cargo desconhecido")

    usuarios[nome]["cargo"] = novo_cargo
    # Soma os acessos novos sem tirar os antigos (simula o erro real)
    usuarios[nome]["acessos"].update(CARGOS[novo_cargo])


def detectar_sobras(nome):
    cargo = usuarios[nome]["cargo"]
    # O que a pessoa tem, menos o que o cargo permite
    return usuarios[nome]["acessos"] - CARGOS[cargo]


def conceder_excecao(nome, permissao, motivo, dias):
    if nome not in usuarios:
        raise ValueError("Usuário não encontrado")

    excecoes.append({
        "usuario": nome,
        "permissao": permissao,
        "motivo": motivo,
        "validade": date.today() + timedelta(days=dias),
    })
    usuarios[nome]["acessos"].add(permissao)


if __name__ == "__main__":
    cadastrar_usuario("ana", "analista_seguranca")
    conceder_excecao("ana", "ver_funcionarios", "Investigação interna", 7)
    print("Exceções:", excecoes)
    print("Sobras da Ana:", detectar_sobras("ana"))


