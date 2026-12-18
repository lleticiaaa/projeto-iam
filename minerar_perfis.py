import csv
import os
from collections import defaultdict

# Regras do sistema (podem ser ajustadas)
LIMITE_PERFIL = 0.70     # a partir de 70% das pessoas do cargo, vira sugestão de perfil
LIMITE_SUSPEITO = 0.10   # abaixo de 10%, o acesso é suspeito
# Entre os dois limites fica a "zona cinzenta": precisa de uma pessoa para decidir

# 1) Quem é de qual cargo, e quantas pessoas cada cargo tem
cargo_de = {}
pessoas_por_cargo = defaultdict(int)
with open("usuarios.csv", encoding="utf-8") as f:
    for linha in csv.DictReader(f):
        cargo_de[linha["usuario"]] = linha["cargo"]
        pessoas_por_cargo[linha["cargo"]] += 1

# 2) O que cada pessoa tem, e quantas pessoas de cada cargo têm cada acesso
acessos_de = defaultdict(set)
contagem = defaultdict(lambda: defaultdict(int))
with open("acessos.csv", encoding="utf-8") as f:
    for linha in csv.DictReader(f):
        usuario, permissao = linha["usuario"], linha["permissao"]
        acessos_de[usuario].add(permissao)
        contagem[cargo_de[usuario]][permissao] += 1

# 3) Percentual de cada acesso dentro do cargo, perfil sugerido e zona cinzenta
percentual = {}
perfis = {}
cinzenta = {}
for cargo, total in pessoas_por_cargo.items():
    percentual[cargo] = {p: n / total for p, n in contagem[cargo].items()}
    perfis[cargo] = {p for p, pct in percentual[cargo].items() if pct >= LIMITE_PERFIL}
    cinzenta[cargo] = {
        p for p, pct in percentual[cargo].items()
        if LIMITE_SUSPEITO <= pct < LIMITE_PERFIL
    }

# 4) Acessos suspeitos: a pessoa tem, mas quase ninguém do cargo tem
suspeitos = []
for usuario, permissoes in acessos_de.items():
    cargo = cargo_de[usuario]
    for p in sorted(permissoes):
        pct = percentual[cargo][p]
        if pct < LIMITE_SUSPEITO:
            suspeitos.append((usuario, cargo, p, pct))

# 5) Salvar os resultados
with open("perfis_sugeridos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["cargo", "permissao", "percentual_do_cargo"])
    for cargo in sorted(perfis):
        for p in sorted(perfis[cargo]):
            w.writerow([cargo, p, round(percentual[cargo][p] * 100, 1)])

with open("zona_cinzenta.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["cargo", "permissao", "percentual_do_cargo"])
    for cargo in sorted(cinzenta):
        for p in sorted(cinzenta[cargo]):
            w.writerow([cargo, p, round(percentual[cargo][p] * 100, 1)])

with open("suspeitos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["usuario", "cargo", "permissao", "percentual_do_cargo"])
    for usuario, cargo, p, pct in suspeitos:
        w.writerow([usuario, cargo, p, round(pct * 100, 1)])

print(f"{len(cargo_de)} usuários analisados em {len(perfis)} cargos")
print(f"{sum(len(v) for v in perfis.values())} acessos entraram nos perfis sugeridos")
print(f"{sum(len(v) for v in cinzenta.values())} acessos ficaram na zona cinzenta (revisão humana)")
print(f"{len(suspeitos)} acessos suspeitos encontrados")

# 6) Conferir com o gabarito (só existe porque a base é simulada)
if os.path.exists("gabarito.csv"):
    real = defaultdict(set)
    with open("gabarito.csv", encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            real[linha["cargo"]].add(linha["permissao"])

    print("\n--- Conferência com o gabarito ---")

    # Perfis sugeridos
    certos = sum(len(perfis[c] & real[c]) for c in real)
    total_real = sum(len(real[c]) for c in real)
    errados = [(c, p) for c in perfis for p in perfis[c] if p not in real[c]]
    print(f"Perfis: acertou {certos} de {total_real} acessos do perfil real")
    print(f"        sugeriu {len(errados)} acessos que NÃO são do perfil (erro):")
    for c, p in errados:
        print(f"          {c}: {p} ({percentual[c][p] * 100:.0f}% do cargo)")

    # Acessos indevidos: onde o sistema colocou cada um
    indevidos = {
        (u, p) for u, ps in acessos_de.items() for p in ps if p not in real[cargo_de[u]]
    }
    nos_suspeitos = {(u, p) for u, c, p, pct in suspeitos} & indevidos
    na_cinzenta = {(u, p) for u, p in indevidos if p in cinzenta[cargo_de[u]]}
    no_perfil = {(u, p) for u, p in indevidos if p in perfis[cargo_de[u]]}
    n = len(indevidos)
    print(f"\nAcessos indevidos de verdade: {n}")
    print(f"  marcados como suspeitos:  {len(nos_suspeitos)} ({len(nos_suspeitos) / n * 100:.1f}%)")
    print(f"  na zona cinzenta:         {len(na_cinzenta)} ({len(na_cinzenta) / n * 100:.1f}%)")
    print(f"  entraram no perfil:       {len(no_perfil)} ({len(no_perfil) / n * 100:.1f}%)")