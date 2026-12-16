# **Projeto IAM: Menor Privilégio na Prática**

Sistema em Python que aplica RBAC (controle de acesso por cargo) e o princípio do menor privilégio (PoLP), com um painel para acompanhar usuários, permissões e exceções.

![Painel IAM](imagens/dashboard.png)

Todos os dados deste projeto são fictícios. Ele foi criado para estudo e portfólio.

---

## **1. Por que este projeto foi feito**

Em muitas empresas, quando uma pessoa muda de time, ela recebe os acessos do cargo novo, mas ninguém retira os acessos do cargo antigo. Com o tempo, ela acumula permissões que não precisa mais.

Isso é um risco real de segurança:

- Se a conta dela for invadida, o atacante herda todos esses acessos.
- Alguém pode, por engano ou de propósito, acessar dados que não deveria.
- Em auditorias, acessos esquecidos aparecem como falha de controle.

Este projeto mostra, na prática, como evitar e corrigir esse problema usando dois conceitos centrais de IAM (Gerenciamento de Identidade e Acesso):

- RBAC (Role-Based Access Control): o acesso é definido pelo cargo, e não pela pessoa. As permissões de um cargo são definidas uma vez, e todo mundo daquele cargo recebe o mesmo conjunto.
- PoLP (Principle of Least Privilege, ou menor privilégio): cada pessoa deve ter só o que precisa para o trabalho atual, nada a mais.

---

## **2. O que o sistema faz**

- Define as permissões de cada cargo.
- Libera os acessos automaticamente ao cadastrar um usuário.
- Detecta permissões que sobraram depois de uma mudança de time.
- Registra exceções com motivo e data de validade (um acesso extra, temporário e aprovado).
- Diferencia exceção válida (aprovada) de acesso esquecido (exceção vencida).
- Remove os acessos que sobraram.
- Guarda os dados em um banco SQLite.
- Mostra tudo em um dashboard feito com Streamlit.

---

## **3. Como o sistema decide**

1. Negar por padrão: se o cargo não existe, nada é liberado.
2. Acesso permitido é igual às permissões do cargo mais as exceções que ainda estão válidas.
3. Sobra é igual ao que a pessoa tem menos o que é permitido.
4. Uma exceção vencida deixa de proteger o acesso, e ele volta a aparecer como sobra.
5. Remover as sobras não mexe nas exceções que ainda estão válidas.

### **Exemplo com os dados de teste**

| Pessoa | Situação | Resultado |
|--------|----------|-----------|
| Ana | Analista de Segurança com exceção válida (7 dias) para ver_funcionarios | Sem sobras |
| Bruno | Analista de RH com exceção vencida para ler_logs | Sobra ler_logs |
| Carla | Mudou de Segurança para RH e ficou com os acessos antigos | Sobram ler_logs e ver_alertas |

---

## **4. Estrutura do projeto**

```
projeto-iam/
├── rbac.py          # Regras: cargos, cadastro, exceções, sobras
├── banco.py         # Salvar e carregar os dados (SQLite)
├── dashboard.py     # Painel em Streamlit
├── imagens/         # Prints usados neste README
├── .gitignore       # Impede o envio do banco e de arquivos temporários
└── README.md
```

### **Principais funções do rbac.py**

| Função | O que faz |
|--------|-----------|
| cadastrar_usuario | Cadastra a pessoa e libera os acessos do