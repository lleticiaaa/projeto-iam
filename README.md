# **Projeto IAM: Menor Privilégio na Prática**

Sistema em Python que aplica RBAC (controle de acesso por cargo) e o princípio do menor privilégio (PoLP). Ele descobre sozinho o perfil de acesso de cada cargo a partir de uma base grande de usuários e sistemas, aponta acessos suspeitos e mostra tudo em um painel.

![Painel IAM](imagens/painel-usuarios.png)

Todos os dados deste projeto são fictícios. Ele foi criado para estudo e portfólio.

---

## **1. Por que este projeto foi feito**

Em muitas empresas, quando uma pessoa muda de time, ela recebe os acessos do cargo novo, mas ninguém retira os acessos do cargo antigo. Com o tempo, ela acumula permissões que não precisa mais.

Isso é um risco real de segurança:

- Se a conta dela for invadida, o atacante herda todos esses acessos.
- Alguém pode, por engano ou de propósito, acessar dados que não deveria.
- Em auditorias, acessos esquecidos aparecem como falha de controle.

Este projeto mostra, na prática, como evitar e corrigir esse problema usando dois conceitos centrais de IAM (Gerenciamento de Identidade e Acesso):

- RBAC (Role-Based Access Control): o acesso é definido pelo cargo, e não pela pessoa.
- PoLP (Principle of Least Privilege, ou menor privilégio): cada pessoa deve ter só o que precisa para o trabalho atual, nada a mais.

### **O problema de escala**

A primeira versão do projeto tinha os perfis escritos à mão no código, assim:

```
CARGOS = {
    "analista_seguranca": {"ler_logs", "ver_alertas"},
    "analista_rh": {"ver_funcionarios"},
}
```

Isso funciona para dois cargos, mas é inviável em uma empresa grande, com centenas de sistemas e dezenas de milhares de usuários. Ninguém consegue escrever e manter esses perfis na mão.

Por isso o projeto evoluiu: em vez de escrever os perfis, o sistema olha quem tem o quê e sugere os perfis sozinho. Essa ideia é conhecida como mineração de papéis (role mining).

---

## **2. O que o sistema faz**

Parte 1, regras e exemplo manual:

- Define as permissões de cada cargo.
- Libera os acessos automaticamente ao cadastrar um usuário.
- Detecta permissões que sobraram depois de uma mudança de time.
- Registra exceções com motivo e data de validade.
- Diferencia exceção válida (aprovada) de acesso esquecido (exceção vencida).
- Remove os acessos que sobraram.
- Guarda os dados em um banco SQLite.

Parte 2, sugestão automática em base grande:

- Gera uma base simulada com 45.000 usuários, 1.000 sistemas e 40 cargos.
- Descobre o perfil de cada cargo a partir dos dados, sem regras escritas à mão.
- Marca como suspeito o acesso que quase ninguém do cargo tem.
- Separa uma zona cinzenta, para uma pessoa revisar.
- Confere o resultado com um gabarito, para medir o que o sistema acertou e errou.

Painel (dashboard):

- Lista os usuários da base grande, com filtro por cargo e busca por nome.
- Mostra os perfis sugeridos, a zona cinzenta e os acessos suspeitos.
- Mantém o exemplo manual (Ana, Bruno e Carla) em uma aba separada.

---

## **3. Como o sistema decide**

### **No exemplo manual**

1. Negar por padrão: se o cargo não existe, nada é liberado.
2. Acesso permitido é igual às permissões do cargo mais as exceções que ainda estão válidas.
3. Sobra é igual ao que a pessoa tem menos o que é permitido.
4. Uma exceção vencida deixa de proteger o acesso, e ele volta a aparecer como sobra.

### **Na sugestão automática**

Para cada cargo, o sistema calcula quantos por cento das pessoas têm cada sistema:

| Faixa | O que o sistema faz |
|-------|---------------------|
| 70% ou mais | Entra no perfil sugerido do cargo |
| Entre 10% e 70% | Vai para a zona cinzenta e precisa de revisão humana |
| Menos de 10% | O acesso da pessoa é marcado como suspeito |

Os limites de 70% e 10% ficam no topo do arquivo minerar_perfis.py e podem ser ajustados.

---

## **4. Resultado com a base de teste**

A base simulada tem 45.000 usuários, 1.000 sistemas e 40 cargos. Ela foi criada com bagunça de propósito:

- 20% das pessoas mudaram de time e ficaram com acessos do cargo antigo.
- 8% têm acessos soltos, sem motivo claro.
- Em 6 cargos, um sistema antigo foi acumulado por muita gente (40% das pessoas em 4 cargos e 80% em 2 cargos).

O sistema não vê o gabarito. Depois, o resultado é comparado com ele:

| Medida | Resultado |
|--------|-----------|
| Acessos corretos dos perfis reais | 800 de 800 descobertos |
| Acessos sugeridos por engano no perfil | 2 |
| Acessos indevidos marcados como suspeitos | 92,1% |
| Acessos indevidos na zona cinzenta | 4,0% |
| Acessos indevidos que entraram no perfil por engano | 4,0% |

Os números podem variar um pouco de uma execução para outra.

### **O que esse resultado ensina**

Os dois erros no perfil aconteceram nos cargos em que 80% das pessoas acumularam um acesso antigo. Como o acesso era comum demais, o sistema o confundiu com o normal e o sugeriu como parte do perfil. Em outras palavras, a sugestão automática pode normalizar um erro quando ele é frequente.

Por isso o sistema apenas sugere, e uma pessoa precisa revisar e aprovar. É assim que as ferramentas reais de IAM trabalham.

---

## **5. Estrutura do projeto**

```
projeto-iam/
├── rbac.py              # Regras: cargos, cadastro, exceções, sobras
├── banco.py             # Salvar e carregar o exemplo manual (SQLite)
├── gerar_base.py        # Gera a base simulada (usuários, acessos e gabarito)
├── minerar_perfis.py    # Descobre perfis, zona cinzenta e acessos suspeitos
├── dashboard.py         # Painel em Streamlit
├── imagens/             # Prints usados neste README
├── .gitignore           # Impede o envio de bancos e arquivos gerados
└── README.md
```

Os arquivos .csv e o banco são gerados na hora e não ficam no repositório.

Principais funções do rbac.py:

| Função | O que faz |
|--------|-----------|
| cadastrar_usuario | Cadastra a pessoa e libera os acessos do cargo |
| mudar_cargo | Troca o cargo e soma os acessos novos (simula o erro real) |
| conceder_excecao | Dá um acesso extra com motivo e validade |
| excecoes_validas | Lista as exceções que ainda estão dentro do prazo |
| detectar_sobras | Encontra acessos que a pessoa não deveria ter |
| remover_sobras | Retira esses acessos |

---

## **6. Como rodar, passo a passo**

Requisitos: Python 3.10 ou superior e Git.

### **Passo 1: baixar o projeto**

```
git clone https://github.com/lleticiaaa/projeto-iam.git
cd projeto-iam
```

### **Passo 2: instalar o Streamlit**

```
python -m pip install streamlit
```

O resto usa só o que já vem com o Python.

### **Passo 3: gerar a base simulada**

```
python gerar_base.py
```

Cria os arquivos usuarios.csv, acessos.csv e gabarito.csv. O acessos.csv tem cerca de 19 MB, então evite abri-lo no editor.

### **Passo 4: descobrir os perfis**

```
python minerar_perfis.py
```

Mostra o resultado no terminal e cria perfis_sugeridos.csv, zona_cinzenta.csv e suspeitos.csv.

### **Passo 5: abrir o painel**

```
python -m streamlit run dashboard.py
```

O navegador abre sozinho. Se não abrir, acesse http://localhost:8501. A primeira abertura pode levar alguns segundos, porque o painel lê quase 1 milhão de linhas.

### **Passo 6: usar o painel**

1. Na aba Usuários, filtre por cargo, busque por nome ou marque só quem tem acessos suspeitos.
2. Na aba Sugestão de perfis, escolha um cargo e veja o perfil que o sistema descobriu.
3. Na aba Zona cinzenta, veja os acessos que precisam de revisão humana.
4. Na aba Acessos suspeitos, veja quem tem acessos fora do padrão do cargo.
5. Na aba Exemplo manual, abra a barra lateral (as setas >> no canto superior esquerdo) e clique em Carregar dados de exemplo para ver a Ana, o Bruno e a Carla.

Para fechar o painel, volte ao terminal e aperte Ctrl + C.

### **Testando só a lógica manual, sem o painel**

```
python rbac.py
python banco.py
```

---

## **7. Decisões de segurança**

- Negar por padrão: um cargo desconhecido gera erro e não libera nada.
- Cada usuário recebe uma cópia das permissões do cargo, então uma exceção dada a uma pessoa não altera a regra do cargo.
- As consultas ao SQLite usam parâmetros (?), o que evita SQL injection.
- A sugestão automática não decide sozinha: o que é duvidoso vai para a zona cinzenta.
- O .gitignore impede que bancos e arquivos gerados com usuários vão para o repositório.
- Nenhum dado real é usado.

---

## **8. Tecnologias**

- Python 3
- SQLite (módulo sqlite3)
- Módulos csv e collections do próprio Python
- Streamlit

---

## **9. Limitações e próximos passos**

Este é um projeto de estudo e não deve ser usado em produção.

- A base é simulada e mais organizada do que uma empresa real. Em dados reais, o resultado tende a ser pior que o da tabela acima.
- A sugestão usa apenas a porcentagem de pessoas por cargo. Não considera, por exemplo, quais sistemas costumam aparecer juntos.
- O exemplo manual e a base grande ainda são dois fluxos separados.
- Ainda não há login nem controle de quem aprova exceções e sugestões.

### **Próximos passos**

- Ligar o rbac.py aos perfis sugeridos, no lugar do CARGOS escrito à mão.
- Agrupar pessoas por acessos parecidos, para descobrir perfis mesmo sem a informação de cargo.
- Registro de auditoria (quem mudou o quê e quando).
- Aprovação das sugestões por um responsável.
- Testes automatizados.

---

## **10. O que eu aprendi**

- Como RBAC e menor privilégio funcionam na prática.
- Por que perfis escritos à mão não escalam, e como descobri-los a partir dos dados.
- Como gerar uma base simulada com bagunça realista e conferir o resultado com um gabarito.
- Por que uma sugestão automática precisa de revisão humana.
- Como organizar um projeto em arquivos separados (regras, dados, análise e tela).
- Como guardar dados com SQLite e criar dashboards com Streamlit.
- Como usar Git e GitHub para versionar o projeto.

---

Autora: Letícia Santos de Oliveira, estudante de Tecnologia em Segurança da Informação.