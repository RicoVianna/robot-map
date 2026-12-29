import sqlite3
from contextlib import contextmanager
from datetime import datetime
from src.config import BANCO


@contextmanager
def conectar():
    conn = sqlite3.connect(BANCO)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def inicializar_db():
    BANCO.parent.mkdir(parents=True, exist_ok=True)
    with conectar() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS itens_relevantes (
            id INTEGER PRIMARY KEY, numero_controle TEXT NOT NULL, numero_item INTEGER NOT NULL,
            orgao TEXT, municipio TEXT, descricao TEXT, quantidade REAL, valor_total REAL,
            prazo TEXT, link TEXT, score REAL, classificacao TEXT,
            notificado INTEGER NOT NULL DEFAULT 0, data_notificacao TEXT,
            UNIQUE (numero_controle, numero_item))""")
        c.execute("CREATE TABLE IF NOT EXISTS contratacoes_analisadas (numero_controle TEXT PRIMARY KEY)")


def ja_analisada(numero):
    with conectar() as c:
        return c.execute("SELECT 1 FROM contratacoes_analisadas WHERE numero_controle=?",
                         (numero,)).fetchone() is not None


def salvar_contratacao(numero, itens):
    """Grava os itens e marca a contratação como analisada. Repetidos são ignorados."""
    with conectar() as c:
        novos = 0
        for item in itens:
            novos += c.execute("""INSERT OR IGNORE INTO itens_relevantes
                (numero_controle, numero_item, orgao, municipio, descricao, quantidade,
                 valor_total, prazo, link, score, classificacao)
                VALUES (:numero_controle, :numero_item, :orgao, :municipio, :descricao, :quantidade,
                 :valor_total, :prazo, :link, :score, :classificacao)""", item).rowcount
        c.execute("INSERT OR IGNORE INTO contratacoes_analisadas VALUES (?)", (numero,))
    return novos


def pendentes():
    with conectar() as c:
        return c.execute("SELECT * FROM itens_relevantes WHERE notificado=0 "
                         "ORDER BY score DESC, numero_controle, numero_item").fetchall()


def marcar_notificados(ids):
    with conectar() as c:
        c.executemany("UPDATE itens_relevantes SET notificado=1, data_notificacao=? WHERE id=?",
                      [(datetime.now().isoformat(), i) for i in ids])
