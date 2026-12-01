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
            resumo TEXT,
            generos TEXT,
            atualizado_em TEXT
        )
    """)
    colunas = [c[1] for c in con.execute("PRAGMA table_info(jogos)")]
    for nova in ("resumo", "generos"):
        if nova not in colunas:
            con.execute(f"ALTER TABLE jogos ADD COLUMN {nova} TEXT")
    con.execute("CREATE TABLE IF NOT EXISTS config (chave TEXT PRIMARY KEY, valor TEXT)")
    con.commit()
    con.close()

def salvar_jogo(jogo):
    con = conectar()
    con.execute("""
        INSERT INTO jogos (id, nome, genero, preco, desconto, imagem, status,
                           lancamento, desenvolvedora, nota, resumo, generos, atualizado_em)
        VALUES (:id, :nome, :genero, :preco, :desconto, :imagem, :status,
                :lancamento, :desenvolvedora, :nota, :resumo, :generos, datetime('now'))
        ON CONFLICT(id) DO UPDATE SET
            nome = excluded.nome, genero = excluded.genero, preco = excluded.preco,
            desconto = excluded.desconto, imagem = excluded.imagem,
            status = excluded.status, lancamento = excluded.lancamento,
            desenvolvedora = excluded.desenvolvedora, nota = excluded.nota,
            resumo = excluded.resumo, generos = excluded.generos,
            atualizado_em = datetime('now')
    """, jogo)
    con.commit()
    con.close()

def ler_jogos():
    con = conectar()
    linhas = con.execute("""
        SELECT id, nome, genero, generos, preco, desconto, imagem, status,
               lancamento, desenvolvedora, nota, resumo
        FROM jogos ORDER BY nome
    """).fetchall()
    con.close()
    return [dict(l) for l in linhas]

def ids_salvos():
    con = conectar()
    ids = [l[0] for l in con.execute("SELECT id FROM jogos")]
    con.close()
    return ids

def atualizar_preco(appid, preco, desconto):
    con = conectar()
    con.execute("""
        UPDATE jogos SET preco = ?, desconto = ?,
            status = CASE WHEN status = 'desativado' THEN 'ativo' ELSE status END,
            atualizado_em = datetime('now')
        WHERE id = ?
    """, (preco, desconto, appid))
    con.commit()
    con.close()

def marcar_desativado(appid):
    con = conectar()
    con.execute("UPDATE jogos SET status = 'desativado' WHERE id = ?", (appid,))
    con.commit()
    con.close()

def definir_config(chave, valor):
    con = conectar()
    con.execute("""
        INSERT INTO config (chave, valor) VALUES (?, ?)
        ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor
    """, (chave, valor))
    con.commit()
    con.close()

def ler_config(chave):
    con = conectar()
    linha = con.execute("SELECT valor FROM config WHERE chave = ?", (chave,)).fetchone()
    con.close()
    return linha[0] if linha else None