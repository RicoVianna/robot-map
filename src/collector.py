"""Busca dispensas abertas em SP no PNCP e grava os itens de alimentação."""
import time
from datetime import date, timedelta
import requests
from src import database, score
from src.config import BASE_URL, TIMEOUT, TENTATIVAS, ESPERA
from src.filtro import palavra_encontrada

URL_ITENS = "https://www.pncp.gov.br/pncp-api/v1/orgaos/{}/compras/{}/{}/itens"
MAX_FALHAS_SEGUIDAS = 5


def requisitar(url, params=None):
    """GET com novas tentativas em falha de conexão, erro 429 ou 5xx."""
    espera = ESPERA
    for tentativa in range(1, TENTATIVAS + 1):
        try:
            r = requests.get(url, params=params, timeout=TIMEOUT)
            if r.status_code != 429 and r.status_code < 500:
                r.raise_for_status()
                return r
            if tentativa == TENTATIVAS:
                r.raise_for_status()
            pedido = r.headers.get("Retry-After", "")
            pausa = int(pedido) if pedido.isdigit() else espera
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
            if tentativa == TENTATIVAS:
                raise
            pausa = espera
        print(f"  PNCP instável. Nova tentativa em {pausa}s...")
        time.sleep(pausa)
        espera = min(espera * 2, 120)


def buscar_dispensas():
    """Todas as páginas de dispensas de SP com prazo aberto nos próximos 30 dias."""
    contratacoes, pagina = [], 1
    while True:
        r = requisitar(f"{BASE_URL}/v1/contratacoes/proposta", {
            "dataFinal": (date.today() + timedelta(days=30)).strftime("%Y%m%d"),
            "codigoModalidadeContratacao": 8, "uf": "SP",
            "pagina": pagina, "tamanhoPagina": 50})
        if r.status_code == 204:
            return contratacoes
        dados = r.json()
        contratacoes += dados["data"]
        print(f"Página {pagina} de {dados['totalPaginas']} lida.")
        if pagina >= dados["totalPaginas"]:
            return contratacoes
        pagina += 1
        time.sleep(1.5)


def buscar_itens(cnpj, ano, seq):
    """Todos os itens (a API entrega só 10 se não pedirmos a paginação)."""
    itens, vistos = [], set()
    for pagina in range(1, 21):
        time.sleep(0.4)
        lote = requisitar(URL_ITENS.format(cnpj, ano, seq),
                          {"pagina": pagina, "tamanhoPagina": 100}).json()
        novos = [i for i in lote if i["numeroItem"] not in vistos]
        vistos.update(i["numeroItem"] for i in novos)
        itens += novos
        if not novos or len(lote) < 100:
            break
    return itens


def montar_itens(contratacao, itens):
    bons = [i for i in itens if palavra_encontrada(i.get("descricao"))]
    valor = sum(i.get("valorTotal") or 0 for i in bons)
    # valor 0 = orçamento sigiloso: não descarta
    if not bons or 0 < valor < score.PISO_VALOR:
        return []
    municipio = contratacao["unidadeOrgao"]["municipioNome"]
    prazo = contratacao["dataEncerramentoProposta"]
    resultado = score.calcular(len(itens), len(bons), prazo, municipio, valor)
    if resultado is None:
        return []
    org = contratacao["orgaoEntidade"]
    link = (f"https://www.pncp.gov.br/app/editais/{org['cnpj']}/"
            f"{contratacao['anoCompra']}/{contratacao['sequencialCompra']}")
    return [{
        "numero_controle": contratacao["numeroControlePNCP"], "numero_item": i["numeroItem"],
        "orgao": org["razaoSocial"], "municipio": municipio, "descricao": i["descricao"],
        "quantidade": i.get("quantidade"), "valor_total": i.get("valorTotal"),
        "prazo": prazo, "link": link, "score": resultado[0], "classificacao": resultado[1],
    } for i in bons]


def coletar():
    """Devolve uma lista de problemas (vazia se correu tudo bem)."""
    contratacoes = buscar_dispensas()
    novos = erros = seguidas = 0
    for n, c in enumerate(contratacoes, 1):
        if n % 25 == 0:
            print(f"... {n} de {len(contratacoes)}")
        numero = c["numeroControlePNCP"]
        if not c.get("dataEncerramentoProposta") or database.ja_analisada(numero):
            continue
        try:
            itens = buscar_itens(c["orgaoEntidade"]["cnpj"], c["anoCompra"], c["sequencialCompra"])
        except (requests.exceptions.RequestException, ValueError):
            erros += 1
            seguidas += 1
            if seguidas >= MAX_FALHAS_SEGUIDAS:
                return ["Coleta interrompida: serviço de itens do PNCP parece fora do ar."]
            continue  # não marca como analisada: tenta na próxima rodada
        seguidas = 0
        novos += database.salvar_contratacao(numero, montar_itens(c, itens))
    print(f"Contratações: {len(contratacoes)} | itens novos: {novos} | erros: {erros}")
    return []
