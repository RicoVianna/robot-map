import os
import requests
from tenacity import retry, stop_after_attempt, wait_fixed
from dotenv import load_dotenv
from datetime import datetime, timedelta

# Carrega as variáveis do .env
load_dotenv()

BASE_URL = os.getenv("PNCP_BASE_URL")
TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", 30))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", 3))
RETRY_DELAY = int(os.getenv("RETRY_DELAY", 5))

# Carrega e prepara as palavras-chave (transforma em lista minúscula)
PALAVRAS_CHAVE_STR = os.getenv("PALAVRAS_CHAVE", "")
PALAVRAS_CHAVE = [p.strip().lower() for p in PALAVRAS_CHAVE_STR.split(",") if p.strip()]

@retry(stop=stop_after_attempt(MAX_RETRIES), wait=wait_fixed(RETRY_DELAY))
def buscar_dados_pncp(endpoint: str, params: dict = None) -> dict:
    """
    Faz uma requisição GET para a API do PNCP com retry automático.
    """
    url = f"{BASE_URL}{endpoint}"
    print(f"🔍 Buscando dados em: {url}")
    
    response = requests.get(url, params=params, timeout=TIMEOUT)
    response.raise_for_status()  # Lança exceção se não for 200 OK
    
    return response.json()

def item_corresponde_filtro(item: dict) -> bool:
    """
    Verifica se o item contém pelo menos uma das palavras-chave.
    Converte todo o conteúdo do item para texto minúsculo para a busca.
    """
    # Transforma o dicionário inteiro em uma string minúscula
    texto_item = str(item).lower()
    
    for palavra in PALAVRAS_CHAVE:
        if palavra.lower() in texto_item:
            return True
    return False

def coletar_ultimos_itens() -> list:
    """
    Coleta os últimos contratos publicados na API do PNCP e aplica o filtro.
    """
    # Calcula datas dos últimos 2 dias no formato AAAAMMDD
    hoje = datetime.now()
    ontem = hoje - timedelta(days=1)
    
    data_final = hoje.strftime("%Y%m%d")
    data_inicial = ontem.strftime("%Y%m%d")
    
    endpoint = "/contratos"
    params = {
        "dataInicial": data_inicial,
        "dataFinal": data_final,
        "pagina": 1,
        "tamanhoPagina": 50  # Aumentei para 50 para ter mais itens para filtrar
    }
    
    try:
        dados = buscar_dados_pncp(endpoint, params)
        itens_brutos = dados.get("data", []) 
        print(f"   Recebidos {len(itens_brutos)} itens brutos da API.")
        
        # Aplica o filtro de palavras-chave
        itens_filtrados = [item for item in itens_brutos if item_corresponde_filtro(item)]
        print(f"   Após filtro de palavras-chave: {len(itens_filtrados)} itens encontrados.")
        
        return itens_filtrados
    except Exception as e:
        print(f"❌ Erro ao coletar dados do PNCP: {e}")
        return []