import streamlit as st
from menu import exibir_menu

exibir_menu()

st.set_page_config(
    page_title="Tigela Roxa - Pedidos",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.title("Gerenciar Pedidos")
st.write("X pedidos totais")

col1, col2, col3, col4 = st.columns([1.3,1.3,1.3,1.3])

with col1:
    with st.container(border=True, height=115):
        st.metric(
            label="Pedidos Pendentes",
            value="45",
            delta=""
        )
with col2:
    with st.container(border=True, height=115):
        st.metric(
            label="Pedidos em andamento",
            value="45",
            delta=""
        )
with col3:
    with st.container(border=True, height=115):
        st.metric(
            label="Produção diária",
            value="45",
            delta=""
        )
with col4:
    with st.container(border=True, height=115):
        st.metric(
            label="Pedidos mensais",
            value="45",
            delta=""
        )


st.markdown(
    """
    <style>
        div[data-testid="InputInstructions"] {
            display: none !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# 2. Divide a linha em 2 partes
# [3] = Área da busca (60% da tela) e [2] = Área dos botões (40% da tela)
col_busca, col_botoes = st.columns([3, 2], vertical_alignment="center")

# LADO ESQUERDO: Caixa de Busca
with col_busca:
    nome_cliente = st.text_input(
        "Buscar",
        placeholder="🔍 Buscar por cliente ...",
        label_visibility="collapsed"
    )

# LADO DIREITO: Grade 2x3 de Botões
with col_botoes:
    # Linha 1 
    b1, b2, b3 = st.columns(3)
    b1.button("Todos", use_container_width=True)
    b2.button("Pronto", use_container_width=True)
    b3.button("Entregue", use_container_width=True)

    # Linha 2
    b4, b5, b6 = st.columns(3)
    b4.button("Pendente", use_container_width=True)
    b5.button("Preparando", use_container_width=True)
    b6.button("Cancelado", use_container_width=True)

with st.container(border=True, height="content"):
            st.write("Josevaldo  Preparando - R$50,00")
            st.write("Closevaldo Preparando - R$37,50")
            st.write("Osvaldo    Pendente   - R$25,00")
            st.write("Jenivaldo  Pendente   - R$37,45")    
            st.write("Larivaldo  Pendente   - R$20,90")    
            st.write("Mariano    Pendente   - R$15,50")    
            st.write("Pedricio   Pendente   - R$60,34")    
            st.write("Mario      Pendente   - R$25,70")   