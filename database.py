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
                status TEXT NOT NULL,
                observacoes TEXT
            )
        """)
        self.conn.commit()

    def inserir(
        self, nome, categoria, patrimonio, quantidade, status, observacoes
    ):
        self.cursor.execute(
            """INSERT INTO equipamentos 
               (nome, categoria, patrimonio, quantidade, status, observacoes) 
               VALUES (?, ?, ?, ?, ?, ?)""",
            (nome, categoria, patrimonio, quantidade, status, observacoes),
        )
        self.conn.commit()

    def buscar(self, filtro=""):
        query = """SELECT * FROM equipamentos 
                   WHERE nome LIKE ? OR categoria LIKE ? OR patrimonio LIKE ? OR observacoes LIKE ?"""
        parametro = f"%{filtro}%"
        self.cursor.execute(
            query, (parametro, parametro, parametro, parametro)
        )
        return self.cursor.fetchall()

    def atualizar(
        self,
        item_id,
        nome,
        categoria,
        patrimonio,
        quantidade,
        status,
        observacoes,
    ):
        self.cursor.execute(
            """UPDATE equipamentos 
               SET nome=?, categoria=?, patrimonio=?, quantidade=?, status=?, observacoes=? 
               WHERE id=?""",
            (
                nome,
                categoria,
                patrimonio,
                quantidade,
                status,
                observacoes,
                item_id,
            ),
        )
        self.conn.commit()

    def excluir(self, item_id):
        self.cursor.execute("DELETE FROM equipamentos WHERE id=?", (item_id,))
        self.conn.commit()
        self.reorganizar_ids()

    def reorganizar_ids(self):
        # Busca todos os registros restantes ordenados pelo ID atual
        self.cursor.execute(
            "SELECT nome, categoria, patrimonio, quantidade, status, observacoes FROM equipamentos ORDER BY id ASC"
        )
        registros = self.cursor.fetchall()

        # Limpa a tabela e reseta o contador interno do SQLite
        self.cursor.execute("DELETE FROM equipamentos")
        self.cursor.execute(
            "DELETE FROM sqlite_sequence WHERE name='equipamentos'"
        )

        # Reinsere os registros recebendo IDs sequenciais a partir do 1
        for reg in registros:
            self.cursor.execute(
                """INSERT INTO equipamentos 
                   (nome, categoria, patrimonio, quantidade, status, observacoes) 
                   VALUES (?, ?, ?, ?, ?, ?)""",
                reg,
            )
        self.conn.commit()