import csv
import os
from collections import Counter
from datetime import date

import streamlit as st

import banco
import rbac

st.set_page_config(page_title="Painel IAM", layout="wide")

AVISO = "Rode primeiro: python gerar_base.py e depois python minerar_perfis.py"


@st.cache_data
def ler_csv(caminho):
    # Lê um CSV e devolve uma lista de linhas (ou None se o arquivo não existir)
    if not os.path.exists(caminho):
        return None
    with open(caminho, encoding="utf-8") as f:
        return list(csv.DictReader(f))


@st.cache_data
def carregar_base():
    # Junta, para cada usuário da base grande: cargo, total de acessos e suspeitos
    if not (os.path.exists("usuarios.csv") and os.path.exists("acessos.csv")):
        return None

    cargo_de = {}
    with open("usuarios.csv", encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            cargo_de[linha["usuario"]] = linha["cargo"]

    total_acessos = Counter()
    with open("acessos.csv", encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            total_acessos[linha["usuario"]] += 1

    total_suspeitos = Counter()
    if os.path.exists("suspeitos.csv"):
        with open("suspeitos.csv", encoding="utf-8") as f:
            for linha in csv.DictReader(f):
                total_suspeitos[linha["usuario"]] += 1

    return [
        {
            "Usuário": usuario,
            "Cargo": cargo,
            "Acessos": total_acessos[usuario],
            "Acessos suspeitos": total_suspeitos[usuario],
        }
        for usuario, cargo in cargo_de.items()
    ]


st.title("Painel IAM: Menor Privilégio")

# Lê do banco (exemplo manual) a cada vez que a página abre
banco.carregar()

# --- Barra lateral: ações do exemplo manual ---
st.sidebar.header("Exemplo manual (RBAC)")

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

# --- Monta as tabelas do exemplo manual ---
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

# --- Dados da base grande ---
base = carregar_base()
perfis = ler_csv("perfis_sugeridos.csv")
cinzenta = ler_csv("zona_cinzenta.csv")
suspeitos = ler_csv("suspeitos.csv")

# --- Números do topo ---
if base is not None:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Usuários", f"{len(base):,}".replace(",", "."))
    col2.metric("Cargos", len({r["Cargo"] for r in base}))
    col3.metric(
        "Usuários com acessos suspeitos",
        f"{sum(1 for r in base if r['Acessos suspeitos'] > 0):,}".replace(",", "."),
    )
    col4.metric("Exceções válidas (exemplo manual)", validas)
else:
    col1, col2, col3 = st.columns(3)
    col1.metric("Usuários", len(rbac.usuarios))
    col2.metric("Exceções válidas", validas)
    col3.metric("Usuários com sobras", com_sobras)

aba1, aba2, aba3, aba4, aba5, aba6 = st.tabs([
    "Usuários", "Sugestão de perfis", "Zona cinzenta",
    "Acessos suspeitos", "Exceções", "Exemplo manual (RBAC)",
])

# --- Aba 1: todos os usuários da base grande ---
with aba1:
    if base is None:
        st.info(AVISO)
    else:
        c1, c2 = st.columns(2)
        opcoes = ["Todos"] + sorted({r["Cargo"] for r in base})
        cargo_escolhido = c1.selectbox("Cargo", opcoes, key="cargo_usuarios")
        busca = c2.text_input("Buscar usuário (ex.: user_00010)")
        so_suspeitos = st.checkbox("Mostrar só quem tem acessos suspeitos")

        filtrados = [
            r for r in base
            if (cargo_escolhido == "Todos" or r["Cargo"] == cargo_escolhido)
            and busca.lower() in r["Usuário"]
            and (not so_suspeitos or r["Acessos suspeitos"] > 0)
        ]
        st.caption(f"{len(filtrados):,} usuários encontrados".replace(",", "."))
        st.dataframe(filtrados)

# --- Aba 2: perfis descobertos pelo sistema ---
with aba2:
    st.caption(
        "Perfil descoberto pelo sistema: acessos que pelo menos 70% das pessoas "
        "do cargo têm. Nenhuma regra foi escrita à mão."
    )
    if perfis is None:
        st.info(AVISO)
    else:
        cargos = sorted({r["cargo"] for r in perfis})
        escolhido = st.selectbox("Cargo", cargos, key="cargo_perfil")
        st.dataframe([
            {"Sistema": r["permissao"], "% do cargo que tem": float(r["percentual_do_cargo"])}
            for r in perfis if r["cargo"] == escolhido
        ])

# --- Aba 3: acessos que precisam de revisão humana ---
with aba3:
    st.caption(
        "Acessos que entre 10% e 70% das pessoas do cargo têm. O sistema não "
        "decide sozinho: uma pessoa precisa revisar."
    )
    if cinzenta is None:
        st.info(AVISO)
    else:
        st.dataframe([
            {"Cargo": r["cargo"], "Sistema": r["permissao"],
             "% do cargo que tem": float(r["percentual_do_cargo"])}
            for r in cinzenta
        ])

# --- Aba 4: acessos suspeitos ---
with aba4:
    st.caption(
        "Pessoas que têm um acesso que menos de 10% do cargo tem. "
        "São candidatos a remoção."
    )
    if suspeitos is None:
        st.info(AVISO)
    else:
        st.metric("Acessos suspeitos no total", f"{len(suspeitos):,}".replace(",", "."))
        cargos_s = sorted({r["cargo"] for r in suspeitos})
        escolhido_s = st.selectbox("Cargo", cargos_s, key="cargo_suspeito")
        st.dataframe([
            {"Usuário": r["usuario"], "Sistema": r["permissao"],
             "% do cargo que tem": float(r["percentual_do_cargo"])}
            for r in suspeitos if r["cargo"] == escolhido_s
        ])

# --- Aba 5: exceções (exemplo manual) ---
with aba5:
    if linhas_excecoes:
        st.dataframe(linhas_excecoes)
    else:
        st.info("Nenhuma exceção. Use 'Carregar dados de exemplo' na barra lateral.")

# --- Aba 6: o exemplo pequeno com Ana, Bruno e Carla ---
with aba6:
    st.subheader("Usuários do exemplo")
    if linhas_usuarios:
        st.dataframe(linhas_usuarios)
    else:
        st.info("Nenhum usuário. Use 'Carregar dados de exemplo' na barra lateral.")
    st.subheader("Permissões por cargo (escritas à mão)")
    st.dataframe(linhas_cargos)