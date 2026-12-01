import html
import re
import requests

URL = "https://store.steampowered.com/api/appdetails"
IGNORAR = {"Gratuito para Jogar", "Acesso Antecipado"}

def limpar(texto):
    if not texto:
        return None
    texto = re.sub(r"<[^>]+>", " ", html.unescape(texto))
    return re.sub(r"\s+", " ", texto).strip()

def buscar_jogo(appid):
    resp = requests.get(
        URL,
        params={"appids": appid, "cc": "br", "l": "brazilian"},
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
        "tipo": info.get("type"),
        "nome": info["name"],
        "genero": generos[0] if generos else "Outros",
        "preco": preco_cheio,
        "desconto": desconto,
        "imagem": info.get("header_image"),
        "status": status,
        "lancamento": info.get("release_date", {}).get("date"),
        "desenvolvedora": devs[0] if devs else None,
        "nota": info.get("metacritic", {}).get("score"),
        "generos": ", ".join(generos) if generos else None,
        "resumo": limpar(info.get("short_description")),
    }

def buscar_precos(lote):
    """Busca só preço e desconto de vários jogos de uma vez (1 requisição)."""
    resp = requests.get(
        URL,
        params={"appids": ",".join(str(i) for i in lote), "cc": "br",
                "filters": "price_overview"},
        timeout=20,
    )
    resp.raise_for_status()
    saida = {}
    for appid, d in resp.json().items():
        dados = d.get("data") if d.get("success") else None
        if isinstance(dados, dict) and dados.get("price_overview"):
            saida[int(appid)] = dados["price_overview"]
    return saida

def _featured():
    resp = requests.get(
        "https://store.steampowered.com/api/featuredcategories",
        params={"cc": "br", "l": "portuguese"},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()

def ids_top_vendidos():
    try:
        itens = _featured().get("top_sellers", {}).get("items", [])
        return [i["id"] for i in itens]
    except Exception as erro:
        print("Top vendidos indisponível:", erro)
        return []

def ids_populares():
    """Descobre jogos: mais jogados da semana + vendidos + promoções + lançamentos."""
    ids = []
    try:
        r = requests.get(
            "https://api.steampowered.com/ISteamChartsService/GetMostPlayedGames/v1/",
            timeout=15,
        )
        r.raise_for_status()
        ids += [x["appid"] for x in r.json()["response"]["ranks"]]
    except Exception as erro:
        print("Mais jogados indisponível:", erro)
    try:
        dados = _featured()
        for cat in ("top_sellers", "specials", "new_releases"):
            ids += [i["id"] for i in dados.get(cat, {}).get("items", [])]
    except Exception as erro:
        print("Promoções e lançamentos indisponíveis:", erro)
    return ids