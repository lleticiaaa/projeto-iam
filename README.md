# Projeto IAM: Menor Privilégio na Prática

Sistema em Python que aplica **RBAC** (controle de acesso por cargo) e o **princípio do menor privilégio (PoLP)**.

## O que já faz

- Define permissões por cargo
- Libera os acessos automaticamente ao cadastrar um usuário
- Detecta permissões que sobraram após mudança de time

## Como rodar

```
python rbac.py
```

## Próximos passos

- Exceções com motivo e validade
- Remoção automática de acessos que sobraram
- Banco de dados (SQLite)
- Dashboard de usuários, permissões e exceções

> Todos os dados são fictícios.