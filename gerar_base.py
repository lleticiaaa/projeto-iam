import csv
import random

random.seed(42)  # sempre gera a mesma base, para os testes serem repetíveis

QTD_USUARIOS = 45000

# 20 áreas, cada uma com 49 sistemas = 980 sistemas
AREAS = [
    "rh", "financeiro", "juridico", "vendas", "marketing",
    "ti_infra", "ti_dev", "seguranca", "dados", "suporte",
    "logistica", "compras", "producao", "qualidade", "atendimento",
    "contabil", "fiscal", "comercial_ext", "projetos", "auditoria",
]
SISTEMAS_POR_AREA = 49

# 20 sistemas corporativos (e-mail, intranet, chat...) = 1000 no total
CORPORATIVOS = [f"corp_{n:02d}" for n in range(1, 21)]
TODOS_OS_USUARIOS_TEM = CORPORATIVOS[:6]  # os 6 primeiros são de todo mundo
OPCIONAIS = CORPORATIVOS[6:]

SISTEMAS_DA_AREA = {
    area: [f"{area}_{n:02d}" for n in range(1, SISTEMAS_POR_AREA + 1)]
    for area in AREAS
}
TODOS = sorted(CORPORATIVOS + [s for lista in SISTEMAS_DA_AREA.values() for s in lista])

# Perfil "real" de cada cargo. Serve só para SIMULAR uma empresa de verdade.
# O programa que vai sugerir perfis não enxerga isto: ele vai ter que descobrir.
PERFIS_REAIS = {}
for area in AREAS:
    base = random.sample(SISTEMAS_DA_AREA[area], 10) + random.sample(OPCIONAIS, 2)
    extras = random.sample([s for s in SISTEMAS_DA_AREA[area] if s not in base], 4)
    PERFIS_REAIS[f"{area}_analista"] = base
    PERFIS_REAIS[f"{area}_coordenador"] = base + extras

cargos = list(PERFIS_REAIS)

# Acessos "legados": um sistema antigo que muita gente de um cargo acumulou.
# Em 4 cargos, 40% das pessoas têm. Em 2 cargos, 80% das pessoas têm.
# Nenhum deles faz parte do perfil real, então todos são acessos indevidos.
LEGADOS = {}
for cargo, chance in zip(random.sample(cargos, 6), [0.40, 0.40, 0.40, 0.40, 0.80, 0.80]):
    sistema = random.choice([s for s in TODOS if s not in PERFIS_REAIS[cargo]])
    LEGADOS[cargo] = (sistema, chance)

with open("usuarios.csv", "w", newline="", encoding="utf-8") as fu, \
     open("acessos.csv", "w", newline="", encoding="utf-8") as fa:
    wu = csv.writer(fu)
    wa = csv.writer(fa)
    wu.writerow(["usuario", "cargo"])
    wa.writerow(["usuario", "permissao"])

    total_acessos = 0
    for i in range(1, QTD_USUARIOS + 1):
        nome = f"user_{i:05d}"
        cargo = random.choice(cargos)
        permissoes = set(TODOS_OS_USUARIOS_TEM)

        # 1) A maioria tem o perfil do cargo (cada item com 80% de chance)
        for p in PERFIS_REAIS[cargo]:
            if random.random() < 0.80:
                permissoes.add(p)

        # 2) 20% mudaram de time e ficaram com acessos do cargo antigo
        if random.random() < 0.20:
            antigo = random.choice([c for c in cargos if c != cargo])
            permissoes.update(random.sample(PERFIS_REAIS[antigo], 4))

        # 3) 8% têm acessos soltos, sem motivo claro
        if random.random() < 0.08:
            permissoes.update(random.sample(TODOS, 2))

        # 4) Acesso legado acumulado por muita gente do cargo
        if cargo in LEGADOS:
            sistema, chance = LEGADOS[cargo]
            if random.random() < chance:
                permissoes.add(sistema)

        wu.writerow([nome, cargo])
        for p in sorted(permissoes):
            wa.writerow([nome, p])
        total_acessos += len(permissoes)

# Guarda o gabarito só para CONFERIR depois se o sistema acertou
with open("gabarito.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["cargo", "permissao"])
    for cargo, perfil in PERFIS_REAIS.items():
        for p in sorted(set(perfil) | set(TODOS_OS_USUARIOS_TEM)):
            w.writerow([cargo, p])

print(f"{QTD_USUARIOS} usuários, {len(TODOS)} sistemas, {len(cargos)} cargos, {total_acessos} acessos gerados")