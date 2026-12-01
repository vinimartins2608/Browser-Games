import time

import requests

URL = "https://store.steampowered.com/api/appdetails"

# IDs de jogos da Steam. O ID está no endereço da loja:
# store.steampowered.com/app/730/  ->  730
APPIDS = [730, 570, 1091500, 1245620, 271590, 252490, 105600, 413150]


def buscar_jogo(appid):
    resp = requests.get(
        URL,
        params={"appids": appid, "cc": "br", "l": "portuguese"},
        timeout=15,
    )
    resp.raise_for_status()
    dados = resp.json().get(str(appid), {})

    if not dados.get("success"):
        return None  # removido da loja ou indisponível

    info = dados["data"]
    preco = info.get("price_overview")
    status = "ativo"

    if info.get("is_free"):
        preco_cheio, desconto = 0, 0
    elif preco:
        preco_cheio = preco["initial"] / 100  # a Steam manda em centavos
        desconto = preco["discount_percent"]
    else:
        preco_cheio, desconto = None, 0
        status = "desativado"

    generos = info.get("genres", [])
    return {
        "id": appid,
        "nome": info["name"],
        "genero": generos[0]["description"] if generos else "Outros",
        "preco": preco_cheio,
        "desconto": desconto,
        "imagem": info.get("header_image"),
        "status": status,
    }


if __name__ == "__main__":
    for appid in APPIDS:
        jogo = buscar_jogo(appid)
        print(jogo if jogo else f"{appid}: não encontrado")
        time.sleep(1.5)  # pausa para não estourar o limite da Steam