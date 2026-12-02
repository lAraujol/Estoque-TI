import pandas as pd
import streamlit as st
from database import BancoDados

st.set_page_config(page_title="Estoque TI", layout="wide")
db = BancoDados()

st.title("💻 Controle de Estoque - TI")

# Barra lateral para cadastro
with st.sidebar:
    st.header("Novo Equipamento")
    nome = st.text_input("Equipamento (ex: Dell Latitude)")
    categoria = st.selectbox(
        "Categoria",
        [
            "Notebook",
            "Desktop",
            "Monitor",
            "Periférico",
            "Rede/Cabos",
            "Licença/Software",
        ],
    )
    patrimonio = st.text_input("Patrimônio / Serial (opcional)")
    qtd = st.number_input("Quantidade", min_value=0, step=1, value=1)
    status = st.selectbox(
        "Status", ["Disponível", "Em Uso", "Manutenção", "Descartado"]
    )

    if st.button("Adicionar Item", type="primary", use_container_width=True):
        if nome.strip():
            db.inserir(nome.strip(), categoria, patrimonio.strip(), qtd, status)
            st.success("Item cadastrado!")
            st.rerun()
        else:
            st.warning("Informe o nome do equipamento.")

# Área principal: Busca e Tabela
busca = st.text_input("🔍 Buscar por nome, categoria ou patrimônio")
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
        ],
    )
    st.dataframe(df, use_container_width=True, hide_index=True)

    # Área de edição / exclusão rápida
    st.divider()
    st.subheader("Editar ou Excluir Item")
    ids_disponiveis = df["ID"].tolist()
    id_selecionado = st.selectbox("Selecione o ID do item", ids_disponiveis)

    item_atual = df[df["ID"] == id_selecionado].iloc[0]

    col1, col2, col3, col4 = st.columns(4)
    novo_nome = col1.text_input("Nome", value=item_atual["Equipamento"])
    nova_qtd = col2.number_input(
        "Quantidade",
        min_value=0,
        step=1,
        value=int(item_atual["Quantidade"]),
    )
    novo_status = col3.selectbox(
        "Status",
        ["Disponível", "Em Uso", "Manutenção", "Descartado"],
        index=["Disponível", "Em Uso", "Manutenção", "Descartado"].index(
            item_atual["Status"]
        ),
    )

    col_btn1, col_btn2 = st.columns(2)
    if col_btn1.button("Salvar Alterações", use_container_width=True):
        db.atualizar(
            id_selecionado,
            novo_nome,
            item_atual["Categoria"],
            item_atual["Patrimônio"],
            nova_qtd,
            novo_status,
        )
        st.rerun()

    if col_btn2.button(
        "Excluir Item", type="secondary", use_container_width=True
    ):
        db.excluir(id_selecionado)
        st.rerun()
else:
    st.info("Nenhum equipamento encontrado.")
