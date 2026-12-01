import time
from ids import APPIDS
from steam import buscar_jogo
from banco import criar_tabela, salvar_jogo

def atualizar():
    criar_tabela()
    total = len(APPIDS)
    for n, appid in enumerate(APPIDS, 1):
        try:
            jogo = buscar_jogo(appid)
        except Exception as erro:
            print(f"[{n}/{total}] {appid}: erro ({erro})")
            time.sleep(30)  # se a Steam bloqueou, espera um pouco
            continue
        if jogo:
            salvar_jogo(jogo)
            print(f"[{n}/{total}] salvo: {jogo['nome']}")
        else:
            print(f"[{n}/{total}] {appid}: não encontrado")
        time.sleep(1.5)

if __name__ == "__main__":
    atualizar()