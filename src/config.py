"""Configuração do robot-map. Tudo fica preso à pasta deste projeto."""
import os
from pathlib import Path
from dotenv import load_dotenv

PASTA_PROJETO = Path(__file__).resolve().parent.parent
# override=True: o .env DESTE projeto vale mais que variáveis já existentes no sistema
load_dotenv(PASTA_PROJETO / ".env", override=True)


def _dentro_do_projeto(caminho):
    final = (PASTA_PROJETO / caminho).resolve()
    if PASTA_PROJETO not in final.parents:
        raise SystemExit(f"Caminho fora da pasta do robot-map, recusado: {final}")
    return final


BANCO = _dentro_do_projeto(os.getenv("DATABASE_PATH", "data/robotmap.db"))
PASTA_DATA = BANCO.parent
PASTA_LOGS = _dentro_do_projeto(os.getenv("LOG_DIR", "logs"))
BASE_URL = os.getenv("PNCP_BASE_URL", "https://www.pncp.gov.br/api/consulta")
TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", 30))
TENTATIVAS = max(int(os.getenv("MAX_RETRIES", 3)), 1)
ESPERA = int(os.getenv("RETRY_DELAY", 5))
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")


def lista(nome, padrao):
    return [p.strip() for p in os.getenv(nome, padrao).split(",") if p.strip()]


PALAVRAS_CHAVE = lista("PALAVRAS_CHAVE", "coffee break,coffe break,kit lanche,lanche,desjejum,"
    "coquetel,buffet,pao de queijo,salgado,salgadinho,coxinha,bolo,marmita,marmitex,quentinha,refeicao")
PALAVRAS_EXCLUSAO = lista("PALAVRAS_EXCLUSAO",
    "vale alimentacao,cartao alimentacao,cafeteira,maquina de cafe,equipamento")
