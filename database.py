import sqlite3


class BancoDados:

    def __init__(self, nome_banco="estoque_ti.db"):
        self.conn = sqlite3.connect(nome_banco)
        self.cursor = self.conn.cursor()
        self.criar_tabela()

    def criar_tabela(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS equipamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                categoria TEXT NOT NULL,
                patrimonio TEXT,
                quantidade INTEGER NOT NULL,
                status TEXT NOT NULL
            )
        """)
        self.conn.commit()

    def inserir(self, nome, categoria, patrimonio, quantidade, status):
        self.cursor.execute(
            "INSERT INTO equipamentos (nome, categoria, patrimonio, quantidade, status) VALUES (?, ?, ?, ?, ?)",
            (nome, categoria, patrimonio, quantidade, status),
        )
        self.conn.commit()

    def buscar(self, filtro=""):
        query = "SELECT * FROM equipamentos WHERE nome LIKE ? OR categoria LIKE ? OR patrimonio LIKE ?"
        parametro = f"%{filtro}%"
        self.cursor.execute(query, (parametro, parametro, parametro))
        return self.cursor.fetchall()

    def atualizar(
        self, item_id, nome, categoria, patrimonio, quantidade, status
    ):
        self.cursor.execute(
            """UPDATE equipamentos 
               SET nome=?, categoria=?, patrimonio=?, quantidade=?, status=? 
               WHERE id=?""",
            (nome, categoria, patrimonio, quantidade, status, item_id),
        )
        self.conn.commit()

    def excluir(self, item_id):
        self.cursor.execute("DELETE FROM equipamentos WHERE id=?", (item_id,))
        self.conn.commit()
