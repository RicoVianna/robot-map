import os
import subprocess
import json
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()

BASE_URL = os.getenv("PNCP_BASE_URL")
PALAVRAS_CHAVE_STR = os.getenv("PALAVRAS_CHAVE", "")
PALAVRAS_CHAVE = [p.strip().lower() for p in PALAVRAS_CHAVE_STR.split(",") if p.strip()]

def buscar_dados_pncp(endpoint: str, params: dict = None) -> dict:
    url = f"{BASE_URL}{endpoint}"
    
    if params:
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        full_url = f"{url}?{query_string}"
    else:
        full_url = url

    curl_command = [
        "curl", "-s", "-f", 
        "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "-H", "Accept: application/json",
        "--compressed",
        full_url
    ]
    
    try:
        result = subprocess.run(curl_command, capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0:
            try:
                return json.loads(result.stdout)
            except json.JSONDecodeError:
                raise Exception("Resposta inválida do servidor (não é JSON)")
        else:
            raise Exception(f"Falha na requisição (Código: {result.returncode})")
            
    except subprocess.TimeoutExpired:
        raise Exception("Timeout: O governo demorou mais de 120s.")
    except Exception as e:
        raise e

def item_corresponde_filtro(item: dict) -> bool:
    # 1. FILTRO INFALÍVEL DE SÃO PAULO: Código IBGE de SP sempre começa com "35"
    codigo_ibge = ""
    
    # Tenta pegar o IBGE da unidade do órgão
    if item.get("unidadeOrgao") and item["unidadeOrgao"].get("codigoIbge"):
        codigo_ibge = str(item["unidadeOrgao"]["codigoIbge"])
    # Se não achar, tenta pegar do endereço do órgão entidade
    elif item.get("orgaoEntidade") and item["orgaoEntidade"].get("endereco") and item["orgaoEntidade"]["endereco"].get("codigoIbge"):
        codigo_ibge = str(item["orgaoEntidade"]["endereco"]["codigoIbge"])
        
    # Se o código não começar com "35", NÃO É SÃO PAULO. Descarta.
    if not codigo_ibge.startswith("35"):
        return False

    # 2. FILTRO DE PALAVRAS-CHAVE
    texto_json = json.dumps(item).lower()
    for palavra in PALAVRAS_CHAVE:
        if palavra.lower() in texto_json:
            return True
            
    return False

def coletar_ultimos_itens() -> list:
    hoje = datetime.now()
    dias_atras = hoje - timedelta(days=3)
    
    data_final = hoje.strftime("%Y%m%d")
    data_inicial = dias_atras.strftime("%Y%m%d")
    
    endpoint = "/contratacoes/publicacao"
    todos_os_itens_brutos = []
    
    # VARREDURA POR PAGINAÇÃO: Varre as 5 primeiras páginas (5 x 50 = 250 itens)
    # Isso garante que pegamos as licitações de SP mesmo que não estejam na página 1
    for pagina_atual in range(1, 6):
        params = {
            "dataInicial": data_inicial,
            "dataFinal": data_final,
            "codigoModalidadeContratacao": 8,
            "pagina": pagina_atual,
            "tamanhoPagina": 50  # 50 é o tamanho seguro e recomendado pela API
        }
        
        try:
            print(f"⏳ Buscando página {pagina_atual}...")
            dados = buscar_dados_pncp(endpoint, params)
            itens_da_pagina = dados.get("data", [])
            
            todos_os_itens_brutos.extend(itens_da_pagina)
            
            # Se a página vier vazia, significa que acabaram os dados. Paramos o loop.
            if not itens_da_pagina:
                break
                
        except Exception as e:
            print(f"⚠️ Erro ao buscar página {pagina_atual}: {e}")
            break # Interrompe a busca se o governo começar a dar erro
            
    print(f"   Recebidos {len(todos_os_itens_brutos)} itens brutos da API (somando páginas).")
    
    # Aplica o filtro infalível (IBGE 35 + Palavras-chave)
    itens_filtrados = [item for item in todos_os_itens_brutos if item_corresponde_filtro(item)]
    print(f"   Após filtro (SP + Palavras): {len(itens_filtrados)} itens encontrados.")
    
    return itens_filtrados
