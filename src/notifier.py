"""Monta e envia as mensagens do Telegram."""
import time
from datetime import datetime, date
from html import escape
import requests
from src import database
from src.config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, PASTA_DATA
from src.score import na_regiao_de_sp

# Ajuste aqui o volume de mensagens
VALOR_MIN_INDIVIDUAL = 3000.0
HORA_LIMITE_RESUMO = 11
MAX_ITENS = 8
LIMITE = 3800
ARQUIVO_RESUMO = PASTA_DATA / "ultimo_resumo.txt"


def enviar_alerta(texto):
    """True só se o Telegram confirmar. Nunca imprime a URL (ela contém o token)."""
    for _ in range(3):
        try:
            r = requests.post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage", timeout=15,
                              json={"chat_id": TELEGRAM_CHAT_ID, "text": texto, "parse_mode": "HTML",
                                    "disable_web_page_preview": True})
            if r.status_code == 429:
                time.sleep(r.json().get("parameters", {}).get("retry_after", 30) + 1)
                continue
            if r.ok:
                return True
            print(f"Telegram recusou ({r.status_code}): {r.json().get('description')}")
        except (requests.exceptions.RequestException, ValueError) as e:
            print(f"Erro ao enviar ao Telegram ({type(e).__name__}).")
        return False
    return False


def reais(valor):
    if not valor:
        return "não informado"
    return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def total(grupo):
    return sum(i["valor_total"] or 0 for i in grupo)


def curto(texto, n):
    texto = " ".join((texto or "").split())
    return escape(texto if len(texto) <= n else texto[:n] + "…")


def data(iso):
    return datetime.fromisoformat(iso).strftime("%d/%m/%Y às %H:%M")


def link(item, rotulo):
    return f'<a href="{escape(item["link"])}">{rotulo}</a>'


def mensagem(grupo):
    p = grupo[0]
    linhas = [f"• {curto(i['descricao'], 110)} — qtd {i['quantidade'] or 0:g} — {reais(i['valor_total'])}"
              for i in grupo[:MAX_ITENS]]
    if len(grupo) > MAX_ITENS:
        linhas.append(f"… e mais {len(grupo) - MAX_ITENS} itens (veja no edital)")
    regiao = "📍 <b>Região de SP</b>\n" if na_regiao_de_sp(p["municipio"]) else ""
    return (f"🍽️ <b>ROBOT MAP</b>\n\n🚨 <b>OPORTUNIDADE — {p['classificacao']} ({p['score']}%)</b>\n{regiao}\n"
            f"<b>Órgão:</b> {curto(p['orgao'], 150)}\n<b>Local:</b> {escape(p['municipio'])}/SP\n"
            f"<b>Modalidade:</b> Dispensa de Licitação\n<b>Prazo para proposta:</b> {data(p['prazo'])}\n"
            f"<b>Valor dos itens compatíveis:</b> {reais(total(grupo))}\n\n"
            f"<b>Itens compatíveis ({len(grupo)}):</b>\n" + "\n".join(linhas) +
            f"\n\n🔗 {link(p, 'Ver edital no PNCP')}")


def resumo(grupos):
    """Lista de textos, cada um (com seus grupos) dentro do limite do Telegram."""
    cabecalho = "🔵 <b>ROBOT MAP — RESUMO DO DIA</b>\n"
    blocos, texto, dentro = [], cabecalho, []
    for g in grupos:
        p = g[0]
        linha = (f"\n<b>{escape(p['municipio'])}</b> — {curto(p['orgao'], 40)}\n"
                 f"   {curto(p['descricao'], 50)} · {reais(total(g))} · até {data(p['prazo'])} · "
                 f"{link(p, 'edital')}\n")
        if dentro and len(texto) + len(linha) > LIMITE:
            blocos.append((texto, dentro))
            texto, dentro = cabecalho, []
        texto += linha
        dentro.append(g)
    if dentro:
        blocos.append((texto, dentro))
    return blocos


def notificar(enviar):
    """Devolve uma lista de problemas. Com enviar=False, só mostra a prévia."""
    grupos = {}
    for item in database.pendentes():
        if datetime.fromisoformat(item["prazo"]) > datetime.now():
            grupos.setdefault(item["numero_controle"], []).append(item)
    individuais, outros = [], []
    for g in grupos.values():
        boa = g[0]["classificacao"] != "Baixa" and total(g) >= VALOR_MIN_INDIVIDUAL
        (individuais if boa else outros).append(g)
    hoje = date.today().isoformat()
    ja_saiu = ARQUIVO_RESUMO.exists() and ARQUIVO_RESUMO.read_text() == hoje
    enviar_resumo = bool(outros) and datetime.now().hour < HORA_LIMITE_RESUMO and not ja_saiu
    print(f"Mensagens individuais: {len(individuais)} | no resumo do dia: {len(outros)}")

    if not enviar:
        print("MODO PRÉVIA: nada enviado. Use --enviar para enviar de verdade.")
        for g in individuais[:3]:
            print("-" * 40, mensagem(g), sep="\n")
        for texto, _ in resumo(outros)[:1]:
            print("-" * 40, texto, sep="\n")
        return []

    for g in individuais:
        if not enviar_alerta(mensagem(g)):
            return ["Falha no envio ao Telegram. O que faltou continua pendente."]
        database.marcar_notificados([i["id"] for i in g])
        time.sleep(3)
    if enviar_resumo:
        for texto, dentro in resumo(outros):
            if not enviar_alerta(texto):
                return ["Falha no envio do resumo do dia."]
            database.marcar_notificados([i["id"] for g in dentro for i in g])
            time.sleep(3)
        ARQUIVO_RESUMO.write_text(hoje)
    return []
