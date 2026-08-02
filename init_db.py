import sqlite3

conn = sqlite3.connect("database.db")

conn.execute("""
CREATE TABLE IF NOT EXISTS inicio (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mensagem TEXT NOT NULL
);
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS bio (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conteudo TEXT NOT NULL
);
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS projetos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    descricao TEXT NOT NULL,
    tecnologias TEXT NOT NULL
);
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS curriculo (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conteudo TEXT NOT NULL
);
""")

conn.commit()
conn.close()
print("Banco de dados inicializado com sucesso!")
