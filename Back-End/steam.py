import requests

URL = "https://store.steampowered.com/api/appdetails"
IGNORAR = {"Gratuito para Jogar", "Acesso Antecipado"}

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
        preco_cheio = preco["initial"] / 100
        desconto = preco["discount_percent"]
    else:
        preco_cheio, desconto = None, 0
        status = "desativado"  # sem preço = não está à venda

    generos = [g["description"] for g in info.get("genres", [])
               if g["description"] not in IGNORAR]
    devs = info.get("developers") or []

    return {
        "id": appid,
        "nome": info["name"],
        "genero": generos[0] if generos else "Outros",
        "preco": preco_cheio,
        "desconto": desconto,
        "imagem": info.get("header_image"),
        "status": status,
        "lancamento": info.get("release_date", {}).get("date"),
        "desenvolvedora": devs[0] if devs else None,
        "nota": info.get("metacritic", {}).get("score"),
    }