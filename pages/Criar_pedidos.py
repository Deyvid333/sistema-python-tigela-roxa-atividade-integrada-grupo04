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