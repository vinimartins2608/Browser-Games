import time
from steam import APPIDS, buscar_jogo
from banco import criar_tabela, salvar_jogo

def atualizar():
    criar_tabela()
    for appid in APPIDS:
        try:
            jogo = buscar_jogo(appid)
        except Exception as erro:
            print(f"{appid}: erro ({erro})")
            continue
        if jogo:
            salvar_jogo(jogo)
            print("salvo:", jogo["nome"])
        else:
            print(f"{appid}: não encontrado")
        time.sleep(1.5)  # respeita o limite da Steam

if __name__ == "__main__":
    atualizar()