from datetime import date

import streamlit as st

import banco
import rbac

st.set_page_config(page_title="Painel IAM", layout="wide")
st.title("Painel IAM: Menor Privilégio")

# Lê do banco a cada vez que a página abre
banco.carregar()

# --- Barra lateral: ações ---
st.sidebar.header("Ações")

if st.sidebar.button("Carregar dados de exemplo"):
    rbac.usuarios.clear()
    rbac.excecoes.clear()
    rbac.cadastrar_usuario("ana", "analista_seguranca")
    rbac.conceder_excecao("ana", "ver_funcionarios", "Investigação interna", 7)
    rbac.cadastrar_usuario("bruno", "analista_rh")
    rbac.conceder_excecao("bruno", "ler_logs", "Plantão antigo", -1)
    rbac.cadastrar_usuario("carla", "analista_seguranca")
    rbac.mudar_cargo("carla", "analista_rh")
    banco.salvar()
    st.rerun()

if st.sidebar.button("Remover todas as sobras"):
    for nome in rbac.usuarios:
        rbac.remover_sobras(nome)
    banco.salvar()
    st.rerun()

# --- Monta as tabelas ---
linhas_usuarios = []
com_sobras = 0
for nome, dados in rbac.usuarios.items():
    sobras = rbac.detectar_sobras(nome)
    if sobras:
        com_sobras += 1
    linhas_usuarios.append({
        "Usuário": nome.title(),
        "Cargo": dados["cargo"],
        "Acessos": ", ".join(sorted(dados["acessos"])),
        "Sobras": ", ".join(sorted(sobras)) or "-",
    })

linhas_excecoes = []
validas = 0
for e in rbac.excecoes:
    esta_valida = e["validade"] >= date.today()
    if esta_valida:
        validas += 1
    linhas_excecoes.append({
        "Usuário": e["usuario"].title(),
        "Permissão": e["permissao"],
        "Motivo": e["motivo"],
        "Validade": e["validade"].isoformat(),
        "Status": "Válida" if esta_valida else "Vencida",
    })

linhas_cargos = [
    {"Cargo": cargo, "Permissões": ", ".join(sorted(perms))}
    for cargo, perms in rbac.CARGOS.items()
]

# --- Tela ---
col1, col2, col3 = st.columns(3)
col1.metric("Usuários", len(rbac.usuarios))
col2.metric("Exceções válidas", validas)
col3.metric("Usuários com sobras", com_sobras)

aba1, aba2, aba3 = st.tabs(["Usuários", "Exceções", "Permissões por cargo"])

with aba1:
    if linhas_usuarios:
        st.dataframe(linhas_usuarios)
    else:
        st.info("Nenhum usuário. Clique em 'Carregar dados de exemplo'.")

with aba2:
    if linhas_excecoes:
        st.dataframe(linhas_excecoes)
    else:
        st.info("Nenhuma exceção registrada.")

with aba3:
    st.dataframe(linhas_cargos)