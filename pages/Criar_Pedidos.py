import streamlit as st
from menu import exibir_menu

st.set_page_config(
    page_title="Tigela Roxa - Criar pedidos",
    layout="wide",
    initial_sidebar_state="expanded"
)

exibir_menu()

st.title("Criar Pedidos")
st.write("Anotar Pedido")

col1, col2, col3, col4, col5, col6, col7, col8, col9, col10, col11, col12 = st.columns(12)

with col1:
    with st.container(border=True,width="content"):
        st.write("")
