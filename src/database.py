import sqlite3
import os
from dotenv import load_dotenv

# Carrega as variáveis do .env
load_dotenv()

DATABASE_PATH = os.getenv("DATABASE_PATH", "data/robotmap.db")

def conectar():
    """
    Cria e retorna uma conexão com o banco de dados SQLite.
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # Permite acessar colunas por nome
    return conn

def inicializar_db():
    """
    Cria a tabela 'itens' se ela não existir.
    Deve ser chamada uma vez no início do programa.
    """
    conn = conectar()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cnpj TEXT NOT NULL,
            processo TEXT NOT NULL,
            item_id TEXT NOT NULL,
            descricao TEXT,
            valor_unitario REAL,
            quantidade INTEGER,
            data_abertura TEXT,
            status TEXT,
            dados_completos TEXT,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(cnpj, processo, item_id)
        )
    """)
    
    conn.commit()
    conn.close()
    print("✅ Banco de dados inicializado com sucesso.")

def inserir_ou_atualizar_item(dados_item: dict) -> bool:
    """
    Insere um novo item ou atualiza se já existir (pela chave única).
    Retorna True se inseriu/atualizou, False se falhou.
    """
    conn = conectar()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT OR REPLACE INTO itens 
            (cnpj, processo, item_id, descricao, valor_unitario, quantidade, 
             data_abertura, status, dados_completos)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            dados_item.get("cnpj"),
            dados_item.get("processo"),
            dados_item.get("item_id"),
            dados_item.get("descricao"),
            dados_item.get("valor_unitario"),
            dados_item.get("quantidade"),
            dados_item.get("data_abertura"),
            dados_item.get("status"),
            str(dados_item)  # Armazena o JSON completo como texto
        ))
        
        conn.commit()
        return True
        
    except Exception as e:
        print(f"❌ Erro ao inserir item: {e}")
        return False
    finally:
        conn.close()

def contar_itens() -> int:
    """
    Retorna o número total de itens no banco.
    """
    conn = conectar()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM itens")
    resultado = cursor.fetchone()
    conn.close()
    
    return resultado[0] if resultado else 0