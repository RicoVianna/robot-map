"""Filtro por palavra inteira, aplicado só à descrição do item."""
import re
import unicodedata
from src.config import PALAVRAS_CHAVE, PALAVRAS_EXCLUSAO

LIMITE_DESCRICAO = 250  # o começo da descrição diz o que o item é

EXTRAS_CHAVE = ["paes de queijo"]
EXTRAS_EXCLUSAO = [
    "vale refeicao", "cartao refeicao", "forma de bolo", "forma para bolo", "mistura para bolo",
    "fermento", "biscoito", "bolacha", "peixe salgado", "balcao buffet", "buffet termico",
    "mesa para refeicao", "embalagem para marmita", "embalagem marmitex",
]
LIGACAO_PALAVRAS = {"de", "do", "da", "dos", "das", "para", "em", "com", "e"}
LIGACAO = r"(?:[\s\-]+(?:de|do|da|dos|das|para|em|com|e))*[\s\-]+"


def sem_acentos(texto):
    decomposto = unicodedata.normalize("NFD", texto or "")
    return "".join(c for c in decomposto if unicodedata.category(c) != "Mn").lower()


def _palavra(p):
    if len(p) <= 3:
        return re.escape(p)
    if p.endswith("ao"):
        return re.escape(p[:-2]) + "(?:ao|aos|oes)"
    if p.endswith("l"):
        return re.escape(p[:-1]) + "(?:l|is)"
    return re.escape(p) + "(?:s|es)?"


def _compilar(frase):
    palavras = [p for p in sem_acentos(frase).split() if p not in LIGACAO_PALAVRAS]
    return re.compile(r"\b" + LIGACAO.join(_palavra(p) for p in palavras) + r"\b")


CHAVES = [(p, _compilar(p)) for p in PALAVRAS_CHAVE + EXTRAS_CHAVE]
EXCLUSOES = [_compilar(p) for p in PALAVRAS_EXCLUSAO + EXTRAS_EXCLUSAO]
# Compra ou conserto de coisas, e não fornecimento de comida
INICIO_RUIM = re.compile(r"^[\s\d.\-/]*(manutencao|conserto|recarga|instalacao)\b")


def palavra_encontrada(descricao):
    """Devolve a palavra-chave que casou, ou None."""
    texto = sem_acentos(descricao)[:LIMITE_DESCRICAO]
    if INICIO_RUIM.search(texto) or any(p.search(texto) for p in EXCLUSOES):
        return None
    return next((palavra for palavra, p in CHAVES if p.search(texto)), None)
