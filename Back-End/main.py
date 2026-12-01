import asyncio
import random
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from banco import criar_tabela, ler_jogos, ler_config
from atualizar import atualizar_tudo, atualizar_precos

criar_tabela()

async def rotina():
    """Roda em segundo plano: preços a cada hora, tudo a cada 24 horas."""
    await asyncio.sleep(10)
    while True:
        try:
            ultima = ler_config("ultima_completa")
            if not ultima or time.time() - float(ultima) > 24 * 3600:
                await asyncio.to_thread(atualizar_tudo)
            else:
                await asyncio.to_thread(atualizar_precos)
        except Exception as erro:
            print("Erro na atualização automática:", erro)
        await asyncio.sleep(3600)

@asynccontextmanager
async def lifespan(app):
    tarefa = asyncio.create_task(rotina())
    yield
    tarefa.cancel()

app = FastAPI(title="Browser Games API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

@app.get("/api/jogos")
def listar_jogos():
    return ler_jogos()

@app.get("/api/destaque")
def destaque():
    id_ = ler_config("destaque")
    if not id_:
        return None
    return next((j for j in ler_jogos() if str(j["id"]) == id_), None)

def brl(v):
    return f"R$ {v:.2f}".replace(".", ",")

@app.get("/api/curiosidade")
def curiosidade():
    jogos = ler_jogos()
    if not jogos:
        return {"jogo": None, "imagem": None, "texto": "A biblioteca ainda está vazia."}
    j = random.choice(jogos)
    n = j["nome"]
    frases = []
    if j["desenvolvedora"]:
        frases.append(f"{n} foi desenvolvido por {j['desenvolvedora']}.")
    if j["lancamento"]:
        frases.append(f"{n} foi lançado em {j['lancamento']}.")
    if j["nota"]:
        frases.append(f"{n} tem nota {j['nota']} no Metacritic.")
    if j["preco"] == 0:
        frases.append(f"{n} é gratuito para jogar!")
    elif j["preco"] and j["desconto"] > 0:
        final = j["preco"] * (1 - j["desconto"] / 100)
        frases.append(f"{n} está com {j['desconto']}% de desconto e sai por {brl(final)}.")
    elif j["preco"]:
        frases.append(f"{n} custa {brl(j['preco'])} na Steam.")
    if j["status"] == "desativado":
        frases.append(f"{n} não está mais à venda na Steam.")
    qtd = sum(1 for x in jogos if x["genero"] == j["genero"])
    frases.append(f"A biblioteca tem {qtd} jogos de {j['genero']}, incluindo {n}.")
    return {"jogo": n, "imagem": j["imagem"], "texto": random.choice(frases)}