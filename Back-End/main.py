import random
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from banco import criar_tabela, ler_jogos

criar_tabela()
app = FastAPI(title="Browser Games API")

# Permite que o front-end (Live Server) converse com a API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

@app.get("/api/jogos")
def listar_jogos():
    return ler_jogos()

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