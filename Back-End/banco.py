import sqlite3
from pathlib import Path

CAMINHO = Path(__file__).parent / "jogos.db"

def conectar():
    con = sqlite3.connect(CAMINHO)
    con.row_factory = sqlite3.Row
    return con

def criar_tabela():
    con = conectar()
    con.execute("""
        CREATE TABLE IF NOT EXISTS jogos (
            id INTEGER PRIMARY KEY,
            nome TEXT NOT NULL,
            genero TEXT,
            preco REAL,
            desconto INTEGER DEFAULT 0,
            imagem TEXT,
            status TEXT DEFAULT 'ativo',
            lancamento TEXT,
            desenvolvedora TEXT,
            nota INTEGER,
            atualizado_em TEXT
        )
    """)
    con.commit()
    con.close()

def salvar_jogo(jogo):
    con = conectar()
    con.execute("""
        INSERT INTO jogos (id, nome, genero, preco, desconto, imagem, status,
                           lancamento, desenvolvedora, nota, atualizado_em)
        VALUES (:id, :nome, :genero, :preco, :desconto, :imagem, :status,
                :lancamento, :desenvolvedora, :nota, datetime('now'))
        ON CONFLICT(id) DO UPDATE SET
            nome = excluded.nome, genero = excluded.genero, preco = excluded.preco,
            desconto = excluded.desconto, imagem = excluded.imagem,
            status = excluded.status, lancamento = excluded.lancamento,
            desenvolvedora = excluded.desenvolvedora, nota = excluded.nota,
            atualizado_em = datetime('now')
    """, jogo)
    con.commit()
    con.close()

def ler_jogos():
    con = conectar()
    linhas = con.execute("""
        SELECT id, nome, genero, preco, desconto, imagem, status,
               lancamento, desenvolvedora, nota
        FROM jogos ORDER BY nome
    """).fetchall()
    con.close()
    return [dict(l) for l in linhas]