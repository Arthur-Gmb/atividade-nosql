import os
import json
import datetime
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure
import redis

# Carrega as variaveis do arquivo .env
load_dotenv()

# Configuracoes de conexao (lidas do .env)
MONGO_URI      = os.getenv("MONGO_URI")
REDIS_HOST     = os.getenv("REDIS_HOST")
REDIS_PORT     = int(os.getenv("REDIS_PORT", 6379))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")


# Conexoes

def conectar_mongo():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        print("Conectado ao MongoDB.")
        return client
    except ConnectionFailure:
        print("Erro: nao foi possivel conectar ao MongoDB.")
        return None
    except OperationFailure as e:
        print(f"Erro de autenticacao no MongoDB: {e}")
        return None


def conectar_redis():
    try:
        r = redis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            password=REDIS_PASSWORD,
            decode_responses=True
        )
        r.ping()
        print("Conectado ao Redis.")
        return r
    except redis.exceptions.ConnectionError:
        print("Erro: nao foi possivel conectar ao Redis.")
        return None
    except redis.exceptions.AuthenticationError:
        print("Erro de autenticacao no Redis.")
        return None


# Operacoes MongoDB

def inserir_produtos(colecao):
    produtos = [
        {"nome": "Notebook", "preco": 3500.00, "categoria": "eletronicos"},
        {"nome": "Mouse",    "preco": 85.00,   "categoria": "perifericos"},
        {"nome": "Cadeira",  "preco": 950.00,  "categoria": "moveis"},
        {"nome": "Caneta",   "preco": 5.00,    "categoria": "papelaria"},
        {"nome": "Monitor",  "preco": 1200.00, "categoria": "eletronicos"},
    ]
    resultado = colecao.insert_many(produtos)
    print(f"{len(resultado.inserted_ids)} produtos inseridos.")


def buscar_produtos_caros(colecao):
    print("\nProdutos com preco maior que R$ 10,00:")
    for p in colecao.find({"preco": {"$gt": 10}}):
        print(f"  {p['nome']}: R$ {p['preco']:.2f} - {p['categoria']}")


def atualizar_preco(colecao, nome, novo_preco):
    resultado = colecao.update_one({"nome": nome}, {"$set": {"preco": novo_preco}})
    if resultado.modified_count > 0:
        print(f"\nPreco de '{nome}' atualizado para R$ {novo_preco:.2f}.")
    else:
        print(f"\nProduto '{nome}' nao encontrado.")


def remover_por_categoria(colecao, categoria):
    resultado = colecao.delete_many({"categoria": categoria})
    print(f"\n{resultado.deleted_count} produto(s) da categoria '{categoria}' removidos.")


# Operacoes Redis

def operacoes_redis(r):
    # Limpa dados anteriores para evitar acumulo entre execucoes
    r.delete("mensagem:inicio", "usuario:1", "logs:acesso")

    # String
    r.set("mensagem:inicio", "Bem-vindo ao sistema NoSQL com Redis!")
    print("\n" + r.get("mensagem:inicio"))

    # Hash
    r.hset("usuario:1", mapping={"nome": "Joao Silva", "email": "joao@email.com"})
    print(f"\nUsuario: {r.hgetall('usuario:1')}")

    # Lista de logs
    agora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    r.rpush("logs:acesso", f"{agora} | LOGIN")
    r.rpush("logs:acesso", f"{agora} | CONSULTA_PRODUTO")
    r.rpush("logs:acesso", f"{agora} | LOGOUT")

    print("\nLogs de acesso:")
    for log in r.lrange("logs:acesso", 0, -1):
        print(f"  {log}")


# Cache integrado

def buscar_produto_com_cache(nome, colecao, r, ttl=60):
    chave = f"produto:{nome.lower()}"

    dado = r.get(chave)
    if dado:
        print(f"\n[{nome}] Retornado do cache (Redis):")
        print(f"  {json.loads(dado)}")
        return json.loads(dado)

    produto = colecao.find_one({"nome": nome}, {"_id": 0})
    if produto:
        r.setex(chave, ttl, json.dumps(produto))
        print(f"\n[{nome}] Retornado do banco (MongoDB) e salvo no cache por {ttl}s:")
        print(f"  {produto}")
        return produto

    print(f"\nProduto '{nome}' nao encontrado.")
    return None


# Execucao

def main():
    print("Atividade NoSQL - MongoDB + Redis")
    print("-" * 35)

    mongo_client = conectar_mongo()
    redis_client = conectar_redis()

    if not mongo_client or not redis_client:
        print("Encerrando: falha na conexao.")
        return

    db = mongo_client["desafio_nosql"]
    colecao = db["produtos"]
    colecao.drop()

    print("\n-- MongoDB --")
    inserir_produtos(colecao)
    buscar_produtos_caros(colecao)
    atualizar_preco(colecao, "Mouse", 99.90)
    remover_por_categoria(colecao, "papelaria")

    print("\n-- Redis --")
    operacoes_redis(redis_client)

    print("\n-- Cache integrado --")
    buscar_produto_com_cache("Notebook", colecao, redis_client)
    buscar_produto_com_cache("Notebook", colecao, redis_client)

    print("\nAtividade concluida.")


if __name__ == "__main__":
    main()
