"""Score de 0 a 100, com os mesmos critérios e pesos do modelo de referência."""
from datetime import datetime

PISO_VALOR = 400.0
GRANDE_SAO_PAULO = {
    "são paulo", "guarulhos", "osasco", "santo andré", "são bernardo do campo",
    "são caetano do sul", "diadema", "mauá", "ribeirão pires", "rio grande da serra",
    "carapicuíba", "barueri", "santana de parnaíba", "itapevi", "jandira", "cotia",
    "embu das artes", "embu-guaçu", "taboão da serra", "vargem grande paulista",
    "francisco morato", "franco da rocha", "caieiras", "mairiporã", "cajamar",
    "itapecerica da serra", "juquitiba", "são lourenço da serra", "guararema", "arujá",
    "biritiba-mirim", "ferraz de vasconcelos", "itaquaquecetuba", "mogi das cruzes",
    "poá", "salesópolis", "suzano",
}


def na_regiao_de_sp(municipio):
    return (municipio or "").strip().lower() in GRANDE_SAO_PAULO


def calcular(total_itens, compativeis, prazo_iso, municipio, valor):
    """Devolve (score, classificação), ou None se o prazo já passou."""
    dias = (datetime.fromisoformat(prazo_iso) - datetime.now()).total_seconds() / 86400
    if dias < 0:
        return None
    categoria = 100 * compativeis / total_itens
    prazo = 100 if dias >= 10 else 75 if dias >= 5 else 50 if dias >= 2 else 20
    local = 100 if na_regiao_de_sp(municipio) else 60
    proporcao = max(0, min(1, (valor - PISO_VALOR) / (25000 - PISO_VALOR)))
    geral = round(categoria * .35 + prazo * .25 + local * .20 + (10 + 90 * proporcao) * .20, 1)
    classe = "Altíssima" if geral >= 85 else "Alta" if geral >= 65 else "Média" if geral >= 45 else "Baixa"
    return geral, classe
