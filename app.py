import pandas as pd
import plotly.express as px
import streamlit as st
from database import BancoDados

st.set_page_config(page_title="Estoque TI", layout="wide")
db = BancoDados()

st.title("💻 Controle de Estoque - TI")

# Lista de categorias (incluindo "Itens" conforme solicitado)
CATEGORIAS = [
    "Notebook",
    "Desktop",
    "Monitor",
    "Periférico",
    "Rede/Cabos",
    "Licença/Software",
    "Itens",
    "Projetores",
    "Eletrônicos",
]
STATUS_OPCOES = ["Disponível", "Em Uso", "Manutenção", "Descartado"]

# --- BARRA LATERAL: CADASTRO ---
with st.sidebar:
    st.header("Novo Equipamento")
    nome = st.text_input("Equipamento (ex: Dell Latitude)")
    categoria = st.selectbox("Categoria", CATEGORIAS)
    patrimonio = st.text_input("Patrimônio / Serial (opcional)")
    qtd = st.number_input("Quantidade", min_value=0, step=1, value=1)
    status = st.selectbox("Status", STATUS_OPCOES)
    observacoes = st.text_area(
        "Observações (opcional)",
        placeholder="Ex: Carregador incluso, tela riscada...",
    )

    if st.button("Adicionar Item", type="primary", use_container_width=True):
        if nome.strip():
            db.inserir(
                nome.strip(),
                categoria,
                patrimonio.strip(),
                qtd,
                status,
                observacoes.strip(),
            )
            st.success("Item cadastrado!")
            st.rerun()
        else:
            st.warning("Informe o nome do equipamento.")

# --- ÁREA PRINCIPAL: BUSCA E TABELA ---
busca = st.text_input(
    "🔍 Buscar por nome, categoria, patrimônio ou observação"
)
dados = db.buscar(busca)

if dados:
    df = pd.DataFrame(
        dados,
        columns=[
            "ID",
            "Equipamento",
            "Categoria",
            "Patrimônio",
            "Quantidade",
            "Status",
            "Observações",
        ],
    )

    df_centralizado = df.style.set_properties(**{"text-align": "center"})

    st.dataframe(
        df_centralizado,
        use_container_width=True,
        hide_index=True,
        column_config={
            "ID": st.column_config.NumberColumn("ID", width="small"),
            "Quantidade": st.column_config.NumberColumn("Qtd", width="small"),
        },
    )

    # --- ÁREA DE EDIÇÃO / EXCLUSÃO ---
    st.divider()
    st.subheader("Editar ou Excluir Item")
    ids_disponiveis = df["ID"].tolist()
    id_selecionado = st.selectbox("Selecione o ID do item", ids_disponiveis)

    item_atual = df[df["ID"] == id_selecionado].iloc[0]

    col1, col2, col3, col4 = st.columns(4)
    novo_nome = col1.text_input("Nome", value=item_atual["Equipamento"])
    nova_categoria = col2.selectbox(
        "Categoria",
        CATEGORIAS,
        index=CATEGORIAS.index(item_atual["Categoria"])
        if item_atual["Categoria"] in CATEGORIAS
        else 0,
    )
    novo_patrimonio = col3.text_input(
        "Patrimônio", value=item_atual["Patrimônio"] or ""
    )
    nova_qtd = col4.number_input(
        "Quantidade",
        min_value=0,
        step=1,
        value=int(item_atual["Quantidade"]),
    )

    col5, col6 = st.columns([1, 3])
    novo_status = col5.selectbox(
        "Status",
        STATUS_OPCOES,
        index=STATUS_OPCOES.index(item_atual["Status"]),
    )
    nova_obs = col6.text_input(
        "Observações", value=item_atual["Observações"] or ""
    )

    col_btn1, col_btn2 = st.columns(2)
    if col_btn1.button("Salvar Alterações", use_container_width=True):
        db.atualizar(
            id_selecionado,
            novo_nome.strip(),
            nova_categoria,
            novo_patrimonio.strip(),
            nova_qtd,
            novo_status,
            nova_obs.strip(),
        )
        st.rerun()

    if col_btn2.button(
        "Excluir Item", type="secondary", use_container_width=True
    ):
        db.excluir(id_selecionado)
        st.rerun()

    # --- ÁREA DO GRÁFICO ---
    st.divider()
    st.subheader("📊 Distribuição do Estoque por Categoria")

    # Regra: se a categoria for "Itens" (ignorando maiúsculas/minúsculas),
    # concatena "Itens - <Nome do Equipamento>"; caso contrário, mantém apenas o nome da categoria.
    df["Grupo_Grafico"] = df.apply(
        lambda row: f"Itens - {row['Equipamento']}"
        if row["Categoria"].strip().lower() == "itens"
        else row["Categoria"],
        axis=1,
    )

    # Agrupa e soma as quantidades
    df_grafico = (
        df.groupby(["Grupo_Grafico", "Categoria"], as_index=False)["Quantidade"]
        .sum()
        .sort_values(by="Quantidade", ascending=False)
    )

    fig = px.bar(
        df_grafico,
        x="Grupo_Grafico",
        y="Quantidade",
        color="Categoria",
        text="Quantidade",
        labels={
            "Grupo_Grafico": "Categoria / Detalhe",
            "Quantidade": "Total em Estoque",
        },
        title="Quantidade Total por Categoria (com detalhamento para 'Itens')",
    )

    fig.update_traces(textposition="outside")
    fig.update_layout(xaxis_tickangle=-25)

    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("Nenhum equipamento encontrado.")