# Conexao Python com NoSQL — MongoDB e Redis

Atividade pratica de conexao entre Python e bancos NoSQL, com operacoes de CRUD no MongoDB e Redis, e um sistema de cache integrado entre os dois bancos.

---

## Tecnologias

| Ferramenta | Finalidade |
|---|---|
| Python | Linguagem principal |
| MongoDB Atlas | Banco de dados de documentos |
| Redis Cloud | Banco de dados em memoria / cache |
| pymongo | Biblioteca Python para MongoDB |
| redis-py | Biblioteca Python para Redis |

---

## Estrutura do projeto

```
atividade-nosql/
├── main.py           # Script principal
├── requirements.txt  # Dependencias
└── README.md         # Documentacao
```

---

## Como executar

### 1. Instalar as dependencias

```bash
pip install -r requirements.txt
```

### 2. Configurar as credenciais

Abra o `main.py` e preencha as variaveis no topo do arquivo:

```python
MONGO_URI      = "mongodb+srv://usuario:senha@cluster0.xxxxx.mongodb.net/"
REDIS_HOST     = "redis-xxxxx.db.redis.io"
REDIS_PORT     = 00000
REDIS_PASSWORD = "sua_senha"
```

### 3. Rodar o script

```bash
python main.py
```

---

## O que o script executa

### MongoDB

- Conecta ao MongoDB Atlas com tratamento de excecoes
- Cria o banco `desafio_nosql` e a colecao `produtos`
- Insere 5 produtos com os campos `nome`, `preco` e `categoria`
- Consulta produtos com preco maior que R$ 10,00
- Atualiza o preco de um produto especifico
- Remove produtos por categoria

### Redis

- Conecta ao Redis Cloud com tratamento de excecoes
- Armazena uma string com a chave `mensagem:inicio`
- Salva dados de usuario em uma estrutura hash (`usuario:1`)
- Registra logs de acesso em uma lista (`logs:acesso`)
- Exibe todos os elementos da lista

### Cache integrado

A funcao `buscar_produto_com_cache` implementa a logica de cache entre os dois bancos:

```
Busca por nome
      |
      v
Existe no Redis?
   |        |
  Sim       Nao
   |         |
Retorna    Busca no MongoDB
do cache        |
           Salva no Redis (TTL 60s)
                |
           Retorna o dado
```

---

## Saida esperada

```
Atividade NoSQL - MongoDB + Redis
-----------------------------------
Conectado ao MongoDB.
Conectado ao Redis.

-- MongoDB --
5 produtos inseridos.

Produtos com preco maior que R$ 10,00:
  Notebook: R$ 3500.00 - eletronicos
  Mouse: R$ 85.00 - perifericos
  Cadeira: R$ 950.00 - moveis
  Monitor: R$ 1200.00 - eletronicos

Preco de 'Mouse' atualizado para R$ 99.90.
1 produto(s) da categoria 'papelaria' removidos.

-- Redis --
Bem-vindo ao sistema NoSQL com Redis!
Usuario: {'nome': 'Joao Silva', 'email': 'joao@email.com'}

Logs de acesso:
  2026-06-07 15:50:42 | LOGIN
  2026-06-07 15:50:42 | CONSULTA_PRODUTO
  2026-06-07 15:50:42 | LOGOUT

-- Cache integrado --
[Notebook] Retornado do banco (MongoDB) e salvo no cache por 60s:
  {'nome': 'Notebook', 'preco': 3500.0, 'categoria': 'eletronicos'}
[Notebook] Retornado do cache (Redis):
  {'nome': 'Notebook', 'preco': 3500.0, 'categoria': 'eletronicos'}

Atividade concluida.
```

---

## Possiveis erros

| Erro | Causa | Solucao |
|---|---|---|
| Nao foi possivel conectar ao MongoDB | URI incorreta ou IP bloqueado | Verifique a URI e libere o IP no Atlas |
| Erro de autenticacao no MongoDB | Usuario ou senha errados | Verifique em Database Access |
| Nao foi possivel conectar ao Redis | Host ou porta incorretos | Confirme as credenciais no Redis Cloud |
| Erro de autenticacao no Redis | Senha errada | Copie a senha direto do painel |