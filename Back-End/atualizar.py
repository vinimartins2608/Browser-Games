import sys
import time
from ids import APPIDS
from steam import buscar_jogo, buscar_precos, ids_populares, ids_top_vendidos
from banco import (criar_tabela, salvar_jogo, ids_salvos, atualizar_preco,
                   marcar_desativado, definir_config)

def atualizar_tudo():
    """Atualização completa: descobre jogos novos e refaz todos os dados."""
    criar_tabela()
    top = ids_top_vendidos()
    todos = list(dict.fromkeys(APPIDS + ids_populares() + top))  # sem repetidos
    total = len(todos)
    print(f"Atualização completa: {total} jogos")
    for n, appid in enumerate(todos, 1):
        try:
            jogo = buscar_jogo(appid)
        except Exception as erro:
            print(f"[{n}/{total}] {appid}: erro ({erro})")
            time.sleep(30)  # se a Steam bloqueou, espera um pouco
            continue
        if jogo is None:
            marcar_desativado(appid)
            print(f"[{n}/{total}] {appid}: fora da loja")
        elif jogo["tipo"] == "game":
            salvar_jogo(jogo)
            print(f"[{n}/{total}] salvo: {jogo['nome']}")
        time.sleep(2)  # respeita o limite da Steam

    salvos = set(ids_salvos())
    for appid in top:  # o primeiro mais vendido que for jogo vira destaque
        if appid in salvos:
            definir_config("destaque", str(appid))
            print("Destaque da semana:", appid)
            break
    definir_config("ultima_completa", str(time.time()))
    print("Atualização completa terminada.")

def atualizar_precos():
    """Atualização rápida: só preço e desconto, em lotes."""
    ids = ids_salvos()
    print(f"Atualizando preços de {len(ids)} jogos")
    for i in range(0, len(ids), 40):
        try:
            for appid, p in buscar_precos(ids[i:i + 40]).items():
                atualizar_preco(appid, p["initial"] / 100, p["discount_percent"])
        except Exception as erro:
            print("Erro no lote de preços:", erro)
        time.sleep(2)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "precos":
        atualizar_precos()
    else:
        atualizar_tudo()