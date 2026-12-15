CARGOS = {
    "analista_seguranca": {"ler_logs", "ver_alertas"},
    "analista_rh": {"ver_funcionarios"},
}
usuarios = {}


def cadastrar_usuario(nome, cargo):
    usuarios[nome] = {
        "cargo": cargo,
        "acessos": CARGOS[cargo].copy(),
    }


cadastrar_usuario("ana", "analista_seguranca")
def mudar_cargo(nome, novo_cargo):
    usuarios[nome]["cargo"] = novo_cargo
    usuarios[nome]["acessos"].update(CARGOS[novo_cargo])


mudar_cargo("ana", "analista_rh")
def detectar_sobras(nome):
    cargo = usuarios[nome]["cargo"]
    return usuarios[nome]["acessos"] - CARGOS[cargo]


print("Sobras da Ana:", detectar_sobras("ana"))


