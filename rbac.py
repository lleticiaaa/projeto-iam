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


def excecoes_validas(nome):
    validas = set()
    for e in excecoes:
        # Só vale se for dessa pessoa e a validade ainda não passou
        if e["usuario"] == nome and e["validade"] >= date.today():
            validas.add(e["permissao"])
    return validas


def detectar_sobras(nome):
    cargo = usuarios[nome]["cargo"]
    # Permitido = o que o cargo dá + exceções ainda válidas
    permitido = CARGOS[cargo] | excecoes_validas(nome)
    return usuarios[nome]["acessos"] - permitido


def remover_sobras(nome):
    sobras = detectar_sobras(nome)
    # Tira da pessoa tudo o que sobrou
    usuarios[nome]["acessos"] -= sobras
    return sobras


if __name__ == "__main__":
    # Bruno: exceção que já venceu (-1 dia)
    cadastrar_usuario("bruno", "analista_rh")
    conceder_excecao("bruno", "ler_logs", "Plantão antigo", -1)
    print("Antes:", sorted(usuarios["bruno"]["acessos"]))

    removidas = remover_sobras("bruno")
    print("Removido:", removidas)
    print("Depois:", sorted(usuarios["bruno"]["acessos"]))