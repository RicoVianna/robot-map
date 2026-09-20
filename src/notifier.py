import os
import requests
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def enviar_alerta(mensagem: str) -> bool:
    """
    Envia uma mensagem de texto para o chat do Telegram configurado.
    Retorna True se tiver sucesso, False se falhar.
    """
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": mensagem,
        "parse_mode": "HTML"  # Permite usar <b>negrito</b> na mensagem
    }
    
    try:
        # timeout=10 evita que o robô fique travado esperando para sempre
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()  # Lança exceção se o status não for 200 OK
        return True
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao enviar alerta Telegram: {e}")
        return False