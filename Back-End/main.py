from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Browser Games API")

# Permite que o front-end (Live Server) converse com a API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

JOGOS = [
    {"id": 1,  "nome": "Dragon Realm",     "genero": "RPG",        "preco": 29.9, "desconto": 0,  "status": "atualizacoes"},
    {"id": 2,  "nome": "Pixel Tactics",    "genero": "Estratégia", "preco": 30.99, "desconto": 40, "status": "ativo"},
    {"id": 3,  "nome": "Space Runner",     "genero": "Ação",       "preco": 0,    "desconto": 0,  "status": "atualizacoes"},
    {"id": 4,  "nome": "Farm Valley",      "genero": "Simulação",  "preco": 24.5, "desconto": 20, "status": "ativo"},
    {"id": 5,  "nome": "Mystic Puzzle",    "genero": "Puzzle",     "preco": 9.9,  "desconto": 0,  "status": "desativado"},
    {"id": 6,  "nome": "Turbo Kart Web",   "genero": "Corrida",    "preco": 14.9, "desconto": 50, "status": "ativo"},
    {"id": 7,  "nome": "Castle Defense",   "genero": "Estratégia", "preco": 34.9, "desconto": 0,  "status": "atualizacoes"},
    {"id": 8,  "nome": "Ninja Dash",       "genero": "Ação",       "preco": 12.0, "desconto": 25, "status": "desativado"},
    {"id": 9,  "nome": "Galaxy Traders",   "genero": "Simulação",  "preco": 39.9, "desconto": 10, "status": "ativo"},
    {"id": 10, "nome": "Quest of Eldoria", "genero": "RPG",        "preco": 49.9, "desconto": 30, "status": "atualizacoes"},
    {"id": 11, "nome": "Brain Blocks",     "genero": "Puzzle",     "preco": 0,    "desconto": 0,  "status": "ativo"},
    {"id": 12, "nome": "Drift Masters",    "genero": "Corrida",    "preco": 27.9, "desconto": 0,  "status": "desativado"},
]

@app.get("/api/jogos")
def listar_jogos():
    return JOGOS