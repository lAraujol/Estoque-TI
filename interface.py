from tkinter import messagebox, ttk
import customtkinter as ctk
from database import BancoDados


class EstoqueTIApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.db = BancoDados()

        self.title("Controle de Estoque - TI")
        self.geometry("950x580")

        self.construir_formulario()
        self.construir_tabela()
        self.atualizar_lista()

    def construir_formulario(self):
        self.frame_form = ctk.CTkFrame(self, width=300)
        self.frame_form.pack(side="left", fill="y", padx=10, pady=10)

        ctk.CTkLabel(
            self.frame_form, text="Cadastro / Edição", font=("Arial", 18, "bold")
        ).pack(pady=15)

        self.entry_nome = ctk.CTkEntry(
            self.frame_form,
            placeholder_text="Equipamento (ex: Dell Latitude)",
            width=250,
        )
        self.entry_nome.pack(pady=8)

        self.combo_categoria = ctk.CTkComboBox(
            self.frame_form,
            values=[
                "Notebook",
                "Desktop",
                "Monitor",
                "Periférico",
                "Rede/Cabos",
                "Licença/Software",
            ],
            width=250,
        )
        self.combo_categoria.set("Notebook")
        self.combo_categoria.pack(pady=8)

        self.entry_patrimonio = ctk.CTkEntry(
            self.frame_form,
            placeholder_text="Patrimônio / Serial (opcional)",
            width=250,
        )
        self.entry_patrimonio.pack(pady=8)

        self.entry_qtd = ctk.CTkEntry(
            self.frame_form, placeholder_text="Quantidade", width=250
        )
        self.entry_qtd.pack(pady=8)

        self.combo_status = ctk.CTkComboBox(
            self.frame_form,
            values=["Disponível", "Em Uso", "Manutenção", "Descartado"],
            width=250,
        )
        self.combo_status.set("Disponível")
        self.combo_status.pack(pady=8)

        # Botões
        ctk.CTkButton(
            self.frame_form,
            text="Adicionar Item",
            command=self.acao_adicionar,
            width=250,
        ).pack(pady=(20, 5))

        ctk.CTkButton(
            self.frame_form,
            text="Salvar Alterações",
            command=self.acao_atualizar,
            fg_color="#2e7d32",
            hover_color="#1b5e20",
            width=250,
        ).pack(pady=5)

        ctk.CTkButton(
            self.frame_form,
            text="Excluir Selecionado",
            command=self.acao_excluir,
            fg_color="#c62828",
            hover_color="#8e0000",
            width=250,
        ).pack(pady=5)

        ctk.CTkButton(
            self.frame_form,
            text="Limpar Campos",
            command=self.limpar_campos,
            fg_color="gray",
            width=250,
        ).pack(pady=5)

    def construir_tabela(self):
        self.frame_tabela = ctk.CTkFrame(self)
        self.frame_tabela.pack(
            side="right", fill="both", expand=True, padx=10, pady=10
        )

        # Busca
        self.entry_busca = ctk.CTkEntry(
            self.frame_tabela,
            placeholder_text="Buscar por nome, categoria ou patrimônio...",
            width=400,
        )
        self.entry_busca.pack(anchor="w", padx=10, pady=10)
        self.entry_busca.bind(
            "<KeyRelease>", lambda e: self.atualizar_lista(self.entry_busca.get())
        )

        # Estilo e colunas
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Treeview",
            background="#2b2b2b",
            foreground="white",
            rowheight=28,
            fieldbackground="#2b2b2b",
            borderwidth=0,
        )
        style.map("Treeview", background=[("selected", "#1f538d")])

        colunas = (
            "ID",
            "Equipamento",
            "Categoria",
            "Patrimônio",
            "Qtd",
            "Status",
        )
        self.tree = ttk.Treeview(
            self.frame_tabela, columns=colunas, show="headings"
        )

        for col, largura in zip(colunas, [40, 180, 110, 110, 50, 100]):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=largura, anchor="center")

        self.tree.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.tree.bind("<<TreeviewSelect>>", self.preencher_formulario)

    # --- Ações ---
    def atualizar_lista(self, filtro=""):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in self.db.buscar(filtro):
            self.tree.insert("", "end", values=row)

    def acao_adicionar(self):
        nome = self.entry_nome.get().strip()
        qtd = self.entry_qtd.get().strip()

        if not nome or not qtd.isdigit():
            messagebox.showwarning(
                "Atenção", "Preencha o nome e uma quantidade numérica válida."
            )
            return

        self.db.inserir(
            nome,
            self.combo_categoria.get(),
            self.entry_patrimonio.get().strip(),
            int(qtd),
            self.combo_status.get(),
        )
        self.limpar_campos()
        self.atualizar_lista()

    def preencher_formulario(self, event):
        selecionado = self.tree.selection()
        if not selecionado:
            return
        valores = self.tree.item(selecionado[0], "values")
        self.limpar_campos()
        self.entry_nome.insert(0, valores[1])
        self.combo_categoria.set(valores[2])
        self.entry_patrimonio.insert(0, valores[3])
        self.entry_qtd.insert(0, valores[4])
        self.combo_status.set(valores[5])

    def acao_atualizar(self):
        selecionado = self.tree.selection()
        if not selecionado:
            messagebox.showinfo(
                "Aviso", "Selecione um item na tabela para atualizar."
            )
            return

        item_id = self.tree.item(selecionado[0], "values")[0]
        qtd = self.entry_qtd.get().strip()

        if not self.entry_nome.get().strip() or not qtd.isdigit():
            messagebox.showwarning(
                "Atenção", "Nome e quantidade válidos são obrigatórios."
            )
            return

        self.db.atualizar(
            item_id,
            self.entry_nome.get().strip(),
            self.combo_categoria.get(),
            self.entry_patrimonio.get().strip(),
            int(qtd),
            self.combo_status.get(),
        )
        self.limpar_campos()
        self.atualizar_lista()

    def acao_excluir(self):
        selecionado = self.tree.selection()
        if not selecionado:
            messagebox.showinfo(
                "Aviso", "Selecione um item na tabela para excluir."
            )
            return

        if messagebox.askyesno(
            "Confirmar", "Deseja realmente excluir este equipamento?"
        ):
            item_id = self.tree.item(selecionado[0], "values")[0]
            self.db.excluir(item_id)
            self.limpar_campos()
            self.atualizar_lista()

    def limpar_campos(self):
        self.entry_nome.delete(0, "end")
        self.entry_patrimonio.delete(0, "end")
        self.entry_qtd.delete(0, "end")
        self.combo_categoria.set("Notebook")
        self.combo_status.set("Disponível")
